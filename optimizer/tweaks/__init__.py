from .kernel import TWEAKS as KERNEL_TWEAKS
from .process import TWEAKS as PROCESS_TWEAKS
from .memory import TWEAKS as MEMORY_TWEAKS
from .gpu_power import TWEAKS as GPU_TWEAKS

ALL_TWEAKS = {
    "Kernel & Latency": KERNEL_TWEAKS,
    "Process & Threads": PROCESS_TWEAKS,
    "RAM & Virtual Memory": MEMORY_TWEAKS,
    "GPU & Power": GPU_TWEAKS,
}
