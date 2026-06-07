"""RAM & virtual memory tweaks."""
import ctypes
import subprocess
import threading

# Windows memory purge constants
SystemMemoryListInformation = 80
MemoryPurgeStandbyList = 4

_purge_thread: threading.Thread | None = None
_purge_stop = threading.Event()


def _start_standby_purge():
    global _purge_thread
    _purge_stop.clear()
    _purge_thread = threading.Thread(target=_purge_loop, daemon=True)
    _purge_thread.start()


def _stop_standby_purge():
    _purge_stop.set()


def _purge_loop():
    while not _purge_stop.wait(timeout=60):
        _purge_standby_list()


def _purge_standby_list():
    """Flush the Windows standby memory list via NtSetSystemInformation."""
    try:
        ntdll = ctypes.windll.ntdll
        privilege_value = ctypes.c_int(MemoryPurgeStandbyList)
        ntdll.NtSetSystemInformation(
            SystemMemoryListInformation,
            ctypes.byref(privilege_value),
            ctypes.sizeof(privilege_value),
        )
    except Exception:
        pass


def _run_ps(command: str):
    subprocess.run(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", command],
        check=True,
        capture_output=True,
        creationflags=0x08000000,
    )


TWEAKS = {
    "standby_purge": {
        "label": "Purge Standby Memory List",
        "description": "Periodically flushes Windows Standby Cache (like ISLC) every 60s to keep active RAM free for games.",
        "apply": _start_standby_purge,
        "revert": _stop_standby_purge,
    },
    "memory_compression": {
        "label": "Disable Memory Compression",
        "description": "Disables MMAgent MemoryCompression — forces raw assets into physical RAM instead of CPU-compressing them.",
        "apply": lambda: _run_ps("Disable-MMAgent -MemoryCompression"),
        "revert": lambda: _run_ps("Enable-MMAgent -MemoryCompression"),
    },
}
