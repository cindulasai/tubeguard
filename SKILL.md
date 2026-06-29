---
name: tubeguard
description: Use when asked to manage, configure, test, start, stop, or troubleshoot TubeGuard, a Fire TV YouTube watch-time quota daemon that blocks all YouTube playback outside configured schedule slots or after daily quota is exhausted.
version: 0.1.0
author: Hermes Agent + community
license: MIT
metadata:
  hermes:
    tags: [fire-tv, adb, youtube, parental-controls, smart-home, quotas]
    related_skills: [clawshorts, hermes-agent]
---

# TubeGuard

## Overview

TubeGuard limits total YouTube watch time on Fire TV devices. It counts both regular videos and Shorts as YouTube time, then blocks YouTube when the current schedule window is closed, the earned daily quota is exhausted, or hard stop time is reached.

This is separate from ClawShorts:

- **ClawShorts** limits YouTube Shorts only.
- **TubeGuard** limits all YouTube playback.

## When to Use

Use this skill when the user asks to:

- limit total YouTube watch time on Fire TV;
- configure schedule windows or daily quotas;
- add/test TV devices for YouTube blocking;
- start/stop/check the TubeGuard daemon;
- reset or inspect usage counters;
- package TubeGuard for GitHub, Hermes Hub, or OpenClaw/ClawHub.

## Commands

Primary entry point:

```bash
~/.hermes/skills/smart-home/tubeguard/scripts/tubeguard.sh <command>
```

Common commands:

| Command | Purpose |
|---|---|
| `init` | Create default config and database |
| `add <IP> <NAME>` | Add or update a Fire TV device |
| `list` | List configured devices |
| `status [IP]` | Show connection, YouTube foreground state, quota, and allow/block decision |
| `reset [IP]` | Reset today's usage for all devices or one device |
| `history` | Show usage history |
| `block <IP>` | Force-stop YouTube immediately on one TV |
| `config` | Print YAML config |
| `install` | Install user daemon (launchd/systemd user service) |
| `uninstall` | Remove user daemon |

## Default Policy

- Service day resets at `06:00`.
- Hard stop at `22:00`.
- Default slots:
  - `06:00–10:00`, 30 minutes
  - `14:00–16:00`, 30 minutes
  - `19:00–22:00`, 30 minutes
- TubeGuard shares one global per-device streaming quota database with FlixGuard and StreamGuard: `~/.firetv_streaming_quota/streaming_quota.db`.
- `carry_forward: false` is the strict production policy: each window has its own 30-minute quota across all streaming apps combined.
- Watching 20 minutes of Netflix plus 10 minutes of YouTube exhausts the current window.
- Unused time does not carry to later windows.
- Next day starts fresh.
- The daemon sends a 5-minute warning, then a polished final message with the exact next watch window before force-stopping YouTube.

Config file:

```text
~/.tubeguard/config.yaml
```

## Reusing This Pattern

TubeGuard is one app-specific instance of the broader Fire TV app-quota guard pattern. For new or generic guards, first load `fire-tv-app-quota-guards`; it captures the class-level workflow, activation rules, security checklist, and session-derived StreamGuard lessons. Use `references/app-quota-guard-porting.md` only for TubeGuard-specific porting details.

Important: generic broad blockers should be built/package-ready but kept inactive unless the user explicitly asks to activate them, especially when narrower app-specific daemons are already running.

## Reliability Rules

Before saying TubeGuard is reliable, verify the full live checklist in `references/live-validation.md`. Minimum checks:

1. `adb devices -l` shows each TV as `device`.
2. `tubeguard status <IP>` correctly reports YouTube foreground state.
3. During an allowed slot with quota remaining, YouTube is allowed and usage increases after two polls.
4. Outside slots, after hard stop, or after quota exhaustion, YouTube is force-stopped.
5. Non-YouTube apps are not blocked.
6. Both TV1 and TV2 are tested.
7. Unit tests pass:

```bash
cd ~/.hermes/skills/smart-home/tubeguard
PYTHONPATH=src pytest -q tests
```



## Fire TV Guard Security Watchdog

A Hermes cron watchdog monitors guard logs and ADB state every 5 minutes and notifies the user only when suspicious activity appears. It watches for block events, daemon errors, repeated TV connection failures, ADB `offline`/`unauthorized` states, and accidental activation of broad generic blockers that should remain inactive.

Watchdog script:

```text
~/.hermes/scripts/fire_tv_guard_watchdog.py
```

Cron job:

```text
fire-tv-guard-security-watchdog
```

## Safety Notes

- Only private LAN IPs are accepted.
- ADB must be enabled only on a trusted private network.
- Do not publish real user IPs, logs, Telegram IDs, or local usernames.
- Keep schedule/quota changes in config so future adjustments do not require code changes.
