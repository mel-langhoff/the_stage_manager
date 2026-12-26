from .monitor import get_resources
from .gpu import get_gpu
from .processes import get_processes
from .thresholds import assess_system


def system_status():
    resources = get_resources()
    gpu = get_gpu()

    return {
        "resources": resources,
        "gpu": gpu,
        "warnings": assess_system({**resources, **gpu}),
        "processes": get_processes(limit=10),
    }