# What this tool does — full transparency

Game Optimizer is an open-source Windows tweaker. It contains **no installer, no network
calls, no telemetry, and no obfuscated code**. Everything it does is plain Python you can
read in [`optimizer/`](optimizer/). This document lists **every change it makes**, the exact
registry value or command involved, and **how to undo each one by hand** — so you never have
to trust the tool blindly.

## Why Windows may flag it

`launch.bat` is an unsigned script downloaded from the internet. On Windows 11, **Smart App
Control** and **SmartScreen** block unsigned files that don't yet have a reputation. This is
expected for a new open-source project and does **not** mean the file is malicious — it just
isn't code-signed. See the README's *"If Windows blocks the file"* section for the safe way
to run it (run from source with `py app.py`).

## What it does NOT do

- No internet connection, no downloads, no telemetry, no data collection.
- No files added to startup; the standby-memory purge runs only while the app is open.
- No deletion of files or system components.
- Nothing runs in the background after you close the window (except nothing — the purge
  thread is a daemon that dies with the app).

## How to apply / revert inside the tool

Every change has an **APPLY** and a **REVERT** button. *Revert All* restores defaults for
everything you turned on. Changes are only made when you click — opening the app changes
nothing on its own.

---

## Every change, with manual undo

> "Default" = the normal Windows value. Reverting in the app, or setting these back by hand,
> fully restores stock behavior. Items marked **reboot** need a restart to fully take effect
> or to fully undo.

### Kernel & latency — [`optimizer/tweaks/kernel.py`](optimizer/tweaks/kernel.py)

| Tweak | Exact change | Default | Manual undo |
|---|---|---|---|
| Disable Dynamic Ticking **(reboot)** | `bcdedit /set disabledynamictick yes` | `no` | Admin cmd: `bcdedit /set disabledynamictick no` |
| High-Frequency Mouse Polling | `HKLM\SYSTEM\CurrentControlSet\Services\mouclass\Parameters\MouseDataQueueSize` = `16` | `100` | Set the value back to `100` (or delete it) |
| High-Frequency Keyboard Polling | `HKLM\...\Services\kbdclass\Parameters\KeyboardDataQueueSize` = `16` | `100` | Set the value back to `100` (or delete it) |
| Max CPU for Foreground | `HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile\SystemResponsiveness` = `0` | `20` | Set the value back to `20` |

### Process & scheduling — [`optimizer/tweaks/process.py`](optimizer/tweaks/process.py)

| Tweak | Exact change | Default | Manual undo |
|---|---|---|---|
| Boost Foreground Game Priority | `HKLM\SYSTEM\CurrentControlSet\Control\PriorityControl\Win32PrioritySeparation` = `26` (0x1A) | `2` | Set the value back to `2` |
| Kill DiagTrack Telemetry | `sc stop DiagTrack` + `sc config DiagTrack start=disabled` | service `start=auto`/`demand` | Admin cmd: `sc config DiagTrack start=auto` then `sc start DiagTrack` |
| Block GameDVR Recording | `HKCU\...\GameDVR\AppCaptureEnabled` = `0` and `HKCU\System\GameConfigStore\GameDVR_Enabled` = `0` | `1` | Set both values back to `1` |

### RAM & virtual memory — [`optimizer/tweaks/memory.py`](optimizer/tweaks/memory.py)

| Tweak | Exact change | Default | Manual undo |
|---|---|---|---|
| Standby Memory Purge | Calls `ntdll!NtSetSystemInformation` every 60s to flush the standby cache. **Runs only while the app is open**; nothing persists. | not running | Click REVERT, or just close the app |
| Disable Memory Compression | PowerShell: `Disable-MMAgent -MemoryCompression` | enabled | Admin PowerShell: `Enable-MMAgent -MemoryCompression` |

### GPU & power — [`optimizer/tweaks/gpu_power.py`](optimizer/tweaks/gpu_power.py)

| Tweak | Exact change | Default | Manual undo |
|---|---|---|---|
| High Performance Plan · no Core Parking | `powercfg /setactive 8c5e7fda-...` and sets min processor state to `100` | Balanced plan `381b4222-...` | Admin cmd: `powercfg /setactive 381b4222-f694-41f0-9685-ff5bb260df2e` |
| Force Fullscreen Exclusive | `HKCU\System\GameConfigStore\GameDVR_FSEBehavior` = `2` | `0` | Set the value back to `0` |

---

## Verify it yourself before running

1. Read the source — it's four small files in [`optimizer/tweaks/`](optimizer/tweaks/) plus
   [`optimizer/app.py`](optimizer/app.py) (the GUI).
2. Optionally create a **System Restore point** first (`Create a restore point` in Start) so
   you have a one-click rollback in addition to the app's Revert buttons.
3. Run from source in an Administrator terminal: `cd optimizer` then `py app.py`.

Found something concerning? Open an issue on
[GitHub](https://github.com/kbruh64/Swills-Remade).
