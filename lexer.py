import re

class Token:
    def __init__(self, type_, value, line, column):
        self.type = type_
        self.value = value
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Token({self.type}, {repr(self.value)}, line={self.line}, col={self.column})"
        
    def to_dict(self):
        return {"type": self.type, "value": self.value, "line": self.line, "column": self.column}

class LexerError(Exception):
    pass

class Lexer:
    def __init__(self, source_code):
        self.source_code = source_code
        self.tokens = []
        self.current_pos = 0
        self.line = 1
        self.column = 1
        
        # Token specification
        self.token_specification = [
            ('NUMBER',      r'\d+(\.\d*)?'),  # Integer or decimal number
            ('STRING',      r'".*?"|\'.*?\''),# String literals
            ('TYPE',        r'\b(int|float|string|bool|array)\b'), # Variable types
            ('PRINT',       r'\bprint\b'),    # print keyword
            ('IF',          r'\bif\b'),       # if keyword
            ('ELSE',        r'\belse\b'),     # else keyword
            ('AND',         r'\band\b'),      # logical and
            ('OR',          r'\bor\b'),       # logical or
            ('TRUE',        r'\btrue\b'),     # true boolean
            ('FALSE',       r'\bfalse\b'),    # false boolean
            ('IDENTIFIER',  r'[A-Za-z_]\w*'), # Identifiers
            ('EQ',          r'=='),           # Equal
            ('NEQ',         r'!='),           # Not equal
            ('GTE',         r'>='),           # Greater than or equal
            ('LTE',         r'<='),           # Less than or equal
            ('GT',          r'>'),            # Greater than
            ('LT',          r'<'),            # Less than
            ('ASSIGN',      r'='),            # Assignment
            ('PLUS',        r'\+'),           # Addition
            ('MINUS',       r'-'),            # Subtraction
            ('MUL',         r'\*'),           # Multiplication
            ('DIV',         r'/'),            # Division
            ('LBRACE',      r'\{'),           # Left brace
            ('RBRACE',      r'\}'),           # Right brace
            ('LBRACKET',    r'\['),           # Left bracket
            ('RBRACKET',    r'\]'),           # Right bracket
            ('LPAREN',      r'\('),           # Left paren
            ('RPAREN',      r'\)'),           # Right paren
            ('COMMA',       r','),            # Comma
            ('NEWLINE',     r'\n'),           # Line endings
            ('SKIP',        r'[ \t]+'),       # Skip over spaces and tabs
            ('MISMATCH',    r'.'),            # Any other character
        ]
        tok_regex = '|'.join('(?P<%s>%s)' % pair for pair in self.token_specification)
        self.get_token = re.compile(tok_regex).match

    def tokenize(self):
        pos = 0
        while pos < len(self.source_code):
            match = self.get_token(self.source_code, pos)
            kind = match.lastgroup
            value = match.group()
            
            if kind == 'NEWLINE':
                self.line += 1
                self.column = 1
            elif kind == 'SKIP':
                self.column += len(value)
            elif kind == 'MISMATCH':
                raise LexerError(f"Unexpected character {value!r} at line {self.line}, column {self.column}")
            else:
                original_len = len(value)
                if kind == 'NUMBER':
                    value = float(value) if '.' in value else int(value)
                elif kind == 'STRING':
                    value = value[1:-1] # Remove quotes
                elif kind in ['TRUE', 'FALSE']:
                    kind = 'BOOLEAN'
                    value = True if kind == 'TRUE' else False
                    
                self.tokens.append(Token(kind, value, self.line, self.column))
                self.column += original_len
                
            pos = match.end()
            
        self.tokens.append(Token('EOF', '', self.line, self.column))
        return self.tokens
