"""Process & thread management tweaks."""
import subprocess
import winreg

TWEAKS = {
    "win32_priority_sep": {
        "label": "Boost Foreground Game Priority",
        "description": "Sets Win32PrioritySeparation to 26 (0x1A) — massive CPU chunks for the active game window.",
        "apply": lambda: _set_reg(
            winreg.HKEY_LOCAL_MACHINE,
            r"SYSTEM\CurrentControlSet\Control\PriorityControl",
            "Win32PrioritySeparation",
            26,
            winreg.REG_DWORD,
        ),
        "revert": lambda: _set_reg(
            winreg.HKEY_LOCAL_MACHINE,
            r"SYSTEM\CurrentControlSet\Control\PriorityControl",
            "Win32PrioritySeparation",
            2,
            winreg.REG_DWORD,
        ),
    },
    "diagtrack": {
        "label": "Kill DiagTrack Telemetry Service",
        "description": "Stops and disables the Connected User Experiences & Telemetry service to kill background disk I/O.",
        "apply": lambda: _svc_set("DiagTrack", "disabled"),
        "revert": lambda: _svc_set("DiagTrack", "auto"),
    },
    "game_dvr": {
        "label": "Block GameDVR Background Recording",
        "description": "Disables AppCaptureEnabled and GameDVR_Enabled to stop Windows recording your screen constantly.",
        "apply": lambda: _apply_game_dvr(False),
        "revert": lambda: _apply_game_dvr(True),
    },
}


def _set_reg(hive, path, name, value, reg_type):
    key = winreg.CreateKeyEx(hive, path, 0, winreg.KEY_SET_VALUE)
    winreg.SetValueEx(key, name, 0, reg_type, value)
    winreg.CloseKey(key)


def _svc_set(service_name, start_type):
    # Stop service first if enabling disabled → running
    if start_type == "disabled":
        subprocess.run(
            ["sc", "stop", service_name],
            capture_output=True,
            creationflags=0x08000000,
        )
    subprocess.run(
        ["sc", "config", service_name, f"start={start_type}"],
        check=True,
        capture_output=True,
        creationflags=0x08000000,
    )
    if start_type == "auto":
        subprocess.run(
            ["sc", "start", service_name],
            capture_output=True,
            creationflags=0x08000000,
        )


def _apply_game_dvr(enabled: bool):
    val = 1 if enabled else 0
    entries = [
        (
            winreg.HKEY_CURRENT_USER,
            r"SOFTWARE\Microsoft\Windows\CurrentVersion\GameDVR",
            "AppCaptureEnabled",
        ),
        (
            winreg.HKEY_CURRENT_USER,
            r"System\GameConfigStore",
            "GameDVR_Enabled",
        ),
    ]
    for hive, path, name in entries:
        _set_reg(hive, path, name, val, winreg.REG_DWORD)
