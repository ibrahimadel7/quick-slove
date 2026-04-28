from PyQt5.QtCore import QRegExp, Qt
from PyQt5.QtGui import QSyntaxHighlighter, QTextCharFormat, QColor, QFont

class QuickSloveHighlighter(QSyntaxHighlighter):
    def __init__(self, document):
        super().__init__(document)
        self.highlighting_rules = []

        # Keywords (Blue)
        keyword_format = QTextCharFormat()
        keyword_format.setForeground(QColor("#569cd6"))
        keyword_format.setFontWeight(QFont.Bold)
        keywords = ["\\bint\\b", "\\bfloat\\b", "\\bstring\\b", "\\bbool\\b", "\\barray\\b", "\\bprint\\b", "\\bif\\b", "\\belse\\b", "\\band\\b", "\\bor\\b", "\\btrue\\b", "\\bfalse\\b"]
        for pattern in keywords:
            self.highlighting_rules.append((QRegExp(pattern), keyword_format))

        # Builtins (Yellow/Gold)
        builtin_format = QTextCharFormat()
        builtin_format.setForeground(QColor("#dcdcaa"))
        builtins = ["\\bfib\\b", "\\bis_even\\b", "\\bis_odd\\b", "\\bsum\\b", "\\blen\\b", "\\bmax_window_sum\\b", "\\bbinary_search\\b",
                    "\\binput\\b", "\\bto_int\\b", "\\bto_float\\b", "\\bto_string\\b", "\\btype_of\\b",
                    "\\bsort\\b", "\\breverse\\b", "\\bgcd\\b", "\\bfactorial\\b", "\\bis_prime\\b", "\\bsubstring\\b", "\\bsplit\\b", "\\bjoin\\b", "\\bcontains\\b"]
        for pattern in builtins:
            self.highlighting_rules.append((QRegExp(pattern), builtin_format))

        # Strings (Orange)
        string_format = QTextCharFormat()
        string_format.setForeground(QColor("#ce9178"))
        self.highlighting_rules.append((QRegExp("\".*\""), string_format))
        self.highlighting_rules.append((QRegExp("'.*'"), string_format))

        # Numbers (Light Green)
        number_format = QTextCharFormat()
        number_format.setForeground(QColor("#b5cea8"))
        self.highlighting_rules.append((QRegExp("\\b\\d+\\.?\\d*\\b"), number_format))

        # Comments (Dark Green)
        comment_format = QTextCharFormat()
        comment_format.setForeground(QColor("#6A9955"))
        self.highlighting_rules.append((QRegExp("//[^\n]*"), comment_format))

    def highlightBlock(self, text):
        for pattern, format in self.highlighting_rules:
            expression = QRegExp(pattern)
            index = expression.indexIn(text)
            while index >= 0:
                length = expression.matchedLength()
                self.setFormat(index, length, format)
                index = expression.indexIn(text, index + length)
