const device = document.querySelector("#device");
const connection = document.querySelector("#connection");
const previewState = document.querySelector("#preview-state");
const diagnostics = document.querySelector("#diagnostics");
const canvas = document.querySelector("#dmd");
const context = canvas.getContext("2d");
const image = context.createImageData(128, 32);
let deviceIds = "";
let request;

function clearPreview(message) {
  context.clearRect(0, 0, 128, 32);
  canvas.removeAttribute("data-device");
  canvas.removeAttribute("data-frame");
  previewState.textContent = message;
}

function showDevices(devices) {
  const ids = devices.map(({device_uid}) => device_uid).join(",");
  if (ids === deviceIds) return;
  const previous = device.value;
  const options = devices.map(item => new Option(item.device_uid, item.device_uid));
  device.replaceChildren(new Option("Select a device", ""), ...options);
  device.value = devices.some(item => item.device_uid === previous) ? previous : (devices[0]?.device_uid ?? "");
  deviceIds = ids;
}

function showDiagnostics(item) {
  connection.textContent = item?.connection ?? "No device";
  const fields = item ? [
    ["Machine", item.machine_uid],
    ["Last seen", item.last_seen_ms === null ? "Never" : `${Math.round(item.last_seen_ms)} ms ago`],
    ["Accepted frames", item.accepted_frames],
    ["CRC failures", item.crc_failures],
    ["Transmit gaps", item.tx_gaps],
    ["Source frame gaps", item.frame_gaps],
    ["Continuity", item.history_unknown ? "Prior receiver continuity unknown"
      : item.uncertain ? "Uncertain interval" : "Known gaps counted"],
    ["Receiver queue high-water", `${item.receiver_queue_high_water} / ${item.receiver_queue_capacity ?? "—"}`],
    ["Receiver overflows", item.receiver_queue_overflows],
    ["Reconnects", item.reconnects],
  ] : [];
  diagnostics.replaceChildren(...fields.flatMap(([label, value]) => {
    const term = document.createElement("dt");
    const detail = document.createElement("dd");
    term.textContent = label;
    detail.textContent = value;
    return [term, detail];
  }));
}

function render(frame) {
  const bytes = atob(frame.pixels);
  const raw = frame.format === "wpc-emu-raw-v1";
  const palette = raw ? frame.palette.map(color => Number.parseInt(color.slice(1), 16)) : [0x14110e, 0xffa93f];
  for (let i = 0; i < 4096; i++) {
    const level = raw ? bytes.charCodeAt(i) : (bytes.charCodeAt(i >> 3) >> (7 - (i & 7))) & 1;
    const color = palette[level];
    const offset = i * 4;
    image.data[offset] = color >> 16;
    image.data[offset + 1] = (color >> 8) & 255;
    image.data[offset + 2] = color & 255;
    image.data[offset + 3] = 255;
  }
  context.putImageData(image, 0, 0);
  canvas.dataset.device = frame.device_uid;
  canvas.dataset.frame = frame.frame_seq;
  previewState.textContent = raw
    ? `RAW image ${BigInt(frame.frame_seq) / 3n} · Four shades`
    : `Frame ${frame.frame_seq} · Mono1 physical bitplane`;
}

async function poll() {
  request = new AbortController();
  const timeout = setTimeout(() => request.abort("timeout"), 1500);
  const requestedDevice = device.value;
  const started = performance.now();
  let pollDelay = 100;
  try {
    const query = requestedDevice ? `?device=${encodeURIComponent(requestedDevice)}` : "";
    const response = await fetch(`/api/v1/dashboard${query}`, {signal: request.signal, cache: "no-store"});
    if (!response.ok) throw new Error("snapshot failed");
    const {devices, preview, simulator_preview} = await response.json();
    showDevices(devices);
    const selected = devices.find(item => item.device_uid === device.value);
    showDiagnostics(selected);
    const raw = selected?.preview_mode === "wpc-emu-raw-v1";
    if (raw && selected.connection === "connected") pollDelay = 20;
    const frame = raw ? simulator_preview : preview;
    if (frame && frame.device_uid === device.value) {
      const changed = canvas.dataset.device !== frame.device_uid || canvas.dataset.frame !== frame.frame_seq;
      render(frame);
      if (changed) {
        const elapsed = performance.now() - started;
        canvas.dispatchEvent(new CustomEvent("dmd-render", {detail: {
          device: frame.device_uid, frame: frame.frame_seq,
          upperBoundMs: frame.received_age_ms + elapsed,
        }}));
      }
    } else {
      if (raw && selected.connection === "connected") {
        clearPreview("Waiting for a complete RAW image");
      } else {
        clearPreview(selected ? `${selected.connection} · ${selected.freshness}` : "No device selected");
      }
    }
  } catch {
    if (request.signal.reason !== "selection") {
      connection.textContent = "Core unavailable";
      diagnostics.replaceChildren();
      clearPreview("Preview unavailable");
    }
  } finally {
    clearTimeout(timeout);
    setTimeout(poll, pollDelay);
  }
}

device.addEventListener("change", () => {
  request?.abort("selection");
  diagnostics.replaceChildren();
  clearPreview("Waiting for selected device");
});
poll();
