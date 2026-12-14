const device = document.querySelector("#device");
const connection = document.querySelector("#connection");
const previewState = document.querySelector("#preview-state");
const diagnostics = document.querySelector("#diagnostics");
const canvas = document.querySelector("#dmd");
const context = canvas.getContext("2d");
const columns = 128;
const rows = 32;
const pitch = canvas.width / columns;
const radius = pitch * 0.37;
const panelColor = "#100805";
const dotPalette = ["#28140d", "#88340e", "#cc5011", "#ff781c"];
let deviceIds = "";
let request;
let renderedPixels;

function clearPreview(message) {
  context.clearRect(0, 0, canvas.width, canvas.height);
  renderedPixels = undefined;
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
  const paths = dotPalette.map(() => new Path2D());
  for (let i = 0; i < columns * rows; i++) {
    const level = raw ? bytes.charCodeAt(i) : 3 * ((bytes.charCodeAt(i >> 3) >> (7 - (i & 7))) & 1);
    const x = (i % columns + 0.5) * pitch;
    const y = (Math.floor(i / columns) + 0.5) * pitch;
    paths[level].moveTo(x + radius, y);
    paths[level].arc(x, y, radius, 0, 2 * Math.PI);
  }
  context.fillStyle = panelColor;
  context.fillRect(0, 0, canvas.width, canvas.height);
  for (let level = 0; level < dotPalette.length; level++) {
    context.fillStyle = dotPalette[level];
    context.fill(paths[level]);
  }
  renderedPixels = frame.pixels;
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
      if (changed || renderedPixels !== frame.pixels) render(frame);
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

const boots = document.querySelector("#boots");
const received = document.querySelector("#boot-time");
let lastHistory = "";
function showBoots(history) {
  const key = device.value + history.received;
  if (lastHistory === key) return;
  const opened = new Map(Array.from(boots.querySelectorAll("details"), row => [row.dataset.id, row.open]));
  boots.replaceChildren();
  received.textContent = history.received ? "Received " + new Date(history.received).toLocaleString() : "";
  if (!history.boots.length) boots.textContent = "Waiting for a boot log";
  for (const [index, boot] of history.boots.entries()) {
    const row = document.createElement("details");
    row.dataset.id = String(boot.id);
    row.open = opened.get(row.dataset.id) ?? (index === 0);
    const summary = document.createElement("summary");
    const events = Object.entries(boot.events).sort((a,b) => a[1].ms - b[1].ms);
    const stopped = boot.events["Capture stopped"];
    const reset = boot.events.Reset.detail;
    const state = stopped ? "Stopped · " + stopped.detail : events.at(-1)[0];
    summary.textContent = "Boot " + boot.id + " · " + reset + " · " + state;
    if (stopped || /brownout|panic|watchdog/i.test(reset)) summary.className = "fault";
    const list = document.createElement("ol");
    for (const [name, event] of events) {
      const item = document.createElement("li");
      const time = document.createElement("span");
      time.textContent = event.ms + " ms";
      const extra = event.detail ? " · " + event.detail : "";
      item.append(time, name + extra + (event.value ? " (" + event.value + ")" : ""));
      list.append(item);
    }
    row.append(summary, list);
    boots.append(row);
  }
  lastHistory = key;
}

async function pollBoots() {
  const uid = device.value;
  if (uid) {
    try {
      const response = await fetch("/api/v1/devices/" + encodeURIComponent(uid) + "/boots",
        {cache: "no-store", signal: AbortSignal.timeout(3000)});
      if (!response.ok) throw new Error();
      const history = await response.json();
      if (device.value === uid) showBoots(history);
    } catch {
      if (device.value === uid) {
        lastHistory = "";
        received.textContent = "Offline · last known log";
      }
    }
  }
  setTimeout(pollBoots, 1500);
}
device.addEventListener("change", () => {
  lastHistory = "";
  boots.textContent = "Waiting for a boot log";
  received.textContent = "";
});
pollBoots();
