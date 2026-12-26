import psutil


def get_resources():
    memory = psutil.virtual_memory()

    return {
        "cpu_percent": psutil.cpu_percent(interval=1),
        "ram_percent": memory.percent,
        "ram_used_gb": round(memory.used / 1024**3, 2),
        "ram_total_gb": round(memory.total / 1024**3, 2),
    }


if __name__ == "__main__":
    for name, value in get_resources().items():
        print(f"{name}: {value}")