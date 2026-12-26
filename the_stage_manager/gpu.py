import subprocess


def get_gpu():
    command = [
        "nvidia-smi",
        "--query-gpu=name,utilization.gpu,memory.used,memory.total,temperature.gpu,power.draw",
        "--format=csv,noheader,nounits",
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=True,
            timeout=5,
        )

        values = result.stdout.strip().splitlines()[0].split(",")
        name, utilization, used, total, temperature, power = [
            value.strip() for value in values
        ]

        return {
            "available": True,
            "name": name,
            "utilization": float(utilization),
            "vram_used_mb": int(used),
            "vram_total_mb": int(total),
            "vram_percent": round(int(used) / int(total) * 100, 2),
            "temperature": float(temperature),
            "power_watts": float(power),
        }

    except (OSError, subprocess.SubprocessError, ValueError, IndexError, ZeroDivisionError) as error:
        return {
            "available": False,
            "error": str(error),
        }


if __name__ == "__main__":
    for name, value in get_gpu().items():
        print(f"{name}: {value}")