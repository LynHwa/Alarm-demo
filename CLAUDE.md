# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

Single-file Windows desktop alarm clock built with Python standard library. Features real-time clock display, multi-alarm management with snooze, dark-themed GUI via tkinter, and JSON persistence.

## Commands

```powershell
# Run the app
python alarm_clock.py

# Run with full PATH (if Git/Python not on current session PATH)
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User"); python alarm_clock.py
```

No build step, no tests, no linting configured. Pure standard library — zero dependencies.

## Architecture

**`alarm_clock.py`** — the entire application, ~1400 lines including detailed Chinese-language educational comments.

Three classes plus one module-level helper:

| Component | Purpose |
|-----------|---------|
| `_center_window_on_screen(window, w, h)` | Module-level helper — centers any tkinter window on screen |
| `Alarm` | Data model: hour, minute, enabled, label, snoozed_until. Serializable to/from JSON dict via `to_dict()` / `from_dict()` |
| `AlarmPopup(tk.Toplevel)` | Modal popup when alarm fires. Plays alternating-frequency beeps via `winsound.Beep` on a daemon thread. Returns `"dismiss"` or `"snooze"` result |
| `AlarmClock` | Main tkinter app. Owns the `Tk` root, builds all UI, runs the 200ms clock tick and 1s alarm check loop |

Key design points:
- **Windows-only** — `winsound.Beep` has no Linux/macOS equivalent. Sound plays in a `daemon=True` thread gated by a `threading.Event` stop signal.
- **Alarm check** uses 1-second polling via `root.after(1000, …)`. It blocks on a modal popup (`wait_window`), so only one alarm fires at a time.
- **Dedup** via `triggered_alarms_today: set[str]` — prevents same-minute re-triggers. Clears on date change.
- **Snooze** is in-memory only (`snoozed_until` datetime, not persisted). Default 5 minutes (`SNOOZE_MINUTES`).
- **Persistence** — `alarms.json` alongside the script, read on startup, written on every mutation (add/remove/toggle).

## Configuration

All constants at module top-level:
- `CONFIG_FILE` — auto-derived from script location
- `SNOOZE_MINUTES` — default 5
- `DEFAULT_BEEP_FREQ` / `DEFAULT_BEEP_DURATION` — 800Hz / 500ms
- `THEME` dict — Catppuccin-inspired dark color scheme (keyed by role: `bg`, `fg`, `accent`, `danger`, etc.)

Alarm data shape (`alarms.json`):
```json
[{"hour": 8, "minute": 0, "enabled": true, "label": "起床"}]
```
