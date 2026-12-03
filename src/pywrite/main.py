"""Main application entry point."""


import sys

from PySide6.QtWidgets import QApplication

from pywrite.gui.main_window import MainWindow
from pywrite.resources import resources_rc  # noqa: F401


def main():
    """Initialize and run the application."""

    app = QApplication(sys.argv)

    window = MainWindow()

    window.show()
    sys.exit(app.exec())
