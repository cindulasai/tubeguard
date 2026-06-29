# Porting TubeGuard into sibling app quota guards

Use this reference when the user asks for “same as TubeGuard, but for Netflix/Prime Video/Disney/etc.” The class of work is a Fire TV app quota daemon: schedule windows + carry-forward quota + hard stop + ADB foreground detection + force-stop enforcement.

## Durable pattern

1. Start from the TubeGuard structure, but keep the new skill independent:
   - `~/.hermes/skills/smart-home/<appguard>/SKILL.md`
   - `SPEC.md`, `PLAN.md`, `README.md`, `pyproject.toml`
   - `scripts/<appguard>.sh`
   - `src/<appguard>/{policy,config,db,device,daemon,cli}.py`
   - `tests/test_policy.py`
2. Keep policy logic app-agnostic and TDD-tested first:
   - slot windows
   - carry-forward
   - hard stop
   - reset time
   - exhausted quota
   - non-target-app foreground state
3. Change only app-specific device detection/enforcement in `device.py`:
   - foreground function name (`netflix_foreground`, `youtube_foreground`, etc.)
   - package tuple (`NETFLIX_PACKAGES`, `YOUTUBE_PACKAGES`, etc.)
   - force-stop function name
4. Use a separate runtime state directory per app:
   - `~/.tubeguard/` for YouTube
   - `~/.flixguard/` for Netflix
   - never share quota DBs between apps unless user explicitly asks for a combined quota.
5. Use a separate launchd/systemd label per app:
   - `com.fink.tubeguard`
   - `com.fink.flixguard`
6. Run both static and live checks before calling it active/reliable:
   - `PYTHONPATH=src pytest -q tests`
   - `python -m compileall -q src tests`
   - sensitive-data scan on package files
   - `scripts/<appguard>.sh status`
   - launchd/systemd service listed
   - daemon log heartbeat
   - at least one live foreground app detection and allow/block decision

## Netflix package IDs used for FlixGuard

```python
NETFLIX_PACKAGES = (
    "com.netflix.ninja",       # Fire TV Netflix
    "com.netflix.mediaclient", # common Android Netflix
)
```

## Publication safety

Before making a repo/package ready, remove or avoid:

- real local device IPs;
- public IPs;
- usernames/home paths;
- runtime DBs/logs;
- package caches and `__pycache__`;
- Telegram/chat identifiers;
- tokens or credentials.

Use placeholder examples such as `192.168.1.100` in docs and keep real device IPs only in `~/.<appguard>/config.yaml`, not in the skill package.

## Pitfalls learned

- Blind text replacement from TubeGuard to a sibling guard can produce bad docs like “Netflix Shorts.” Always run a residual-term scan for stale source-app concepts and manually clean docs/tests.
- `pgrep -af <daemon>` can include the current shell command. Verify the real daemon with `launchctl list | grep <label>` and `ps -p <pid> -o pid,ppid,etime,command`.
- If `StandardOutPath` points at the same file as the daemon’s rotating logger, logs can duplicate. Use `daemon.log` for app logging and `daemon.stdout.log` for launchd stdout.
- A guard can be active while one TV is unreachable. Report this honestly: active daemon + monitored connected TVs + unreachable TVs pending ADB reconnect.
