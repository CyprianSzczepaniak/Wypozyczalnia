"""Główne okno klienta."""

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QLabel, QMainWindow, QTabWidget

from app.auth import Klient
from gui.pojazdy_widget import DostepnePojazdyWidget


class KlientWindow(QMainWindow):
    logout_requested = Signal()

    def __init__(self, klient: Klient):
        super().__init__()
        self.klient = klient

        self.setWindowTitle("Wypożyczalnia samochodów – panel klienta")
        self.resize(1200, 720)

        self.tabs = QTabWidget()
        self.pojazdy = DostepnePojazdyWidget()
        self.tabs.addTab(self.pojazdy, "Dostępne pojazdy")
        self.setCentralWidget(self.tabs)

        self._build_menu()
        self.statusBar().addPermanentWidget(
            QLabel(f"Zalogowano: {klient.pelne_imie} ({klient.email})")
        )

    def _build_menu(self):
        menu = self.menuBar().addMenu("&Konto")
        menu.addAction("Odśwież listę aut", self.pojazdy.refresh)
        menu.addSeparator()
        menu.addAction("Wyloguj", self.logout_requested.emit)
        menu.addAction("Zamknij", self.close)
