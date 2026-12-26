THRESHOLDS = {
    "cpu_percent": {"warning": 80, "critical": 95},
    "ram_percent": {"warning": 75, "critical": 90},
    "vram_percent": {"warning": 80, "critical": 95},
    "temperature": {"warning": 80, "critical": 87},
}


def assess_resource(resource, value):
    limits = THRESHOLDS[resource]

    if value >= limits["critical"]:
        return "critical"

    if value >= limits["warning"]:
        return "warning"

    return "normal"


def assess_system(resources):
    return {
        name: assess_resource(name, value)
        for name, value in resources.items()
        if name in THRESHOLDS
    }