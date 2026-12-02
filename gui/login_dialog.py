"""Ekran logowania (pracownik – login, klient – e-mail)."""

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QGuiApplication
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QDialog,
    QFormLayout,
    QFrame,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
)

from app.auth import AuthError, Uzytkownik, authenticate
from app.db import DatabaseError


class LoginDialog(QDialog):
    """Okno logowania. Po zaakceptowaniu zalogowany użytkownik
    (Pracownik albo Klient) jest w self.uzytkownik."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.uzytkownik: Uzytkownik | None = None

        self.setWindowTitle("Wypożyczalnia – logowanie")
        self.setFixedWidth(460)
        self._build_ui()

    # ---------- UI ----------

    def _build_ui(self):
        card = QFrame(objectName="card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(28, 28, 28, 28)
        card_layout.setSpacing(14)

        title = QLabel("Wypożyczalnia samochodów", objectName="title")
        title.setWordWrap(True)
        subtitle = QLabel("Pracownicy logują się loginem, klienci adresem e-mail", objectName="subtitle")
        card_layout.addWidget(title)
        card_layout.addWidget(subtitle)
        card_layout.addSpacing(6)

        self.login_edit = QLineEdit(placeholderText="login lub e-mail")
        self.password_edit = QLineEdit(placeholderText="Hasło")
        self.password_edit.setEchoMode(QLineEdit.Password)

        # przycisk "pokaż hasło" wewnątrz pola
        self._toggle_pw = QAction("👁", self)
        self._toggle_pw.setToolTip("Pokaż / ukryj hasło")
        self._toggle_pw.triggered.connect(self._toggle_password_visible)
        self.password_edit.addAction(self._toggle_pw, QLineEdit.TrailingPosition)

        form = QFormLayout()
        form.setLabelAlignment(Qt.AlignLeft)
        form.setRowWrapPolicy(QFormLayout.WrapAllRows)
        form.setVerticalSpacing(6)
        form.addRow("Login / e-mail", self.login_edit)
        form.addRow("Hasło", self.password_edit)
        card_layout.addLayout(form)

        self.caps_label = QLabel("Caps Lock jest włączony", objectName="subtitle")
        self.caps_label.hide()
        card_layout.addWidget(self.caps_label)

        self.error_label = QLabel(objectName="error")
        self.error_label.setWordWrap(True)
        self.error_label.hide()
        card_layout.addWidget(self.error_label)

        self.login_button = QPushButton("Zaloguj", objectName="primary")
        self.login_button.setDefault(True)
        self.login_button.setCursor(Qt.PointingHandCursor)
        self.login_button.clicked.connect(self._on_login)
        card_layout.addWidget(self.login_button)

        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.addWidget(card)

        self.login_edit.textChanged.connect(self._clear_error)
        self.password_edit.textChanged.connect(self._clear_error)
        self.login_edit.setFocus()

    # ---------- logika ----------

    def _toggle_password_visible(self):
        hidden = self.password_edit.echoMode() == QLineEdit.Password
        self.password_edit.setEchoMode(QLineEdit.Normal if hidden else QLineEdit.Password)

    def _show_error(self, message: str):
        self.error_label.setText(message)
        self.error_label.show()
        self.adjustSize()

    def _clear_error(self):
        if self.error_label.isVisible():
            self.error_label.hide()
            self.adjustSize()

    def _on_login(self):
        self._clear_error()
        self.login_button.setEnabled(False)
        self.login_button.setText("Logowanie…")
        QApplication.setOverrideCursor(Qt.WaitCursor)
        QApplication.processEvents()
        try:
            self.uzytkownik = authenticate(self.login_edit.text(), self.password_edit.text())
        except AuthError as e:
            self._show_error(str(e))
            self.password_edit.clear()
            self.password_edit.setFocus()
        except DatabaseError as e:
            self._show_error(str(e))
        else:
            self.accept()
        finally:
            QApplication.restoreOverrideCursor()
            self.login_button.setEnabled(True)
            self.login_button.setText("Zaloguj")

    def keyPressEvent(self, event):
        super().keyPressEvent(event)
        self._update_caps_lock()

    def keyReleaseEvent(self, event):
        super().keyReleaseEvent(event)
        self._update_caps_lock()

    def _update_caps_lock(self):
        # Qt nie udostępnia stanu Caps Lock wprost – na Windows pytamy WinAPI
        try:
            import ctypes

            caps_on = bool(ctypes.windll.user32.GetKeyState(0x14) & 1)
        except (AttributeError, OSError):
            return
        self.caps_label.setVisible(caps_on and self.password_edit.hasFocus())
