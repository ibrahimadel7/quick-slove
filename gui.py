import time
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QSplitter, QPlainTextEdit, QPushButton, QLabel, QTabWidget,
    QToolBar, QStatusBar, QTextEdit
)
from PyQt5.QtCore import Qt, QRect, QSize
from PyQt5.QtGui import QColor, QPainter, QTextFormat

from syntax import QuickSloveHighlighter
from lexer import Lexer, LexerError
from parser import Parser, ParseError
from interpreter import Interpreter, InterpreterError

DEFAULT_CODE = """// Quick Slove Extended Example
print "Let's test the new builtins!"

string name = input("What's your name?")
print "Hello, " + to_string(name)

print "Calculating GCD of 48 and 18:"
print gcd(48, 18)

print "Testing Conditionals:"
int age = 22
if age < 18 {
    print "You are a minor."
} else if age >= 18 and age < 65 {
    print "You are a working adult."
} else {
    print "You are a senior citizen."
}

print "Is 29 prime?"
print is_prime(29)

array unsorted = [5, 2, 9, 1, 5, 6]
print "Original array:"
print unsorted
print "Sorted array:"
print sort(unsorted)
print "Reversed array:"
print reverse(unsorted)

string csv = "apple,banana,orange"
print "Split CSV string:"
print split(csv, ",")
"""

class LineNumberArea(QWidget):
    def __init__(self, editor):
        super().__init__(editor)
        self.code_editor = editor

    def sizeHint(self):
        return QSize(self.code_editor.line_number_area_width(), 0)

    def paintEvent(self, event):
        self.code_editor.line_number_area_paint_event(event)

class CodeEditor(QPlainTextEdit):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.line_number_area = LineNumberArea(self)
        
        self.blockCountChanged.connect(self.update_line_number_area_width)
        self.updateRequest.connect(self.update_line_number_area)
        self.cursorPositionChanged.connect(self.highlight_current_line)
        
        self.update_line_number_area_width(0)
        self.highlight_current_line()
        
    def line_number_area_width(self):
        digits = 1
        max_num = max(1, self.blockCount())
        while max_num >= 10:
            max_num //= 10
            digits += 1
            
        space = 15 + self.fontMetrics().horizontalAdvance('9') * digits
        return space

    def update_line_number_area_width(self, _):
        self.setViewportMargins(self.line_number_area_width(), 0, 0, 0)

    def update_line_number_area(self, rect, dy):
        if dy:
            self.line_number_area.scroll(0, dy)
        else:
            self.line_number_area.update(0, rect.y(), self.line_number_area.width(), rect.height())
        
        if rect.contains(self.viewport().rect()):
            self.update_line_number_area_width(0)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        cr = self.contentsRect()
        self.line_number_area.setGeometry(QRect(cr.left(), cr.top(), self.line_number_area_width(), cr.height()))

    def highlight_current_line(self):
        extra_selections = []
        if not self.isReadOnly():
            selection = QTextEdit.ExtraSelection()
            line_color = QColor("#282828")
            selection.format.setBackground(line_color)
            selection.format.setProperty(QTextFormat.FullWidthSelection, True)
            selection.cursor = self.textCursor()
            selection.cursor.clearSelection()
            extra_selections.append(selection)
        self.setExtraSelections(extra_selections)

    def line_number_area_paint_event(self, event):
        painter = QPainter(self.line_number_area)
        painter.fillRect(event.rect(), QColor("#1e1e1e"))
        
        block = self.firstVisibleBlock()
        block_number = block.blockNumber()
        top = round(self.blockBoundingGeometry(block).translated(self.contentOffset()).top())
        bottom = top + round(self.blockBoundingRect(block).height())
        
        while block.isValid() and top <= event.rect().bottom():
            if block.isVisible() and bottom >= event.rect().top():
                number = str(block_number + 1)
                painter.setPen(QColor("#858585"))
                # Padding right of 5
                painter.drawText(0, top, self.line_number_area.width() - 8,
                                 self.fontMetrics().height(),
                                 Qt.AlignRight, number)
                                 
            block = block.next()
            top = bottom
            bottom = top + round(self.blockBoundingRect(block).height())
            block_number += 1

class CompilerGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Quick Slove Builder Editor")
        self.resize(1400, 900)
        self.setup_ui()

    def setup_ui(self):
        # 1. Main Toolbar
        toolbar = QToolBar("Main Toolbar")
        toolbar.setMovable(False)
        toolbar.setIconSize(QSize(24, 24))
        self.addToolBar(toolbar)

        compile_btn = QPushButton("▶ Compile & Run")
        compile_btn.setToolTip("Execute the Quick Slove Application")
        compile_btn.clicked.connect(self.compile_and_run)
        
        clear_btn = QPushButton("✕ Reset Output")
        clear_btn.setToolTip("Clear all Execution states")
        clear_btn.clicked.connect(self.clear_outputs)
        clear_btn.setStyleSheet("background-color: #6d333b;")

        toolbar.addWidget(compile_btn)
        toolbar.addWidget(clear_btn)
        
        # 2. Main Windows
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(splitter)

        # 3. Left panel (Editor)
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)
        
        # Editor label pretending to be a file tab
        tab_header = QLabel("  app.qs - Quick Slove Editor")
        tab_header.setStyleSheet("background-color: #1e1e1e; padding: 12px; font-weight: bold; font-size: 16px; color: #569cd6;")
        left_layout.addWidget(tab_header)
        
        self.editor = CodeEditor()
        font = self.editor.font()
        font.setFamily("Consolas")
        font.setPointSize(16)
        self.editor.setFont(font)
        self.editor.setPlainText(DEFAULT_CODE)
        self.editor.setTabStopDistance(self.editor.fontMetrics().horizontalAdvance(' ') * 4)

        # Syntax Highlight
        self.highlighter = QuickSloveHighlighter(self.editor.document())

        left_layout.addWidget(self.editor)
        splitter.addWidget(left_widget)

        # 4. Right panel (Outputs)
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)

        self.tabs = QTabWidget()
        right_layout.addWidget(self.tabs)
        splitter.addWidget(right_widget)

        # Build tabs
        self.tokens_tab = self.create_output_editor(font)
        self.ast_tab = self.create_output_editor(font)
        self.symbol_tab = self.create_output_editor(font)
        self.output_tab = self.create_output_editor(font)

        self.tabs.addTab(self.tokens_tab, "Tokens List")
        self.tabs.addTab(self.ast_tab, "Syntax Tree")
        self.tabs.addTab(self.symbol_tab, "Symbol Scope")
        self.tabs.addTab(self.output_tab, "TERMINAL RUN")

        # Proportions
        splitter.setSizes([600, 500])

        # 5. Status Bar
        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self.status_label = QLabel("Ready")
        self.status.addWidget(self.status_label)

    def create_output_editor(self, font):
        editor = CodeEditor()
        editor.setReadOnly(True)
        editor.setFont(font)
        return editor

    def clear_outputs(self):
        self.tokens_tab.clear()
        self.ast_tab.clear()
        self.symbol_tab.clear()
        self.output_tab.clear()
        self.status_label.setText("Ready")

    def compile_and_run(self):
        source_code = self.editor.toPlainText().strip()
        
        cleaned_lines = []
        for line in source_code.split('\n'):
            if '//' in line:
                line = line[:line.index('//')]
            cleaned_lines.append(line)
        source_code = '\n'.join(cleaned_lines)
        
        self.clear_outputs()
        self.status_label.setText("Status: Building AST & Executing...")
        QApplication.processEvents() # Flush UI Queue

        start_time = time.perf_counter()
        
        try:
            lexer = Lexer(source_code)
            tokens = lexer.tokenize()
            self.tokens_tab.setPlainText("\n".join(repr(t) for t in tokens))
            
            parser = Parser(tokens)
            ast = parser.parse()
            self.ast_tab.setPlainText(str(ast))
            
            interpreter = Interpreter()
            output = interpreter.interpret(ast)
            
            self.symbol_tab.setPlainText(interpreter.get_symbol_table_str())
            self.output_tab.setPlainText(output)
            
            self.tabs.setCurrentWidget(self.output_tab)
            status_text = "Success"
            
        except LexerError as e:
            self.output_tab.setPlainText(f"[Lexer Encountered Syntax Error]:\n{e}")
            self.tabs.setCurrentWidget(self.output_tab)
            status_text = "Lexer Error"
        except ParseError as e:
            self.output_tab.setPlainText(f"[Parser Encountered Syntax Error]:\n{e}")
            self.tabs.setCurrentWidget(self.output_tab)
            status_text = "Parse Error"
        except InterpreterError as e:
            err_msg = f"[Runtime Execution Error]:\n{e}"
            if 'interpreter' in locals() and hasattr(interpreter, 'output') and interpreter.output:
                err_msg = "\n".join(interpreter.output) + "\n\n" + err_msg
            self.output_tab.setPlainText(err_msg)
            self.tabs.setCurrentWidget(self.output_tab)
            status_text = "Runtime Error"
        except Exception as e:
            import traceback
            tb = traceback.format_exc()
            self.output_tab.setPlainText(f"[Unexpected System Error]:\n{e}\n\n{tb}")
            self.tabs.setCurrentWidget(self.output_tab)
            status_text = "System Error"

        end_time = time.perf_counter()
        execution_ms = (end_time - start_time) * 1000
        
        self.status_label.setText(f"Status: {status_text} | Processed in: {execution_ms:.2f}ms")
