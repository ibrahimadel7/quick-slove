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
from analyzer import Analyzer, SemanticError
from codegen import CodeGenerator
from ir_gen import IRGenerator
from optimizer import IROptimizer
from vm import QuickSloveVM, VMError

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
        self.setWindowTitle("Quick Slove Compiler Studio")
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
        toolbar.addSeparator()
        
        # 2. Main Windows
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Splitter for Top (Editor + Diags) and Bottom (Terminal)
        self.main_v_splitter = QSplitter(Qt.Vertical)
        main_layout.addWidget(self.main_v_splitter)

        # Splitter for Editor and Diagnostics
        self.top_h_splitter = QSplitter(Qt.Horizontal)
        self.main_v_splitter.addWidget(self.top_h_splitter)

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
        self.top_h_splitter.addWidget(left_widget)

        # 4. Right panel (Diagnostics)
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)

        self.diag_tabs = QTabWidget()
        right_layout.addWidget(self.diag_tabs)
        self.top_h_splitter.addWidget(right_widget)

        # 5. Bottom panel (Terminal & Metrics)
        bottom_widget = QWidget()
        bottom_layout = QVBoxLayout(bottom_widget)
        bottom_layout.setContentsMargins(0, 0, 0, 0)
        
        self.bottom_tabs = QTabWidget()
        bottom_layout.addWidget(self.bottom_tabs)
        self.main_v_splitter.addWidget(bottom_widget)

        # Build tabs
        self.clean_tab = self.create_output_editor(font)
        self.tokens_tab = self.create_output_editor(font)
        self.ast_tab = self.create_output_editor(font)
        self.semantic_tab = self.create_output_editor(font)
        self.ir_tab = self.create_output_editor(font)
        self.opt_ir_tab = self.create_output_editor(font)
        self.asm_tab = self.create_output_editor(font)
        self.symbol_tab = self.create_output_editor(font)
        self.output_tab = self.create_output_editor(font)
        self.metrics_tab = self.create_output_editor(font)

        # Diagnostic Tabs (Top-Right)
        self.diag_tabs.addTab(self.tokens_tab, "Scanner (Tokens)")
        self.diag_tabs.addTab(self.ast_tab, "Parser (AST)")
        self.diag_tabs.addTab(self.semantic_tab, "Semantic Routines")
        self.diag_tabs.addTab(self.ir_tab, "Intermediate Rep (3AC)")
        self.diag_tabs.addTab(self.opt_ir_tab, "Optimizers (IR)")
        self.diag_tabs.addTab(self.asm_tab, "Code Generator (Assembly)")
        self.diag_tabs.addTab(self.symbol_tab, "Symbol Table")

        # Terminal Tabs (Bottom)
        self.bottom_tabs.addTab(self.output_tab, "TERMINAL RUN")
        self.bottom_tabs.addTab(self.metrics_tab, "Execution Metrics")

        # Proportions
        self.top_h_splitter.setSizes([700, 700])
        self.main_v_splitter.setSizes([600, 300])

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
        self.semantic_tab.clear()
        self.ir_tab.clear()
        self.opt_ir_tab.clear()
        self.asm_tab.clear()
        self.symbol_tab.clear()
        self.output_tab.clear()
        self.metrics_tab.clear()
        self.status_label.setText("Ready")

    def compile_and_run(self):
        source_code = self.editor.toPlainText().strip()
        
        self.clear_outputs()
        self.status_label.setText("Status: Running Pipeline...")
        QApplication.processEvents() # Flush UI Queue

        start_time = time.perf_counter()
        metrics = []
        
        try:
            # Step 1: Pre-processing
            step_start = time.perf_counter()
            cleaned_lines = []
            for line in source_code.split('\n'):
                if '//' in line:
                    line = line[:line.index('//')]
                cleaned_lines.append(line)
            clean_source = '\n'.join(cleaned_lines)
            self.clean_tab.setPlainText(clean_source)
            metrics.append(f"Pre-processing: {(time.perf_counter() - step_start)*1000:.2f}ms")
            
            # Step 2: Lexical Analysis
            step_start = time.perf_counter()
            lexer = Lexer(clean_source)
            tokens = lexer.tokenize()
            self.tokens_tab.setPlainText("\n".join(repr(t) for t in tokens))
            metrics.append(f"Lexical Analysis: {(time.perf_counter() - step_start)*1000:.2f}ms")
            metrics.append(f"Token Count: {len(tokens)}")
            
            # Step 3: Parser (Abstract Syntax Tree)
            step_start = time.perf_counter()
            parser = Parser(tokens)
            ast = parser.parse()
            self.ast_tab.setPlainText(str(ast))
            metrics.append(f"Syntactic Analysis: {(time.perf_counter() - step_start)*1000:.2f}ms")
            
            # Step 4: Semantic Routines
            step_start = time.perf_counter()
            analyzer = Analyzer()
            analysis_logs = analyzer.analyze(ast)
            self.semantic_tab.setPlainText(analysis_logs)
            metrics.append(f"Semantic Routines: {(time.perf_counter() - step_start)*1000:.2f}ms")
            
            # Step 5: Intermediate Representation (3AC)
            step_start = time.perf_counter()
            ir_gen = IRGenerator()
            ir_instructions = ir_gen.generate(ast)
            self.ir_tab.setPlainText("\n".join(map(str, ir_instructions)))
            metrics.append(f"IR Generation: {(time.perf_counter() - step_start)*1000:.2f}ms")
            
            # Step 6: Optimizers (IR Optimization)
            step_start = time.perf_counter()
            optimizer = IROptimizer()
            optimized_ir = optimizer.optimize(ir_instructions)
            self.opt_ir_tab.setPlainText("\n".join(map(str, optimized_ir)))
            metrics.append(f"Optimization: {(time.perf_counter() - step_start)*1000:.2f}ms")
            
            # Step 7: Code Generator (Assembly)
            step_start = time.perf_counter()
            generator = CodeGenerator()
            asm_code = generator.generate(optimized_ir)
            self.asm_tab.setPlainText(asm_code)
            metrics.append(f"Code Generation: {(time.perf_counter() - step_start)*1000:.2f}ms")
            
            # Step 8: Execution (VM Terminal)
            step_start = time.perf_counter()
            vm = QuickSloveVM(asm_code)
            output = vm.run()
            
            self.symbol_tab.setPlainText(vm.get_symbol_table_str())
            self.output_tab.setPlainText(output)
            metrics.append(f"VM Execution: {(time.perf_counter() - step_start)*1000:.2f}ms")
            
            self.bottom_tabs.setCurrentWidget(self.output_tab)
            status_text = "Success"
            
        except LexerError as e:
            msg = f"[Step 2: Lexer Encountered Error]:\n{e}"
            self.output_tab.setPlainText(msg)
            self.ast_tab.setPlainText("Halted due to Lexer Error.")
            # self.opt_ast_tab.setPlainText("Halted due to Lexer Error.") # Typo in original?
            self.asm_tab.setPlainText("Halted due to Lexer Error.")
            self.bottom_tabs.setCurrentWidget(self.output_tab)
            status_text = "Lexer Error"
        except ParseError as e:
            msg = f"[Step 3: Parser Encountered Error]:\n{e}"
            self.output_tab.setPlainText(msg)
            # self.opt_ast_tab.setPlainText("Halted due to Parser Error.") # Typo in original?
            self.asm_tab.setPlainText("Halted due to Parser Error.")
            self.bottom_tabs.setCurrentWidget(self.output_tab)
            status_text = "Parse Error"
        except SemanticError as e:
            msg = f"[Step 4: Semantic Routines Error]:\n{e}"
            self.output_tab.setPlainText(msg)
            self.ir_tab.setPlainText("Halted due to Semantic Error.")
            self.opt_ir_tab.setPlainText("Halted due to Semantic Error.")
            self.asm_tab.setPlainText("Halted due to Semantic Error.")
            self.bottom_tabs.setCurrentWidget(self.output_tab)
            status_text = "Semantic Error"
        except VMError as e:
            err_msg = f"[Step 8: VM Runtime Error]:\n{e}"
            if 'vm' in locals() and hasattr(vm, 'output') and vm.output:
                err_msg = "\n".join(vm.output) + "\n\n" + err_msg
            self.output_tab.setPlainText(err_msg)
            self.bottom_tabs.setCurrentWidget(self.output_tab)
            status_text = "Runtime Error"
        except Exception as e:
            import traceback
            tb = traceback.format_exc()
            msg = f"[Unexpected System Error]:\n{e}\n\n{tb}"
            self.output_tab.setPlainText(msg)
            self.bottom_tabs.setCurrentWidget(self.output_tab)
            status_text = "System Error"

        end_time = time.perf_counter()
        total_ms = (end_time - start_time) * 1000
        metrics.append(f"Total Time: {total_ms:.2f}ms")
        self.metrics_tab.setPlainText("\n".join(metrics))
        
        self.status_label.setText(f"Status: {status_text} | Processed in: {total_ms:.2f}ms")
