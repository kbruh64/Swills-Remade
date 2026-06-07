"""Kernel & latency registry tweaks."""
import winreg

TWEAKS = {
    "disable_dynamic_tick": {
        "label": "Disable Dynamic Ticking",
        "description": "Prevents the kernel from adjusting its clock frequency, reducing micro-stutters.",
        "apply": lambda: _bcdedit_set("disabledynamictick", "yes"),
        "revert": lambda: _bcdedit_set("disabledynamictick", "no"),
    },
    "mouse_queue_size": {
        "label": "Force High-Frequency Mouse Polling",
        "description": "Reduces MouseDataQueueSize buffer from 100 to 16 for faster input processing.",
        "apply": lambda: _set_reg(
            winreg.HKEY_LOCAL_MACHINE,
            r"SYSTEM\CurrentControlSet\Services\mouclass\Parameters",
            "MouseDataQueueSize",
            16,
            winreg.REG_DWORD,
        ),
        "revert": lambda: _set_reg(
            winreg.HKEY_LOCAL_MACHINE,
            r"SYSTEM\CurrentControlSet\Services\mouclass\Parameters",
            "MouseDataQueueSize",
            100,
            winreg.REG_DWORD,
        ),
    },
    "keyboard_queue_size": {
        "label": "Force High-Frequency Keyboard Polling",
        "description": "Reduces KeyboardDataQueueSize buffer from 100 to 16 for faster input processing.",
        "apply": lambda: _set_reg(
            winreg.HKEY_LOCAL_MACHINE,
            r"SYSTEM\CurrentControlSet\Services\kbdclass\Parameters",
            "KeyboardDataQueueSize",
            16,
            winreg.REG_DWORD,
        ),
        "revert": lambda: _set_reg(
            winreg.HKEY_LOCAL_MACHINE,
            r"SYSTEM\CurrentControlSet\Services\kbdclass\Parameters",
            "KeyboardDataQueueSize",
            100,
            winreg.REG_DWORD,
        ),
    },
    "system_responsiveness": {
        "label": "Max CPU for Foreground Tasks",
        "description": "Sets SystemResponsiveness to 0, stopping OS from reserving 20% CPU for background network.",
        "apply": lambda: _set_reg(
            winreg.HKEY_LOCAL_MACHINE,
            r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile",
            "SystemResponsiveness",
            0,
            winreg.REG_DWORD,
        ),
        "revert": lambda: _set_reg(
            winreg.HKEY_LOCAL_MACHINE,
            r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile",
            "SystemResponsiveness",
            20,
            winreg.REG_DWORD,
        ),
    },
}


def _set_reg(hive, path, name, value, reg_type):
    key = winreg.CreateKeyEx(hive, path, 0, winreg.KEY_SET_VALUE)
    winreg.SetValueEx(key, name, 0, reg_type, value)
    winreg.CloseKey(key)


def _bcdedit_set(setting, value):
    import subprocess
    subprocess.run(
        ["bcdedit", "/set", setting, value],
        check=True,
        capture_output=True,
        creationflags=0x08000000,  # CREATE_NO_WINDOW
    )
