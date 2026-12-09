#!/usr/bin/env python3
import curses
import os
import subprocess
import threading
from collections import deque

AS_CMD = os.path.expanduser("~/Downloads/as-cmd")

ENCODINGS = ["s16", "s24", "s32", "f32", "s8"]
CHANNELS = ["2", "1"]
SAMPLE_RATES = ["48000", "44100", "96000"]
BUFFERS = ["1024", "2048", "4096", "8192"]
PORTS = ["65530", "8082", "8080"]


def get_interfaces():
    """Return list of (label, ip) with USB tethering interfaces first."""
    usb_ifaces = []
    other_ifaces = []
    try:
        out = subprocess.check_output(["ip", "-br", "-4", "a"], text=True)
        for line in out.splitlines():
            parts = line.split()
            if len(parts) < 3 or parts[0] == "lo":
                continue
            iface = parts[0]
            ip = parts[2].split("/")[0]
            if iface.startswith(("enx", "usb")):
                usb_ifaces.append((f"USB ({iface})", ip))
            else:
                other_ifaces.append((iface, ip))
    except Exception:
        pass
    result = usb_ifaces + other_ifaces
    return result if result else [("None found (press r)", "127.0.0.1")]


def main(stdscr):
    curses.curs_set(0)
    curses.start_color()
    curses.use_default_colors()
    curses.init_pair(1, curses.COLOR_GREEN, -1)   # Running / Highlight
    curses.init_pair(2, curses.COLOR_RED, -1)     # Stopped / Error
    curses.init_pair(3, curses.COLOR_CYAN, -1)    # Header / Labels
    curses.init_pair(4, curses.COLOR_YELLOW, -1)  # Selected row
    stdscr.timeout(200)

    ifaces = get_interfaces()
    state = {
        "iface_idx": 0,
        "port_idx": 0,
        "enc_idx": 0,      # s16
        "ch_idx": 0,       # 2 (Stereo)
        "rate_idx": 0,     # 48000
        "buf_idx": 2,      # 4096
    }

    cursor = 0
    proc = None
    logs = deque(maxlen=12)
    logs.append("Ready. Press [s] or [Space] to start Audio Share.")

    def read_output(p):
        for line in iter(p.stdout.readline, ""):
            logs.append(line.strip())
        p.stdout.close()

    def stop_server():
        nonlocal proc
        if proc and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=2)
            except subprocess.TimeoutExpired:
                proc.kill()
            logs.append("--- Server stopped ---")
        proc = None

    def start_server():
        nonlocal proc
        stop_server()
        if not os.path.exists(AS_CMD):
            logs.append(f"ERROR: {AS_CMD} not found!")
            return
        _, ip = ifaces[state["iface_idx"]]
        port = PORTS[state["port_idx"]]
        cmd = [
            AS_CMD,
            "-b", BUFFERS[state["buf_idx"]],
            f"--encoding={ENCODINGS[state['enc_idx']]}",
            f"--channels={CHANNELS[state['ch_idx']]}",
            f"--sample-rate={SAMPLE_RATES[state['rate_idx']]}",
            f"--bind={ip}:{port}",
        ]
        logs.append(f"$ {' '.join(cmd)}")
        proc = subprocess.Popen(
            cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
        )
        threading.Thread(target=read_output, args=(proc,), daemon=True).start()

    try:
        while True:
            stdscr.erase()
            h, w = stdscr.getmaxyx()
            running = proc is not None and proc.poll() is None
            iface_name, ip = ifaces[state["iface_idx"]]
            port = PORTS[state["port_idx"]]

            # Header
            title = " AUDIO SHARE TUI "
            try:
                stdscr.addstr(0, 2, title, curses.A_BOLD | curses.color_pair(3))
                status_txt = "● RUNNING" if running else "○ STOPPED"
                status_col = curses.color_pair(1 if running else 2) | curses.A_BOLD
                stdscr.addstr(0, len(title) + 4, status_txt, status_col)
                stdscr.addstr(1, 2, f"Connect phone app to ->  {ip}:{port}", curses.A_BOLD)
            except curses.error:
                pass

            # Settings menu
            items = [
                ("Interface / IP", f"{iface_name}  [{ip}]"),
                ("Port", port),
                ("Encoding", ENCODINGS[state["enc_idx"]]),
                ("Channels", "2 (Stereo)" if CHANNELS[state["ch_idx"]] == "2" else "1 (Mono)"),
                ("Sample Rate", f"{SAMPLE_RATES[state['rate_idx']]} Hz"),
                ("Buffer (-b)", BUFFERS[state["buf_idx"]]),
            ]

            for i, (label, val) in enumerate(items):
                y = 3 + i
                prefix = "> " if i == cursor else "  "
                attr = curses.color_pair(4) | curses.A_BOLD if i == cursor else curses.A_NORMAL
                line = f"{prefix}{label:<16}: < {val} >"
                try:
                    stdscr.addstr(y, 2, line[: w - 3], attr)
                except curses.error:
                    pass

            # Controls bar
            ctrl_y = 3 + len(items) + 1
            controls = "[Up/Down] Select  [Left/Right] Change  [s/Space] Start/Stop  [r] Refresh IP  [q] Quit"
            try:
                stdscr.addstr(ctrl_y, 2, controls[: w - 3], curses.color_pair(3))
                stdscr.addstr(ctrl_y + 2, 2, "--- Live Logs ---", curses.A_DIM)
            except curses.error:
                pass

            # Logs pane
            for idx, log_line in enumerate(logs):
                ly = ctrl_y + 3 + idx
                if ly >= h - 1:
                    break
                try:
                    stdscr.addstr(ly, 2, log_line[: w - 3])
                except curses.error:
                    pass

            stdscr.refresh()
            key = stdscr.getch()

            if key in (ord("q"), ord("Q")):
                break
            elif key in (curses.KEY_UP, ord("k")):
                cursor = (cursor - 1) % len(items)
            elif key in (curses.KEY_DOWN, ord("j")):
                cursor = (cursor + 1) % len(items)
            elif key in (curses.KEY_LEFT, curses.KEY_RIGHT, ord("h"), ord("l"), 10):
                step = -1 if key in (curses.KEY_LEFT, ord("h")) else 1
                if cursor == 0:
                    state["iface_idx"] = (state["iface_idx"] + step) % len(ifaces)
                elif cursor == 1:
                    state["port_idx"] = (state["port_idx"] + step) % len(PORTS)
                elif cursor == 2:
                    state["enc_idx"] = (state["enc_idx"] + step) % len(ENCODINGS)
                elif cursor == 3:
                    state["ch_idx"] = (state["ch_idx"] + step) % len(CHANNELS)
                elif cursor == 4:
                    state["rate_idx"] = (state["rate_idx"] + step) % len(SAMPLE_RATES)
                elif cursor == 5:
                    state["buf_idx"] = (state["buf_idx"] + step) % len(BUFFERS)
                if running:
                    start_server()  # Auto-restart with new setting
            elif key in (ord("s"), ord("S"), ord(" ")):
                if running:
                    stop_server()
                else:
                    start_server()
            elif key in (ord("r"), ord("R")):
                ifaces = get_interfaces()
                state["iface_idx"] = 0
                logs.append("Refreshed network interfaces.")
    finally:
        stop_server()


if __name__ == "__main__":
    curses.wrapper(main)
