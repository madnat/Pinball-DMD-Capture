"""Play a WPC-Emu RAW recording through the local Capture interface."""

import argparse
import asyncio
import os
from pathlib import Path
from uuid import UUID

from websockets.exceptions import WebSocketException

from .raw import SHADE_PALETTE, decode_raw
from .registry import configured_devices
from .simulator import CaptureSender, replay_raw

DEFAULT_URL = "ws://127.0.0.1:8000/api/v1/capture/ws"


def run_gui(args, devices):
    import tkinter as tk
    from tkinter import filedialog, ttk

    root = tk.Tk()
    root.title("WPC-Emu RAW Replay")
    panel = ttk.Frame(root, padding=20)
    panel.grid(sticky="nsew")
    filename = tk.StringVar(value="Choose a WPC-Emu RAW file")
    selection = tk.StringVar(value=str(next(iter(devices))))
    title = tk.StringVar(value=args.game_title)
    rom = tk.StringVar(value=args.rom_revision)
    connection = tk.StringVar(value="Idle")
    detail = tk.StringVar()
    loop = asyncio.new_event_loop()
    task = None
    closing = False
    groups = []
    image = tk.PhotoImage(width=128, height=32)
    display = tk.Label(panel, bg=SHADE_PALETTE[0], padx=0, pady=0)
    display.grid(row=0, columnspan=2, pady=(0, 14))

    def preview(group):
        pixels = group.shades() if group else bytes(4096)
        image.put(" ".join(
            "{" + " ".join(SHADE_PALETTE[pixel] for pixel in pixels[i:i + 128]) + "}"
            for i in range(0, len(pixels), 128)
        ))
        display.image = image.zoom(4)
        display.configure(image=display.image)

    def status(state, sent):
        connection.set(state)
        progress.configure(value=sent)
        detail.set(f"{sent:,} of {len(groups) * 3:,} planes sent")

    def load():
        nonlocal groups
        path = filedialog.askopenfilename(filetypes=[("WPC-Emu RAW", "*.raw"), ("All files", "*")])
        if path:
            filename.set(Path(path).name)
            try:
                groups = decode_raw(Path(path).read_bytes())
            except (OSError, ValueError) as error:
                groups = []
                preview(None)
                start.configure(state="disabled")
                connection.set("File error")
                detail.set(str(error))
                progress.configure(value=0)
            else:
                preview(groups[0])
                progress.configure(maximum=len(groups) * 3)
                status("Ready", 0)
                start.configure(state="normal")

    def set_running(running):
        choose.configure(state="disabled" if running else "normal")
        device.configure(state="disabled" if running else "readonly")
        start.configure(state="disabled" if running else "normal")
        stop.configure(state="normal" if running else "disabled")

    async def play(sender):
        status("Connecting", 0)
        try:
            await replay_raw(sender, groups, status, preview)
        except asyncio.CancelledError:
            connection.set("Stopped")
            raise
        except (OSError, ValueError, WebSocketException, RuntimeError) as error:
            connection.set("Replay error")
            detail.set(str(error))
        finally:
            set_running(False)

    def begin():
        nonlocal task
        uid = UUID(selection.get())
        set_running(True)
        task = loop.create_task(play(CaptureSender(args.url, uid, devices[uid])))

    def cancel():
        if task is not None and not task.done() and not task.cancelling():
            stop.configure(state="disabled")
            task.cancel()

    def close_window():
        nonlocal closing
        closing = True
        cancel()

    def tick():
        loop.call_soon(loop.stop)
        loop.run_forever()
        if closing and (task is None or task.done()):
            root.destroy()
        else:
            root.after(1, tick)

    choose = ttk.Button(panel, text="Choose RAW…", command=load)
    choose.grid(row=1, column=0, sticky="w")
    ttk.Label(panel, textvariable=filename).grid(row=1, column=1, sticky="w")
    ttk.Label(panel, text="Simulator device").grid(row=2, column=0, sticky="w", pady=4)
    device = ttk.Combobox(panel, state="readonly", width=38, textvariable=selection, values=list(map(str, devices)))
    device.grid(row=2, column=1, sticky="ew")
    for row, label, variable in [(3, "Game title (optional)", title), (4, "ROM revision (optional)", rom)]:
        ttk.Label(panel, text=label).grid(row=row, column=0, sticky="w", pady=4)
        ttk.Entry(panel, textvariable=variable).grid(row=row, column=1, sticky="ew")
    start = ttk.Button(panel, text="Start", state="disabled", command=begin)
    start.grid(row=5, column=0, sticky="w")
    stop = ttk.Button(panel, text="Stop", state="disabled", command=cancel)
    stop.grid(row=5, column=1, sticky="w")
    progress = ttk.Progressbar(panel)
    progress.grid(row=6, columnspan=2, sticky="ew", pady=8)
    ttk.Label(panel, textvariable=connection).grid(row=7, column=0, sticky="w")
    ttk.Label(panel, textvariable=detail, wraplength=360).grid(row=7, column=1, sticky="w")
    preview(None)
    root.protocol("WM_DELETE_WINDOW", close_window)
    root.after(0, tick)
    try:
        root.mainloop()
    finally:
        if task and not task.done():
            task.cancel()
            loop.run_until_complete(asyncio.gather(task, return_exceptions=True))
        loop.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--gui", action="store_true")
    mode.add_argument("--raw", type=Path)
    parser.add_argument("--url", default=DEFAULT_URL)
    parser.add_argument("--devices-file", type=Path, default=os.getenv("PINBALL_CONNECT_DEVICES_FILE"))
    parser.add_argument("--device", type=UUID, help="Device UUID, required when multiple devices are configured")
    parser.add_argument("--game-title", default="")
    parser.add_argument("--rom-revision", default="")
    args = parser.parse_args()
    try:
        devices = {uid: token for uid, _, token in configured_devices(args.devices_file)}
        if not devices:
            raise ValueError("Supply a device provisioning file with --devices-file or PINBALL_CONNECT_DEVICES_FILE")
        if args.gui:
            run_gui(args, devices)
            return
        uid = args.device or (next(iter(devices)) if len(devices) == 1 else None)
        if uid not in devices:
            raise ValueError("Select a configured simulator with --device")
        groups = decode_raw(args.raw.read_bytes())
        metadata = " / ".join(value for value in (args.game_title, args.rom_revision) if value)
        print(f"{args.raw.name}: {len(groups):,} image groups" + (f" ({metadata})" if metadata else ""))

        def status(state, sent):
            if state != "Connected" or sent == 0:
                print(f"{state} · {sent:,}/{len(groups) * 3:,} planes sent", flush=True)

        asyncio.run(replay_raw(CaptureSender(args.url, uid, devices[uid]), groups, status))
    except (OSError, ValueError, KeyError, TypeError, WebSocketException, RuntimeError, ImportError) as error:
        parser.exit(1, f"Replay error: {error}\n")
    except KeyboardInterrupt:
        parser.exit(130, "Replay stopped\n")


if __name__ == "__main__":
    main()
