from ast_nodes import (
    Program, Number, String, Boolean, Identifier, Array,
    BinaryOp, VarDecl, Assign, Print, If, Block, FuncCall
)

class ParseError(Exception):
    pass

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def current_token(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return self.tokens[-1]  # EOF token

    def consume(self, expected_type=None):
        token = self.current_token()
        if expected_type and token.type != expected_type:
            raise ParseError(f"Expected {expected_type}, got {token.type} ('{token.value}') at line {token.line}, col {token.column}")
        self.pos += 1
        return token

    def peek(self, offset=1):
        if self.pos + offset < len(self.tokens):
            return self.tokens[self.pos + offset]
        return self.tokens[-1]

    def parse(self):
        statements = []
        while self.current_token().type != 'EOF':
            statements.append(self.parse_statement())
        return Program(statements)

    def parse_statement(self):
        token = self.current_token()
        
        if token.type == 'TYPE':
            return self.parse_var_decl()
        elif token.type == 'PRINT':
            return self.parse_print_statement()
        elif token.type == 'IF':
            return self.parse_if_statement()
        elif token.type == 'LBRACE':
            return self.parse_block()
        elif token.type == 'IDENTIFIER':
            next_token = self.peek()
            if next_token.type == 'ASSIGN':
                return self.parse_assignment()
            elif next_token.type == 'LPAREN':
                expr = self.parse_expression()
                return expr
        
        # If none of the above, it might be a standalone expression
        return self.parse_expression()

    def parse_var_decl(self):
        type_token = self.consume('TYPE')
        name_token = self.consume('IDENTIFIER')
        self.consume('ASSIGN')
        value = self.parse_expression()
        return VarDecl(name_token.value, value, type_token.value)

    def parse_assignment(self):
        name_token = self.consume('IDENTIFIER')
        self.consume('ASSIGN')
        value = self.parse_expression()
        return Assign(name_token.value, value)

    def parse_print_statement(self):
        self.consume('PRINT')
        value = self.parse_expression()
        return Print(value)

    def parse_if_statement(self):
        self.consume('IF')
        condition = self.parse_expression()
        true_branch = self.parse_block()
        
        false_branch = None
        if self.current_token().type == 'ELSE':
            self.consume('ELSE')
            if self.current_token().type == 'IF':
                # else if
                false_branch = Block([self.parse_if_statement()])
            else:
                false_branch = self.parse_block()
                
        return If(condition, true_branch, false_branch)

    def parse_block(self):
        self.consume('LBRACE')
        statements = []
        while self.current_token().type != 'RBRACE' and self.current_token().type != 'EOF':
            statements.append(self.parse_statement())
        self.consume('RBRACE')
        return Block(statements)

    def parse_expression(self):
        return self.parse_logical_or()

    def parse_logical_or(self):
        left = self.parse_logical_and()
        
        while self.current_token().type == 'OR':
            op = self.consume().type
            right = self.parse_logical_and()
            left = BinaryOp(left, op, right)
            
        return left

    def parse_logical_and(self):
        left = self.parse_equality()
        
        while self.current_token().type == 'AND':
            op = self.consume().type
            right = self.parse_equality()
            left = BinaryOp(left, op, right)
            
        return left

    def parse_equality(self):
        left = self.parse_relational()
        
        while self.current_token().type in ('EQ', 'NEQ'):
            op = self.consume().type
            right = self.parse_relational()
            left = BinaryOp(left, op, right)
            
        return left

    def parse_relational(self):
        left = self.parse_additive()
        
        while self.current_token().type in ('LT', 'GT', 'LTE', 'GTE'):
            op = self.consume().type
            right = self.parse_additive()
            left = BinaryOp(left, op, right)
            
        return left

    def parse_additive(self):
        left = self.parse_multiplicative()
        
        while self.current_token().type in ('PLUS', 'MINUS'):
            op = self.consume().type
            right = self.parse_multiplicative()
            left = BinaryOp(left, op, right)
            
        return left

    def parse_multiplicative(self):
        left = self.parse_primary()
        
        while self.current_token().type in ('MUL', 'DIV'):
            op = self.consume().type
            right = self.parse_primary()
            left = BinaryOp(left, op, right)
            
        return left

    def parse_primary(self):
        token = self.current_token()
        
        if token.type == 'MINUS':
            self.consume('MINUS')
            expr = self.parse_primary()
            return BinaryOp(Number(0), 'MINUS', expr)
            
        elif token.type == 'NUMBER':
            self.consume()
            return Number(token.value)
            
        elif token.type == 'STRING':
            self.consume()
            return String(token.value)
            
        elif token.type == 'BOOLEAN':
            self.consume()
            return Boolean(token.value)
            
        elif token.type == 'IDENTIFIER':
            next_token = self.peek()
            if next_token.type == 'LPAREN':
                return self.parse_func_call()
            # It's merely a variable identifier
            self.consume()
            return Identifier(token.value)
            
        elif token.type == 'LBRACKET':
            return self.parse_array_literal()
            
        elif token.type == 'LPAREN':
            self.consume('LPAREN')
            expr = self.parse_expression()
            self.consume('RPAREN')
            return expr
            
        else:
            raise ParseError(f"Unexpected token {token.type} ('{token.value}') at line {token.line}, col {token.column}")

    def parse_array_literal(self):
        self.consume('LBRACKET')
        elements = []
        if self.current_token().type != 'RBRACKET':
            elements.append(self.parse_expression())
            while self.current_token().type == 'COMMA':
                self.consume('COMMA')
                elements.append(self.parse_expression())
        self.consume('RBRACKET')
        return Array(elements)

    def parse_func_call(self):
        name_token = self.consume('IDENTIFIER')
        self.consume('LPAREN')
        args = []
        if self.current_token().type != 'RPAREN':
            args.append(self.parse_expression())
            while self.current_token().type == 'COMMA':
                self.consume('COMMA')
                args.append(self.parse_expression())
        self.consume('RPAREN')
        return FuncCall(name_token.value, args)
