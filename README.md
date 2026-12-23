# TubeGuard

Free, open-source hobby project. No affiliation.

> A Fire TV YouTube watch-time quota daemon. Counts every second of YouTube — regular videos *and* Shorts — then blocks YouTube outside your configured schedule or after your daily quota is used up.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](pyproject.toml)
[![Platform: Fire TV / ADB](https://img.shields.io/badge/platform-Fire%20TV%20%2F%20ADB-orange.svg)](#requirements)

## Why TubeGuard

TubeGuard exists to give families a simple, dependable way to limit *total* YouTube time on a Fire TV — not just Shorts, not just one app surface, but everything YouTube plays. It works at the device level via ADB, so there is nothing to install on the TV itself beyond enabling ADB debugging once.

It pairs naturally with:

- **[ClawShorts](../clawshorts)** — limits YouTube Shorts only.
- **[FlixGuard](../flixguard)** — limits Netflix only.
- **[StreamGuard](../streamguard)** — generic broad streamer for any video app.

## Features

- **Per-device quota** — each Fire TV tracks its own daily YouTube time in SQLite.
- **Schedule windows** — define morning/afternoon/evening slots; YouTube is blocked outside them.
- **Hard-stop times** — force stop at a specific clock time (e.g. bedtime).
- **Foreground polling** — uses `dumpsys window` to detect the real foreground app, not just the launcher.
- **Grace + final notices** — pops the YouTube app to show a 5-minute warning, then a final next-window notice.
- **No TV-side install** — 100% daemon-driven via ADB over your LAN.

## How it decides

Every poll tick, TubeGuard checks:

1. Is the device reachable over ADB?
2. Is YouTube (or a recognized YouTube webview) the foreground app?
3. Is the current time inside an active schedule slot?
4. Is today's accumulated usage below the earned quota?
5. Has the hard-stop time been reached?

If any check fails → fire the block path (5-minute notice, then `am force-stop` on the YouTube package).

## Install

```bash
git clone https://github.com/cindulasai/tubeguard
cd tubeguard
pip install -e .
```

Enable ADB debugging on the Fire TV: **Settings → My Fire TV → Developer Options → ADB Debugging → ON**. Note the TV's IP address (e.g. `192.168.1.100`).

Add your first device:

```bash
./scripts/tubeguard.sh add 192.168.1.100 tv1
./scripts/tubeguard.sh start tv1
```

## CLI quick reference

```bash
tubeguard add <ip> <name>          # register a Fire TV
tubeguard remove <name>            # unregister
tubeguard start <name>             # start the daemon for one device
tubeguard stop <name>              # stop one device's daemon
tubeguard status                   # show all devices, slots, usage, decisions
tubeguard test <ip>                # dump live decision output for a device
tubeguard reset <name>             # zero today's usage counter
```

## Configuration

Default config lives at `~/.tubeguard/config.yaml`. Schedule windows and quotas are per-device; everything else has sensible defaults.

```yaml
devices:
  tv1:
    ip: 192.168.1.100
    name: living-room
    morning:
      start: "06:30"
      end:   "08:00"
      minutes: 30
    evening:
      start: "17:00"
      end:   "21:00"
      minutes: 90
    hard_stop: "21:00"
```

## Requirements

- Python 3.11+
- `adb` on your PATH (or `~/.local/bin/adb`)
- Fire TV on the same LAN with ADB debugging enabled
- Trusted, password-protected Wi-Fi (ADB has no authentication — see [SECURITY](#security))

## Security

> ⚠️ ADB debugging on Fire TV has **no built-in authentication**. Anyone on the same network who can reach your TV's ADB port can connect without a password. Only run TubeGuard on a trusted, password-protected home network. Disable ADB debugging when the limiter isn't needed.

TubeGuard does not store credentials, does not call home, and does not write outside `~/.tubeguard/`. No Telegram IDs, tokens, or personal data are collected.

## Testing

```bash
pip install -e ".[test]"
pytest -v
```

The test suite covers the SQLite quota engine, slot resolution, foreground detection, and force-stop logic with monkeypatched ADB calls — no real TV required.

## License

MIT — see [LICENSE](LICENSE).