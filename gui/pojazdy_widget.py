"""Widok dostępnych pojazdów z filtrami (termin, oddział, kategoria, paliwo, skrzynia)."""

from decimal import Decimal

from PySide6.QtCore import QDate, Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QDateEdit,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app import pojazdy
from app.db import DatabaseError


class _SortItem(QTableWidgetItem):
    """Komórka sortowana po wartości (liczby), a nie po tekście."""

    def __init__(self, text: str, key):
        super().__init__(text)
        self._key = key

    def __lt__(self, other):
        if isinstance(other, _SortItem):
            a, b = self._key, other._key
            if a is None:
                return False
            if b is None:
                return True
            return a < b
        return super().__lt__(other)


def _zl(value: Decimal | None) -> str:
    if value is None:
        return "—"
    return f"{value:,.2f} zł".replace(",", " ").replace(".", ",")


# (nagłówek, funkcja tekstu, klucz sortowania, wyrównanie do prawej)
KOLUMNY = [
    ("Samochód", lambda r: f"{r['marka']} {r['model']}", None, False),
    ("Kategoria", lambda r: r["kategoria"], None, False),
    ("Rok", lambda r: str(r["rok_produkcji"] or "—"), "rok_produkcji", True),
    ("Paliwo", lambda r: r["rodzaj_paliwa"] or "—", None, False),
    ("Skrzynia", lambda r: r["skrzynia"] or "—", None, False),
    ("Miejsca", lambda r: str(r["liczba_miejsc"] or "—"), "liczba_miejsc", True),
    ("Kolor", lambda r: r["kolor"] or "—", None, False),
    ("Oddział", lambda r: r["oddzial"], None, False),
    ("Cena / doba", lambda r: _zl(r["cena_za_dobe"]), "cena_za_dobe", True),
    ("Razem", lambda r: _zl(r["cena_calkowita"]), "cena_calkowita", True),
    ("Kaucja", lambda r: _zl(r["kaucja"]), "kaucja", True),
]


class DostepnePojazdyWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._loading = False
        self._build_ui()
        self._load_filters()
        self.refresh()

    # ---------- UI ----------

    def _build_ui(self):
        filters = QFrame(objectName="card")
        grid = QGridLayout(filters)
        grid.setContentsMargins(16, 14, 16, 14)
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(4)

        today = QDate.currentDate()
        self.od_edit = QDateEdit(today, calendarPopup=True, displayFormat="dd.MM.yyyy")
        self.od_edit.setMinimumDate(today)
        self.do_edit = QDateEdit(today.addDays(3), calendarPopup=True, displayFormat="dd.MM.yyyy")
        self.do_edit.setMinimumDate(today.addDays(1))

        self.oddzial_combo = QComboBox()
        self.kategoria_combo = QComboBox()
        self.paliwo_combo = QComboBox()
        self.skrzynia_combo = QComboBox()

        fields = [
            ("Odbiór", self.od_edit),
            ("Zwrot", self.do_edit),
            ("Oddział", self.oddzial_combo),
            ("Kategoria", self.kategoria_combo),
            ("Paliwo", self.paliwo_combo),
            ("Skrzynia", self.skrzynia_combo),
        ]
        for col, (label, widget) in enumerate(fields):
            grid.addWidget(QLabel(label, objectName="fieldLabel"), 0, col)
            grid.addWidget(widget, 1, col)
            grid.setColumnStretch(col, 1)

        self.reset_button = QPushButton("Wyczyść filtry")
        self.reset_button.setCursor(Qt.PointingHandCursor)
        self.reset_button.clicked.connect(self._reset_filters)
        grid.addWidget(self.reset_button, 1, len(fields))

        self.summary_label = QLabel(objectName="subtitle")
        self.error_label = QLabel(objectName="error", wordWrap=True)
        self.error_label.hide()

        self.table = QTableWidget(0, len(KOLUMNY))
        self.table.setHorizontalHeaderLabels([k[0] for k in KOLUMNY])
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setAlternatingRowColors(True)
        self.table.setShowGrid(False)
        self.table.verticalHeader().hide()
        # domyślnie od najtańszego
        cena_col = next(i for i, k in enumerate(KOLUMNY) if k[2] == "cena_za_dobe")
        self.table.horizontalHeader().setSortIndicator(cena_col, Qt.AscendingOrder)
        self.table.setSortingEnabled(True)
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeToContents)
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        header.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        self.empty_label = QLabel(
            "Brak dostępnych aut dla wybranych kryteriów.\nZmień termin lub filtry.",
            alignment=Qt.AlignCenter,
            objectName="subtitle",
        )
        self.empty_label.hide()

        summary_row = QHBoxLayout()
        summary_row.addWidget(self.summary_label)
        summary_row.addStretch()

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(10)
        root.addWidget(filters)
        root.addLayout(summary_row)
        root.addWidget(self.error_label)
        root.addWidget(self.table, 1)
        root.addWidget(self.empty_label, 1)

        self.od_edit.dateChanged.connect(self._on_od_changed)
        self.do_edit.dateChanged.connect(self.refresh)
        for combo in (self.oddzial_combo, self.kategoria_combo, self.paliwo_combo, self.skrzynia_combo):
            combo.currentIndexChanged.connect(self.refresh)

    def _load_filters(self):
        self._loading = True
        try:
            for combo, label in (
                (self.oddzial_combo, "Wszystkie oddziały"),
                (self.kategoria_combo, "Wszystkie kategorie"),
                (self.paliwo_combo, "Dowolne"),
                (self.skrzynia_combo, "Dowolna"),
            ):
                combo.clear()
                combo.addItem(label, None)
            for o in pojazdy.lista_oddzialow():
                self.oddzial_combo.addItem(o["nazwa"], o["id"])
            for k in pojazdy.lista_kategorii():
                self.kategoria_combo.addItem(k["nazwa"], k["id"])
            for p in pojazdy.lista_paliw():
                self.paliwo_combo.addItem(p.capitalize(), p)
            for s in pojazdy.lista_skrzyn():
                self.skrzynia_combo.addItem(s.capitalize(), s)
        except DatabaseError as e:
            self._show_error(str(e))
        finally:
            self._loading = False

    # ---------- logika ----------

    def _on_od_changed(self, od: QDate):
        # zwrot zawsze co najmniej dzień po odbiorze
        self.do_edit.setMinimumDate(od.addDays(1))
        self.refresh()

    def _reset_filters(self):
        self._loading = True
        today = QDate.currentDate()
        self.od_edit.setDate(today)
        self.do_edit.setDate(today.addDays(3))
        for combo in (self.oddzial_combo, self.kategoria_combo, self.paliwo_combo, self.skrzynia_combo):
            combo.setCurrentIndex(0)
        self._loading = False
        self.refresh()

    def _show_error(self, message: str):
        self.error_label.setText(message)
        self.error_label.show()

    def refresh(self):
        if self._loading:
            return
        self.error_label.hide()
        od = self.od_edit.date().toPython()
        do = self.do_edit.date().toPython()
        dni = (do - od).days
        try:
            rows = pojazdy.dostepne_pojazdy(
                od,
                do,
                oddzial_id=self.oddzial_combo.currentData(),
                kategoria_id=self.kategoria_combo.currentData(),
                paliwo=self.paliwo_combo.currentData(),
                skrzynia=self.skrzynia_combo.currentData(),
            )
        except DatabaseError as e:
            self._show_error(str(e))
            rows = []

        self._fill_table(rows)
        doby = "doba" if dni == 1 else ("doby" if 2 <= dni % 10 <= 4 and not 12 <= dni % 100 <= 14 else "dób")
        self.summary_label.setText(
            f"Dostępne auta: {len(rows)}  ·  termin {od:%d.%m.%Y} – {do:%d.%m.%Y} ({dni} {doby})"
        )

    def _fill_table(self, rows: list[dict]):
        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            for c, (_, text_fn, key, right) in enumerate(KOLUMNY):
                item = _SortItem(text_fn(row), row[key]) if key else QTableWidgetItem(text_fn(row))
                if right:
                    item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                item.setData(Qt.UserRole, row["id"])
                self.table.setItem(r, c, item)
        self.table.setSortingEnabled(True)
        self.table.setVisible(bool(rows))
        self.empty_label.setVisible(not rows)
