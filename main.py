"""Punkt startowy aplikacji: python main.py"""

import sys

from PySide6.QtWidgets import QApplication, QDialog

from app.auth import Klient, Pracownik
from gui.klient_window import KlientWindow
from gui.login_dialog import LoginDialog
from gui.pracownik_window import PracownikWindow
from gui.styles import APP_STYLE


class App:
    def __init__(self):
        self.qt = QApplication(sys.argv)
        self.qt.setApplicationName("Wypożyczalnia")
        self.qt.setStyle("Fusion")
        self.qt.setStyleSheet(APP_STYLE)
        self.qt.setQuitOnLastWindowClosed(False)
        self.window: PracownikWindow | KlientWindow | None = None

    def show_login(self):
        dialog = LoginDialog()
        if dialog.exec() != QDialog.Accepted:
            self.qt.quit()
            return
        user = dialog.uzytkownik
        if isinstance(user, Klient):
            self.window = KlientWindow(user)
        elif isinstance(user, Pracownik):
            self.window = PracownikWindow(user)
        else:
            raise TypeError(f"Nieznany typ użytkownika: {type(user).__name__}")
        self.window.logout_requested.connect(self._logout)
        self.window.show()
        self.qt.setQuitOnLastWindowClosed(True)

    def _logout(self):
        self.qt.setQuitOnLastWindowClosed(False)
        self.window.close()
        self.window.deleteLater()
        self.window = None
        self.show_login()

    def run(self) -> int:
        self.show_login()
        if self.window is None:
            return 0
        return self.qt.exec()


if __name__ == "__main__":
    sys.exit(App().run())
