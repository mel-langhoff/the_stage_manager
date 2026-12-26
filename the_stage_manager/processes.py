import psutil


def get_processes(limit=15):
    processes = []

    for process in psutil.process_iter(
        ["pid", "name", "memory_info", "memory_percent"]
    ):
        try:
            info = process.info

            if info["memory_info"] is None:
                continue

            processes.append({
                "pid": info["pid"],
                "name": info["name"],
                "ram_mb": round(
                    info["memory_info"].rss / 1024**2, 2
                ),
                "ram_percent": round(
                    info["memory_percent"] or 0, 2
                ),
            })

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess,
        ):
            continue

    return sorted(
        processes,
        key=lambda process: process["ram_mb"],
        reverse=True,
    )[:limit]


if __name__ == "__main__":
    print(f"{'PROCESS':<30} {'PID':>8} {'RAM (MB)':>12}")

    for process in get_processes():
        print(
            f"{process['name']:<30} "
            f"{process['pid']:>8} "
            f"{process['ram_mb']:>12.2f}"
        )