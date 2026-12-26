from the_stage_manager.thresholds import (
    assess_resource,
    assess_system,
)


def test_normal_ram():
    assert assess_resource("ram_percent", 50) == "normal"


def test_warning_ram():
    assert assess_resource("ram_percent", 80) == "warning"


def test_critical_ram():
    assert assess_resource("ram_percent", 95) == "critical"


def test_vram_warning():
    assert assess_resource("vram_percent", 85) == "warning"


def test_cpu_critical():
    assert assess_resource("cpu_percent", 99) == "critical"


def test_system_assessment():
    resources = {
        "cpu_percent": 40,
        "ram_percent": 85,
        "vram_percent": 98,
    }

    assert assess_system(resources) == {
        "cpu_percent": "normal",
        "ram_percent": "warning",
        "vram_percent": "critical",
    }