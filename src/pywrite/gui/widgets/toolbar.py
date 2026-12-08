"""Define and configure the application's toolbar."""

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import (
    QAction,
    QColor,
    QDesktopServices,
    QFont,
    QIcon,
    QTextCharFormat,
)
from PySide6.QtWidgets import QApplication, QInputDialog, QMenu, QToolBar

from pywrite.gui.widgets.editor import CursorFormatter


class MainToolBar(QToolBar):
    """Create main toolbar."""

    def __init__(self, text_edit):
        super().__init__()

        self.bold_action = BoldAction(text_edit, self)
        self.italic_action = ItalicAction(text_edit, self)
        self.underline_action = UnderlineAction(text_edit, self)
        self.strikethrough = Strikethrough(text_edit, self)
        self.code = Code(text_edit, self)
        self.link = Link(text_edit, self)

        self.addActions([
            self.bold_action,
            self.italic_action,
            self.underline_action,
            self.strikethrough,
            self.code,
            self.link,
        ])


class ToolbarAction(QAction):
    """Base class for toolbar actions."""

    def __init__(self, text_edit, icon, parent=None):
        super().__init__(parent)

        self._text_edit = text_edit
        self.setIcon(QIcon(icon))


# ----- Toolbar action definitions -----
class BoldAction(ToolbarAction):
    """Action for applying bold formatting."""
    
    def __init__(self, text_edit, parent=None):
        super().__init__(text_edit, ":/icons/bold.svg", parent)

        self._formatter = CursorFormatter(
            text_edit,
            format_method=QTextCharFormat.fontWeight,
            format_setter=QTextCharFormat.setFontWeight,
            target_format=QFont.Bold,
            default_format=QFont.Normal,
        )

        self.triggered.connect(self._formatter.toggle)


class ItalicAction(ToolbarAction):
    """Action for applying italic formatting."""

    def __init__(self, text_edit, parent=None):
        super().__init__(text_edit, ":/icons/italic.svg", parent)

        self._formatter = CursorFormatter(
            text_edit,
            format_method=QTextCharFormat.fontItalic,
            format_setter=QTextCharFormat.setFontItalic,
            target_format=True,
            default_format=False,
        )

        self.triggered.connect(self._formatter.toggle)


class UnderlineAction(ToolbarAction):
    """Action for applying underline formatting."""

    def __init__(self, text_edit, parent=None):
        super().__init__(text_edit, ":/icons/underline.svg", parent)

        self._formatter = CursorFormatter(
            text_edit,
            format_method=QTextCharFormat.fontUnderline,
            format_setter=QTextCharFormat.setFontUnderline,
            target_format=True,
            default_format=False,
        )

        self.triggered.connect(self._formatter.toggle)


class Strikethrough(ToolbarAction):
    """Action for applying strikethrough formatting."""

    def __init__(self, text_edit, parent=None):
        super().__init__(text_edit, ":/icons/strikethrough.svg", parent)

        self._formatter = CursorFormatter(
            text_edit,
            format_method=QTextCharFormat.fontStrikeOut,
            format_setter=QTextCharFormat.setFontStrikeOut,
            target_format=True,
            default_format=False,
        )

        self.triggered.connect(self._formatter.toggle)


class Code(ToolbarAction):
    """Action for applying code formatting."""

    def __init__(self, text_edit, parent=None):
        super().__init__(text_edit, ":/icons/code.svg", parent)

        self._formatter = CursorFormatter(
            text_edit,
            format_method=QTextCharFormat.fontFamilies,
            format_setter=QTextCharFormat.setFontFamilies,
            target_format=["monospace"],
            default_format=[],
        )

        self.triggered.connect(self._formatter.toggle)


class Link(ToolbarAction):
    """Action for inserting hyperlinks."""

    def __init__(self, text_edit, parent=None):
        super().__init__(text_edit, ":/icons/link.svg", parent)

        self._text_edit = text_edit

        self.triggered.connect(self._open_dialog)

        self._text_edit.setContextMenuPolicy(Qt.CustomContextMenu)

        self._text_edit.customContextMenuRequested.connect(
            self._show_link_menu
        )

    def _open_dialog(self):
        url, accepted = QInputDialog.getText(
            self._text_edit,
            "Insert Link",
            "URL:",
        )

        url = url.strip()

        if not accepted or not url:
            return

        fmt = QTextCharFormat()
        fmt.setAnchor(True)
        fmt.setAnchorHref(url)
        fmt.setForeground(QColor("#268BD2"))
        fmt.setFontUnderline(True)

        cursor = self._text_edit.textCursor()

        if cursor.hasSelection():
            cursor.mergeCharFormat(fmt)
        else:
            cursor.insertText(url, fmt)

        self._text_edit.setTextCursor(cursor)  

    def _show_link_menu(self, pos):
        cursor = self._text_edit.cursorForPosition(pos)
        fmt = cursor.charFormat()

        if not fmt.isAnchor():
            return

        url = fmt.anchorHref()
        text = cursor.selectedText()

        menu = QMenu(self._text_edit)

        menu.addAction("Copy Link", lambda: QApplication.clipboard().setText(url))
        menu.addAction("Copy Text", lambda: QApplication.clipboard().setText(text))
        menu.addAction("Open Link", lambda: QDesktopServices.openUrl(QUrl(url)))

        menu.exec(self._text_edit.mapToGlobal(pos))