# Swills Remade
Swills cost money so free swills yay

## Install (recommended: run from source)
This is the cleanest way to run it. There's no unsigned `.bat` for Windows **Smart App Control** to
flag, and the code stays fully readable the whole time.

1. Get the source: `git clone https://github.com/kbruh64/Swills-Remade` (or **Code → Download ZIP** on GitHub and extract).
2. Open an **Administrator** terminal: right-click Start → **Terminal (Admin)** (or PowerShell as administrator).
3. `cd` into the `optimizer` folder.
4. Run `py app.py` (or `python app.py`). The tool opens — **nothing changes until you click Apply**, and every change has a Revert.
5. **Reboot** so the Dynamic Tick and kernel changes fully take effect.

Administrator rights are needed because the tweaks edit protected registry keys and services.

**Want to know exactly what it changes before running?** See [SECURITY.md](SECURITY.md) — it lists
every registry value, service, and command the tool touches, and how to undo each one by hand.

## Optional: the one-click launcher
You can instead download [`optimizer/launch.bat`](optimizer/launch.bat), right-click it, and choose
**Run as administrator**. It finds Python and opens the same tool.

Note: because the `.bat` is **unsigned and new**, Windows 11 **Smart App Control** / SmartScreen may
block it. That is expected and it is **not a warning you should try to bypass** — if it's blocked, use
the run-from-source method above. **Do not turn Smart App Control off** for this: it can only be
disabled once and cannot be re-enabled without resetting Windows.

## Requirements
- Windows 10 or 11
- Python 3.10+

## Notes
- The website (`index.html`) leads with the **run-from-source** install, plus a full **Tweak ledger** listing every change.
- No installer is included; you run the Python source directly (recommended) or use the optional `launch.bat`.
