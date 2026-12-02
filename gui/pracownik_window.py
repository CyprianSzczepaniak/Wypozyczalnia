"""Główne okno pracownika (szkielet – kolejne moduły będą dodawane jako zakładki)."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QLabel, QMainWindow, QTabWidget

from app.auth import Pracownik


class PracownikWindow(QMainWindow):
    logout_requested = Signal()

    def __init__(self, pracownik: Pracownik):
        super().__init__()
        self.pracownik = pracownik

        self.setWindowTitle("Wypożyczalnia samochodów – panel pracownika")
        self.resize(1100, 700)

        self.tabs = QTabWidget()
        welcome = QLabel(f"Witaj, {pracownik.pelne_imie}!", alignment=Qt.AlignCenter)
        welcome.setObjectName("title")
        self.tabs.addTab(welcome, "Start")
        self.setCentralWidget(self.tabs)

        self._build_menu()
        self._build_status_bar()

    def _build_menu(self):
        menu = self.menuBar().addMenu("&Konto")
        menu.addAction("Wyloguj", self.logout_requested.emit)
        menu.addSeparator()
        menu.addAction("Zamknij", self.close)

    def _build_status_bar(self):
        p = self.pracownik
        parts = [f"Zalogowano: {p.pelne_imie} ({p.login})"]
        if p.rola:
            parts.append(f"rola: {p.rola}")
        if p.oddzial_nazwa:
            parts.append(f"oddział: {p.oddzial_nazwa}")
        self.statusBar().addPermanentWidget(QLabel("  |  ".join(parts)))
