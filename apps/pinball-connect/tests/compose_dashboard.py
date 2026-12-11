"""Local Compose acceptance for two archived clips and eight paced streams."""

import argparse
import asyncio
import json
import os
import secrets
import tempfile
from base64 import b64decode
from contextlib import AsyncExitStack
from pathlib import Path
from statistics import mean
from time import monotonic
from uuid import uuid4

import httpx
from playwright.async_api import async_playwright
from websockets.exceptions import ConnectionClosed

from pinball_connect.receiver_queue import RECEIVER_QUEUE_CAPACITY
from pinball_connect.replay import samples
from pinball_connect.simulator import CaptureSender
from pinball_connect.wire import Kind, Record, encode

RATE = 122
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


class Sender(CaptureSender):
    def __init__(self, url, uid, token):
        super().__init__(url, uid, token, firmware="compose-acceptance")

    async def open(self, expected_highest=None):
        assert await self.handshake() == expected_highest
        await self.state()
        return self

    async def clip(self, frames):
        start = monotonic()
        for index, sample in enumerate(frames):
            await asyncio.sleep(max(0, start + index / RATE - monotonic()))
            await self.send(Kind.FULL, sample.pixels, sample.elapsed_us, sample.frame)


async def dashboard(http, sender):
    uid = str(sender.uid)
    response = await http.get("/api/v1/dashboard", params={"device": uid})
    response.raise_for_status()
    data = response.json()
    return next(item for item in data["devices"] if item["device_uid"] == uid), data["preview"]


async def await_device(http, sender, condition):
    deadline = monotonic() + 8
    summary = None
    while monotonic() < deadline:
        try:
            summary, preview = await dashboard(http, sender)
        except httpx.TransportError:
            await asyncio.sleep(0.1)
            continue
        if condition(summary, preview):
            return summary, preview
        await asyncio.sleep(0.02)
    raise AssertionError(f"Device condition timed out: {summary}")


async def browser_frame(page, sender, sample):
    uid = str(sender.uid)
    await page.locator("#device").select_option(uid)
    await page.wait_for_function(
        "([uid, frame]) => document.querySelector('#dmd').dataset.device === uid && "
        "document.querySelector('#dmd').dataset.frame === frame", arg=[uid, str(sample.frame)],
    )
    rgb = await page.locator("#dmd").evaluate("""canvas => {
        const {width, height} = canvas;
        const pitch = width / 128;
        const rgba = canvas.getContext("2d").getImageData(0, 0, width, height).data;
        return Array.from({length: 4096}, (_, i) => {
            const x = (i % 128) * pitch + Math.floor(pitch / 2);
            const y = Math.floor(i / 128) * pitch + Math.floor(pitch / 2);
            return Number(rgba[4 * (y * width + x)] === 255);
        });
    }""")
    pixels = [(sample.pixels[i // 8] >> (7 - i % 8)) & 1 for i in range(4096)]
    assert 0 < sum(pixels) < 4096
    assert rgb == pixels, f"Canvas pixel/orientation mismatch for {uid}"


async def recorded(http, page, senders, clips):
    first, second = senders
    a, b = clips
    try:
        await asyncio.gather(first.open(), second.open())
        await asyncio.gather(first.clip(a[:-1]), second.clip(b[:-1]))
        await asyncio.gather(*(
            await_device(http, sender, lambda item, preview, expected=count: item["accepted_frames"] == expected)
            for sender, count in ((first, len(a) - 1), (second, len(b) - 1))
        ))
        await browser_frame(page, first, a[-2])
        await browser_frame(page, second, b[-2])
        await page.locator("#device").select_option(str(first.uid))
        await first.close()
        await page.wait_for_function("document.querySelector('#connection').textContent === 'disconnected'")
        assert await page.locator("#dmd").get_attribute("data-frame") is None
        await second.clip(b[-1:])
        await browser_frame(page, second, b[-1])

        high = first.tx
        first.tx += 1
        await first.open(str(high))
        await await_device(http, first, lambda item, preview: item["tx_gaps"] == 1 and preview is None)
        await first.send(Kind.GAP, {
            "reason": "disconnect", "first_frame": None, "last_frame": None, "lost_frames": None,
            "first_tx": str(high + 1), "last_tx": str(high + 1), "lost_records": "1",
        })
        await first.clip(a[-1:])
        await browser_frame(page, first, a[-1])
        for sender, clip, reconnects in ((first, a, 1), (second, b, 0)):
            item, preview = await dashboard(http, sender)
            assert item["accepted_frames"] == len(clip)
            assert item["tx_gaps"] == item["reconnects"] == reconnects
            assert item["frame_gaps"] == clip[-1].frame - len(clip)
            assert item["crc_failures"] == 0
            assert b64decode(preview["pixels"]) == clip[-1].pixels
            assert int(preview["uptime_us"]) == clip[-1].elapsed_us
        print(f"Recorded: {len(a)} + {len(b)} accepted; exact Canvas pixels, selection and recovery verified", flush=True)
    finally:
        await asyncio.gather(first.close(), second.close())


def pattern(stream, seq):
    return bytes((stream,)) + seq.to_bytes(8, "big") + bytes([stream ^ 255]) * 503


async def synth(sender, stream, count, start, http):
    middle = count // 2
    skip = RATE if stream == 0 else 0
    for index in range(count):
        await asyncio.sleep(max(0, start + index / RATE - monotonic()))
        if skip and index == middle:
            highest = sender.tx
            await sender.close()
            await await_device(http, sender, lambda item, preview: item["connection"] == "disconnected")
        if skip and middle <= index < middle + skip:
            continue
        if skip and index == middle + skip:
            sender.tx += skip
            await sender.open(str(highest))
            await sender.send(Kind.GAP, {
                "reason": "disconnect", "first_frame": str(middle + 1), "last_frame": str(middle + skip),
                "lost_frames": str(skip), "first_tx": str(highest + 1), "last_tx": str(highest + skip),
                "lost_records": str(skip),
            })
        seq = index + 1
        await sender.send(Kind.FULL, pattern(stream, seq), seq * 1_000_000 // RATE, seq)


BURST = RECEIVER_QUEUE_CAPACITY * 3


async def overload_burst(http, sender, seq):
    await await_device(http, sender, lambda item, _: int(item["highest_frame"]) == seq - 1)
    before = monotonic()
    # Queue valid WebSocket messages together into one transport write.
    async with sender.socket.send_context():
        for frame in range(seq, seq + BURST):
            sender.tx += 1
            sender.socket.protocol.send_binary(encode(Record(
                Kind.FULL, sender.uid, sender.boot, sender.capture, sender.tx,
                frame * 1_000_000 // RATE, frame, pattern(0, frame),
            )))
    try:
        await asyncio.wait_for(sender.socket.recv(), 5)
    except ConnectionClosed as error:
        assert error.rcvd is not None and error.rcvd.code == 1013, error
        close_observed = monotonic()
    else:
        raise AssertionError("overflow did not close the session")

    item, preview = await await_device(http, sender, lambda item, preview:
                                       item["receiver_queue_overflows"] == 1 and item["connection"] == "disconnected")
    assert preview is None
    assert item["receiver_queue_high_water"] == RECEIVER_QUEUE_CAPACITY
    last_tx, last_frame = int(item["highest_tx"]), int(item["highest_frame"])
    lost = sender.tx - last_tx
    assert lost > 0 and lost == seq + BURST - 1 - last_frame
    await sender.open(str(last_tx))
    await sender.send(Kind.GAP, {
        "reason": "queue_overflow", "first_frame": str(last_frame + 1), "last_frame": str(seq + BURST - 1),
        "lost_frames": str(lost), "first_tx": str(last_tx + 1), "last_tx": str(sender.tx - 1),
        "lost_records": str(lost),
    })
    await await_device(http, sender, lambda item, preview: item["frame_gaps"] == lost and preview is None)
    frame = seq + BURST
    await sender.send(Kind.FULL, pattern(0, frame), frame * 1_000_000 // RATE, frame)
    _, preview = await await_device(http, sender, lambda item, preview:
                                   preview is not None and preview["frame_seq"] == str(frame))
    assert b64decode(preview["pixels"]) == pattern(0, frame)
    restored = monotonic()
    status = {
        "burst_frames": BURST, "queue_capacity": RECEIVER_QUEUE_CAPACITY, "close_code": 1013,
        "explicit_lost_frames": lost,
        "burst_to_preview_ms": round((restored - before) * 1000, 2),
        "close_to_preview_ms": round((restored - close_observed) * 1000, 2),
    }
    print(f"Controlled overload: {json.dumps(status)}", flush=True)
    return status


async def overload_sender(sender, count, start, http):
    midpoint = count // 2
    status = None
    for index in range(count):
        if midpoint < index <= midpoint + BURST:
            continue
        await asyncio.sleep(max(0, start + index / RATE - monotonic()))
        seq = index + 1
        if index == midpoint:
            status = await overload_burst(http, sender, seq)
        else:
            await sender.send(Kind.FULL, pattern(0, seq), seq * 1_000_000 // RATE, seq)
    return status


async def steady_sender(sender, stream, count, start):
    for index in range(count):
        await asyncio.sleep(max(0, start + index / RATE - monotonic()))
        seq = index + 1
        await sender.send(Kind.FULL, pattern(stream, seq), seq * 1_000_000 // RATE, seq)


async def docker_stats(container, collected, stop):
    started = monotonic()
    milestone = 60
    while not stop.is_set():
        command = await asyncio.create_subprocess_exec(
            "docker", "stats", "--no-stream", "--format", "{{json .}}", container,
            stdout=asyncio.subprocess.PIPE,
        )
        output, _ = await command.communicate()
        if command.returncode == 0 and output.strip():
            row = json.loads(output)
            row["elapsed_s"] = round(monotonic() - started, 2)
            collected.append(row)
            if row["elapsed_s"] >= milestone:
                print(f"Soak elapsed {row['elapsed_s']:.0f}s; Core CPU {row['CPUPerc']}, memory {row['MemUsage']}",
                      flush=True)
                milestone += 60
        try:
            await asyncio.wait_for(stop.wait(), 0.5)
        except TimeoutError:
            pass


async def verify_samples(http, senders, stop, counts):
    while not stop.is_set():
        results = await asyncio.gather(*(dashboard(http, s) for s in senders))
        for index, (item, preview) in enumerate(results):
            if preview is not None:
                counts[0] += 1
                raw = b64decode(preview["pixels"])
                if preview["device_uid"] != item["device_uid"] or raw != pattern(index, int(preview["frame_seq"])):
                    counts[1] += 1
        await asyncio.sleep(0.2)


async def load(http, page, senders, duration, container, overload=False):
    count = duration * RATE
    await asyncio.gather(*(sender.open() for sender in senders))
    await page.locator("#device").select_option(str(senders[0].uid))
    slow = await page.context.new_page()
    slow_requests = [0, 0]

    async def delay_snapshot(route):
        slow_requests[0] += 1
        slow_requests[1] = max(slow_requests)
        try:
            await asyncio.sleep(0.5)
            await route.continue_()
        finally:
            slow_requests[0] -= 1

    await slow.route("**/api/v1/dashboard*", delay_snapshot)
    await slow.goto(page.url)
    await slow.wait_for_function("document.querySelector('#device').options.length === 11")
    await slow.locator("#device").select_option(str(senders[1].uid))
    for viewer in (page, slow):
        await viewer.evaluate("""() => {
        window.renderTimes = [];
        document.querySelector('#dmd').addEventListener('dmd-render', event => {
            window.renderTimes.push(event.detail.upperBoundMs);
        });
    }""")
    collected, attribution = [], [0, 0]
    stop = asyncio.Event()
    metrics = asyncio.create_task(docker_stats(container, collected, stop))
    checks = asyncio.create_task(verify_samples(http, senders, stop, attribution))
    try:
        start = monotonic() + 0.15
        if overload:
            burst, *_ = await asyncio.gather(
                overload_sender(senders[0], count, start, http),
                *(steady_sender(sender, i, count, start) for i, sender in enumerate(senders[1:], 1)),
            )
            affected_loss = burst["explicit_lost_frames"]
        else:
            await asyncio.gather(*(synth(sender, i, count, start, http) for i, sender in enumerate(senders)))
            burst = None
            affected_loss = RATE
        end = monotonic()
        results = await asyncio.gather(*(
            await_device(http, sender, lambda item, preview, expected=(count - affected_loss if i == 0 else count): item["accepted_frames"] == expected)
            for i, sender in enumerate(senders)
        ))
        for index, (item, _) in enumerate(results):
            expected_gap = affected_loss if index == 0 else 0
            assert item["crc_failures"] == item["invalid_records"] == 0
            assert item["tx_gaps"] == item["frame_gaps"] == expected_gap
            assert item["reconnects"] == int(index == 0)
            assert item["receiver_queue_overflows"] == int(overload and index == 0)
        for index, (_, preview) in enumerate(results):
            assert b64decode(preview["pixels"]) == pattern(index, count)
        delays = sorted(await page.evaluate("window.renderTimes"))
        slow_delays = sorted(await slow.evaluate("window.renderTimes"))
    finally:
        stop.set()
        await asyncio.gather(metrics, checks)
        await asyncio.gather(*(sender.close() for sender in senders))
        await slow.close()
    assert attribution[1] == 0
    assert delays and slow_delays and collected
    assert slow_requests[1] == 1
    cpu = [float(row["CPUPerc"].rstrip("%")) for row in collected]
    print(json.dumps({
        "duration_s": round(end - start, 3), "expected_per_device": count,
        "accepted_per_device": [item["accepted_frames"] for item, _ in results],
        "overload": burst,
        "transmit_gaps": sum(item["tx_gaps"] for item, _ in results),
        "source_gaps": sum(item["frame_gaps"] for item, _ in results),
        "attribution_checks": attribution[0], "attribution_errors": attribution[1],
        "sender_write_buffer_peak_bytes": max(sender.write_high_water for sender in senders),
        "receiver_queue_high_water": [item["receiver_queue_high_water"] for item, _ in results],
        "slow_requests_peak": slow_requests[1],
        "slow_canvas_samples": len(slow_delays),
        "slow_canvas_p95_ms": round(slow_delays[round((len(slow_delays) - 1) * .95)], 2),
        "docker_metrics_samples": len(collected), "cpu_mean_pct": round(mean(cpu), 2),
        "cpu_max_pct": max(cpu), "memory_samples": [row["MemUsage"] for row in collected],
        "canvas_samples": len(delays),
        "canvas_upper_bound_ms": {
            str(p): round(delays[round((len(delays) - 1) * p / 100)], 2) for p in (50, 95, 99)
        },
    }, indent=2), flush=True)


async def main(args):
    creds = {uuid4(): (uuid4(), secrets.token_hex(32)) for _ in range(10)}
    with tempfile.TemporaryDirectory(prefix="pinball-compose-") as temp:
        root = Path(temp)
        config = root / "devices.json"
        config.write_text(json.dumps({
            str(uid): {"machine_uid": str(machine), "token": token}
            for uid, (machine, token) in creds.items()
        }))
        config.chmod(0o644)  # The enclosing temporary directory is private on the host.
        override = root / "compose.override.json"
        override.write_text(json.dumps({"services": {"core": {
            "environment": {"PINBALL_CONNECT_DEVICES_FILE": "/run/pinball-devices.json"},
            "volumes": [f"{config}:/run/pinball-devices.json:ro"],
        }}}))
        command = ("docker", "compose", "-p", f"pinball-dashboard-{os.getpid()}",
                   "-f", "compose.yaml", "-f", str(override))

        async def compose(*arguments, capture=False):
            proc = await asyncio.create_subprocess_exec(
                *command, *arguments, env={**os.environ, "PINBALL_CONNECT_PORT": "0",
                                          "PINBALL_CONNECT_BIND": "127.0.0.1"},
                stdout=asyncio.subprocess.PIPE if capture else None,
            )
            output, _ = await proc.communicate()
            if proc.returncode:
                raise RuntimeError(f"Compose {arguments[0]} exited {proc.returncode}")
            return output.decode().strip() if capture else None

        try:
            await compose("up", "--build", "--wait", "--wait-timeout", "60")
            endpoint = await compose("port", "core", "8000", capture=True)
            container = await compose("ps", "-q", "core", capture=True)
            url = f"ws://{endpoint}/api/v1/capture/ws"
            senders = [Sender(url, uid, token) for uid, (_, token) in creds.items()]
            async with AsyncExitStack() as stack:
                http = await stack.enter_async_context(httpx.AsyncClient(base_url=f"http://{endpoint}"))
                browser_driver = await stack.enter_async_context(async_playwright())
                browser = await browser_driver.chromium.launch(
                    executable_path=args.chrome,
                    args=["--disable-background-timer-throttling", "--disable-renderer-backgrounding"],
                )
                stack.push_async_callback(browser.close)
                context = await browser.new_context()
                page = await context.new_page()
                await page.goto(f"http://{endpoint}/")
                await page.wait_for_function("document.querySelector('#device').options.length === 11")
                await recorded(http, page, senders[:2], [list(samples(p))[:args.clip_limit] for p in args.clips])
                await load(http, page, senders[2:], args.duration, container, args.overload)
                # Remove the source from the replacement configuration; only the named volume carries the registry.
                override.write_text(json.dumps({"services": {"core": {}}}))
                await compose("up", "--force-recreate", "--wait", "--wait-timeout", "60")
                restarted_endpoint = await compose("port", "core", "8000", capture=True)
                senders[0].url = f"ws://{restarted_endpoint}/api/v1/capture/ws"
                restarted_http = await stack.enter_async_context(
                    httpx.AsyncClient(base_url=f"http://{restarted_endpoint}")
                )
                item, preview = await await_device(
                    restarted_http, senders[0],
                    lambda item, preview: item["accepted_frames"] == 0 and preview is None,
                )
                assert item["connection"] == "disconnected"
                assert item["machine_uid"] == str(creds[senders[0].uid][0])
                try:
                    sender = senders[0]
                    await sender.open()
                    await await_device(restarted_http, sender, lambda item, preview:
                                       item["connection"] == "connected" and item["history_unknown"] and preview is None)
                    await sender.send(Kind.FULL, bytes([0x81]) * 512, 400_000_000, 100_000)
                    item, preview = await await_device(restarted_http, sender, lambda item, preview: preview is not None)
                    assert item["history_unknown"] and item["frame_gaps"] == item["tx_gaps"] == 0
                    assert int(preview["frame_seq"]) == 100_000
                    print("Replacement: SQLite association survived without source; same boot/epoch restored only by FULL", flush=True)
                finally:
                    await senders[0].close()
        except Exception:
            await compose("logs", "--tail", "30")
            raise
        finally:
            await compose("down", "--volumes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clips", nargs=2, type=Path)
    parser.add_argument("--duration", type=int, default=20)
    parser.add_argument("--chrome", default=CHROME)
    parser.add_argument("--clip-limit", type=int)
    parser.add_argument("--overload", action="store_true")
    asyncio.run(main(parser.parse_args()))
