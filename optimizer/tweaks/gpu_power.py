"""GPU & power configuration tweaks."""
import subprocess
import winreg

HIGH_PERF_GUID = "8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c"
BALANCED_GUID  = "381b4222-f694-41f0-9685-ff5bb260df2e"
PROC_SUBGROUP  = "54533251-82be-4824-96c1-47b60b740d00"
CORE_PARK_GUID = "0cc5b647-c1df-4637-891a-dec35c318583"


def _set_reg(hive, path, name, value, reg_type):
    key = winreg.CreateKeyEx(hive, path, 0, winreg.KEY_SET_VALUE)
    winreg.SetValueEx(key, name, 0, reg_type, value)
    winreg.CloseKey(key)


def _run(args):
    subprocess.run(args, check=True, capture_output=True, creationflags=0x08000000)


def _apply_power():
    _run(["powercfg", "/setactive", HIGH_PERF_GUID])
    for valtype in ("/setacvalueindex", "/setdcvalueindex"):
        _run(["powercfg", valtype, HIGH_PERF_GUID, PROC_SUBGROUP, CORE_PARK_GUID, "100"])
    _run(["powercfg", "/setactive", HIGH_PERF_GUID])


def _revert_power():
    _run(["powercfg", "/setactive", BALANCED_GUID])


def _set_fse(value: int):
    _set_reg(
        winreg.HKEY_CURRENT_USER,
        r"System\GameConfigStore",
        "GameDVR_FSEBehavior",
        value,
        winreg.REG_DWORD,
    )


TWEAKS = {
    "high_perf_power": {
        "label": "High Performance Power Plan + Disable Core Parking",
        "description": "Activates High Performance plan and disables CPU Core Parking so all cores stay at max frequency.",
        "apply": _apply_power,
        "revert": _revert_power,
    },
    "fse_mode": {
        "label": "Force Fullscreen Exclusive Mode",
        "description": "Sets GameDVR_FSEBehavior to 2, bypassing DWM composition to pass frames straight to monitor.",
        "apply": lambda: _set_fse(2),
        "revert": lambda: _set_fse(0),
    },
}
