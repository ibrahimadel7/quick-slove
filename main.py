import sys
from PyQt5.QtWidgets import QApplication
from gui import CompilerGUI

VSCODE_THEME = """
QMainWindow {
    background-color: #1e1e1e;
}
QWidget {
    color: #d4d4d4;
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    font-size: 16px;
}
QPlainTextEdit {
    background-color: #1e1e1e;
    color: #d4d4d4;
    border: none;
    selection-background-color: #264f78;
}
/* Ensure tabs have line borders to indicate boundaries cleanly */
QToolBar {
    background-color: #252526;
    border-bottom: 2px solid #333333;
    padding: 8px;
}
QPushButton {
    background-color: #0e639c;
    color: white;
    border: none;
    padding: 10px 20px;
    border-radius: 4px;
    font-weight: bold;
    margin-right: 10px;
}
QPushButton:hover {
    background-color: #1177bb;
}
QPushButton:pressed {
    background-color: #0d5a8c;
}
QTabWidget::pane {
    border: none;
    background: #1e1e1e;
    border-top: 2px solid #333333;
}
QTabBar::tab {
    background: #252526;
    color: #969696;
    padding: 12px 24px;
    border: none;
    border-right: 1px solid #1e1e1e;
}
QTabBar::tab:selected {
    background: #1e1e1e;
    color: #ffffff;
    border-top: 3px solid #007acc;
}
QLabel {
    color: #cccccc;
}
QSplitter::handle {
    background-color: #444444;
    width: 3px;
}
QStatusBar {
    background-color: #007acc;
    color: white;
    padding: 4px;
}
QStatusBar QLabel {
    color: white;
    font-weight: bold;
}
"""

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(VSCODE_THEME)
    window = CompilerGUI()
    window.show()
    sys.exit(app.exec_())
