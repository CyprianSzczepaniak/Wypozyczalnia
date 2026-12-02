"""Wspólny arkusz stylów (QSS) dla całej aplikacji."""

from pathlib import Path

CHEVRON = (Path(__file__).parent / "assets" / "chevron-down.svg").as_posix()

ACCENT = "#2563eb"
ACCENT_HOVER = "#1d4ed8"
DANGER = "#dc2626"

APP_STYLE = f"""
QWidget {{
    font-family: "Segoe UI", sans-serif;
    font-size: 10pt;
    color: #1f2937;
}}
QMainWindow, QDialog {{
    background: #f3f4f6;
}}
QFrame#card {{
    background: #ffffff;
    border: 1px solid #e5e7eb;
    border-radius: 12px;
}}
QLabel#title {{
    font-size: 18pt;
    font-weight: 600;
}}
QLabel#subtitle {{
    color: #6b7280;
}}
QLabel#error {{
    color: {DANGER};
    background: #fef2f2;
    border: 1px solid #fecaca;
    border-radius: 6px;
    padding: 6px 8px;
}}
QLineEdit {{
    background: #ffffff;
    border: 1px solid #d1d5db;
    border-radius: 6px;
    padding: 7px 9px;
}}
QLineEdit:focus {{
    border: 1px solid {ACCENT};
}}
QPushButton {{
    background: #ffffff;
    border: 1px solid #d1d5db;
    border-radius: 6px;
    padding: 7px 14px;
}}
QPushButton:hover {{
    background: #f9fafb;
}}
QPushButton#primary {{
    background: {ACCENT};
    border: 1px solid {ACCENT};
    color: #ffffff;
    font-weight: 600;
}}
QPushButton#primary:hover {{
    background: {ACCENT_HOVER};
}}
QPushButton#primary:disabled {{
    background: #93c5fd;
    border-color: #93c5fd;
}}
QLabel#fieldLabel {{
    color: #6b7280;
    font-size: 9pt;
}}
QComboBox, QDateEdit {{
    background: #ffffff;
    border: 1px solid #d1d5db;
    border-radius: 6px;
    padding: 6px 8px;
    min-width: 110px;
}}
QComboBox::drop-down, QDateEdit::drop-down {{
    border: none;
    width: 22px;
}}
QComboBox::down-arrow, QDateEdit::down-arrow {{
    image: url("{CHEVRON}");
    width: 12px;
    height: 12px;
}}
QComboBox:focus, QDateEdit:focus {{
    border: 1px solid {ACCENT};
}}
QTabWidget::pane {{
    border: none;
}}
QTabBar::tab {{
    background: transparent;
    padding: 8px 16px;
    border-bottom: 2px solid transparent;
    color: #6b7280;
}}
QTabBar::tab:selected {{
    color: #111827;
    border-bottom: 2px solid {ACCENT};
    font-weight: 600;
}}
QTableWidget {{
    background: #ffffff;
    alternate-background-color: #f9fafb;
    border: 1px solid #e5e7eb;
    border-radius: 8px;
    selection-background-color: #dbeafe;
    selection-color: #1f2937;
}}
QTableWidget::item {{
    padding: 6px 10px;
}}
QHeaderView::section {{
    background: #f3f4f6;
    color: #374151;
    font-weight: 600;
    border: none;
    border-bottom: 1px solid #e5e7eb;
    padding: 8px 10px;
}}
"""
