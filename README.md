
# Audio Share TUI (`as-tui`)

A lightweight, zero-dependency terminal UI (TUI) wrapper for [`audio-share`](https://github.com/mkckr0/audio-share) (`as-cmd`) on Linux. Built with Python's standard `curses` library, it automatically detects USB tethering interfaces, lets you tweak audio parameters on the fly, and cleanly stops the server on exit.

## Features

- **USB Tethering Auto-Detection:** Prioritizes USB tethering interfaces (`enx*`, `usb*`) over Wi-Fi so you don't have to look up your changing IP address every time you plug in your phone.
- **Live Configuration:** Switch network interfaces, ports, PCM encoding, channels (Mono/Stereo), sample rate, and buffer size with arrow keys—auto-restarts the server when running.
- **Live Log Pane:** View `as-cmd` output directly inside the TUI to catch unsupported audio formats or connection issues immediately.
- **Clean Process Handling:** Automatically terminates `as-cmd` when you quit, preventing leftover background processes and "address already in use" errors.
- **Zero External Dependencies:** Uses only Python 3's built-in libraries.

## Requirements

- Linux with Python 3 and `iproute2` (`ip` command)
- [`as-cmd`](https://github.com/mkckr0/audio-share/releases) binary (Audio Share server for Linux)
- Audio Share app installed on your Android device

## Installation

1. Download `as-cmd` from the [audio-share releases](https://github.com/mkckr0/audio-share/releases) and place it in `~/Downloads/as-cmd` (or update the `AS_CMD` path at the top of `as-tui.py` to match where you store it, such as `~/.local/bin/as-cmd`).
2. Make both files executable:
   ```bash
   chmod +x ~/Downloads/as-cmd ~/as-tui.py



3. Run the TUI:
```bash
~/as-tui.py

```



*(Optional)* Add an alias to your `~/.bashrc` to launch it from anywhere:

```bash
alias astui='~/as-tui.py'

```

## Usage (USB Audio)

Because `audio-share` streams audio over UDP (which `adb reverse` does not tunnel), **USB tethering** is the recommended way to stream over a cable:

1. Connect your phone via USB and enable **USB tethering** in Android Settings.
2. Launch `as-tui.py` (press `r` if you enabled USB tethering after opening the app).
3. Press `s` or `Space` to start the server.
4. Open the **Audio Share** app on your phone, enter the IP and port shown at the top of the TUI, and tap play.

## Controls

| Key | Action |
| --- | --- |
| `↑` / `↓` or `k` / `j` | Navigate settings |
| `←` / `→` or `h` / `l` / `Enter` | Cycle option value (auto-restarts server if running) |
| `s` or `Space` | Start / Stop `as-cmd` |
| `r` | Refresh network interfaces and IPs |
| `q` | Stop `as-cmd` cleanly and quit |

## Configurable Options

* **Interface / IP:** Auto-detected active IPv4 interfaces (USB tethering listed first)
* **Port:** `65530`, `8082`, `8080`
* **Encoding:** `s16`, `s24`, `s32`, `f32`, `s8` *(availability depends on your sound card)*
* **Channels:** `2` (Stereo), `1` (Mono)
* **Sample Rate:** `48000`, `44100`, `96000` Hz
* **Buffer (`-b`):** `1024`, `2048`, `4096`, `8192`

```

```
