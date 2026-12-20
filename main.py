import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon

from ui.window import MainWindow
from components.app_control import AppController


def main():
    app = QApplication(sys.argv)

    logo_path = Path(__file__).resolve().parent / "assets" / "logo.png"
    app.setWindowIcon(QIcon(str(logo_path)))

    window = MainWindow()
    controller = AppController(window)

    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
