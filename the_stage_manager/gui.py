import sys

from PySide6.QtCore import QThread, QTimer, Signal
from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QLabel,
    QProgressBar,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
)

from .status import system_status


class MonitorWorker(QThread):
    result = Signal(dict)
    error = Signal(str)

    def run(self):
        try:
            self.result.emit(system_status())
        except Exception as error:
            self.error.emit(str(error))


class StageManagerWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("The Stage Manager")
        self.resize(850, 650)

        self.worker = None
        self.closing = False

        layout = QVBoxLayout(self)

        title = QLabel("The Stage Manager")
        title.setStyleSheet(
            "font: bold 30px Georgia; color: #ffabd6;"
        )
        layout.addWidget(title)

        self.bars = {}

        for name, label in [
            ("cpu_percent", "CPU"),
            ("ram_percent", "RAM"),
            ("utilization", "GPU"),
            ("vram_percent", "VRAM"),
        ]:
            layout.addWidget(QLabel(label))

            bar = QProgressBar()
            bar.setRange(0, 100)
            self.bars[name] = bar

            layout.addWidget(bar)

        self.details = QLabel("Collecting hardware statistics...")
        layout.addWidget(self.details)

        layout.addWidget(QLabel("Largest memory consumers"))

        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(
            ["Process", "PID", "RAM (MB)"]
        )

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        layout.addWidget(self.table)

        self.status_label = QLabel("Starting...")
        layout.addWidget(self.status_label)

        self.setStyleSheet("""
            QWidget {
                background: #170b21;
                color: #fff0fa;
                font-size: 14px;
            }

            QProgressBar {
                background: #352040;
                border: 1px solid #85466b;
                border-radius: 7px;
                text-align: center;
                min-height: 24px;
            }

            QProgressBar::chunk {
                background: #ec4899;
                border-radius: 6px;
            }

            QTableWidget {
                background: #24132f;
                alternate-background-color: #301a3d;
                gridline-color: #54365f;
                selection-background-color: #c21870;
            }

            QHeaderView::section {
                background: #492548;
                color: #ffabd6;
                padding: 8px;
                border: none;
            }
        """)

        self.table.setAlternatingRowColors(True)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh)
        self.timer.start(3000)

        self.refresh()

    def refresh(self):
        if self.worker is not None:
            return

        self.worker = MonitorWorker()
        self.worker.result.connect(self.update_dashboard)
        self.worker.error.connect(self.status_label.setText)
        self.worker.finished.connect(self.worker_finished)
        self.worker.start()

    def worker_finished(self):
        self.worker.deleteLater()
        self.worker = None

        if self.closing:
            self.close()

    def update_dashboard(self, data):
        resources = data["resources"]
        gpu = data["gpu"]

        combined = {**resources, **gpu}

        for name, bar in self.bars.items():
            value = combined.get(name)

            if value is None:
                bar.setValue(0)
                bar.setFormat("Unavailable")
                continue

            bar.setValue(round(value))
            bar.setFormat(f"{value:.1f}%")

            color = "#ec4899"

            if value >= 90:
                color = "#dc1748"
            elif value >= 75:
                color = "#d99b32"

            bar.setStyleSheet(
                f"QProgressBar::chunk {{background: {color};}}"
            )

        self.details.setText(
            f"RAM: {resources['ram_used_gb']} / "
            f"{resources['ram_total_gb']} GB"
            f"   |   GPU: {gpu.get('temperature', 'N/A')} °C"
            f"   |   Power: {gpu.get('power_watts', 'N/A')} W"
        )

        processes = data["processes"]
        self.table.setRowCount(len(processes))

        for row, process in enumerate(processes):
            values = [
                process["name"],
                process["pid"],
                process["ram_mb"],
            ]

            for column, value in enumerate(values):
                self.table.setItem(
                    row, column, QTableWidgetItem(str(value))
                )

        self.status_label.setText("Live monitoring active")

    def closeEvent(self, event):
        self.timer.stop()

        if self.worker is not None:
            self.closing = True
            event.ignore()
        else:
            event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = StageManagerWindow()
    window.show()
    sys.exit(app.exec())