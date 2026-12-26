"""Windowed launcher for the user's existing Stage Manager dashboard."""
from pathlib import Path
import sys
import ctypes

def main():
    if sys.platform == 'win32':
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
            'Understudy.StageManager.Desktop'
        )
    from PySide6.QtWidgets import QApplication
    from PySide6.QtGui import QIcon
    from the_stage_manager.gui import StageManagerWindow

    app = QApplication(sys.argv)
    icon = QIcon(str(Path(__file__).resolve().parent / 'assets/stage-manager.ico'))
    app.setWindowIcon(icon)
    window = StageManagerWindow()
    window.setWindowIcon(icon)
    window.show()
    return app.exec()

if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except Exception as exc:
        if sys.platform == 'win32':
            ctypes.windll.user32.MessageBoxW(
                None, str(exc), 'Stage Manager could not launch', 0x10
            )
        else:
            raise
        raise SystemExit(1)
