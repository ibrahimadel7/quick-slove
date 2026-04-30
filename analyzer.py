from ast_nodes import *

class SemanticError(Exception):
    pass

class Analyzer:
    def __init__(self):
        self.scopes = [{}] # Stack of scopes (dictionaries of variable names)
        self.logs = []

    def log(self, message):
        self.logs.append(message)

    def push_scope(self):
        self.scopes.append({})

    def pop_scope(self):
        self.scopes.pop()

    def define(self, name, type_):
        if name in self.scopes[-1]:
            raise SemanticError(f"Variable '{name}' already declared in current scope.")
        self.scopes[-1][name] = type_
        self.log(f"Defined variable '{name}' with type '{type_}'")

    def lookup(self, name):
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return None

    def analyze(self, node):
        self.logs = ["Starting Semantic Analysis..."]
        try:
            self.visit(node)
            self.log("Semantic Analysis completed successfully.")
            return "\n".join(self.logs)
        except SemanticError as e:
            self.log(f"Semantic Error: {str(e)}")
            raise

    def visit(self, node):
        method_name = f'visit_{node.__class__.__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        # Default behavior: visit all children if possible
        if hasattr(node, '__dict__'):
            for value in node.__dict__.values():
                if isinstance(value, list):
                    for item in value:
                        if hasattr(item, '__class__') and 'ast_nodes' in str(item.__class__):
                            self.visit(item)
                elif hasattr(value, '__class__') and 'ast_nodes' in str(value.__class__):
                    self.visit(value)

    def visit_Program(self, node):
        for statement in node.statements:
            self.visit(statement)
        return None

    def visit_VarDecl(self, node):
        value_type = self.visit(node.value)
        
        # Simple type inference/checking
        declared_type = node.var_type
        if declared_type and declared_type != 'any' and value_type != 'any':
            if declared_type == 'int' and value_type != 'int':
                raise SemanticError(f"Cannot assign {value_type} to variable '{node.name}' of type {declared_type}")
            elif declared_type == 'float' and value_type not in ['int', 'float']:
                raise SemanticError(f"Cannot assign {value_type} to variable '{node.name}' of type {declared_type}")
            elif declared_type == 'string' and value_type != 'string':
                raise SemanticError(f"Cannot assign {value_type} to variable '{node.name}' of type {declared_type}")
            elif declared_type == 'bool' and value_type != 'bool':
                raise SemanticError(f"Cannot assign {value_type} to variable '{node.name}' of type {declared_type}")
            elif declared_type == 'array' and value_type != 'array':
                raise SemanticError(f"Cannot assign {value_type} to variable '{node.name}' of type {declared_type}")

        self.define(node.name, declared_type or value_type)
        return None

    def visit_Assign(self, node):
        value_type = self.visit(node.value)
        var_type = self.lookup(node.name)
        
        if var_type is None:
            from qs_builtins import BUILTINS
            if node.name not in BUILTINS:
                raise SemanticError(f"Undefined variable '{node.name}' assigned.")
            var_type = 'builtin' # Builtins are usually functions

        if var_type != 'any' and var_type != 'builtin' and value_type != 'any':
            if var_type == 'int' and value_type != 'int':
                raise SemanticError(f"Type mismatch: Variable '{node.name}' is {var_type}, but assigned {value_type}")
            elif var_type == 'float' and value_type not in ['int', 'float']:
                raise SemanticError(f"Type mismatch: Variable '{node.name}' is {var_type}, but assigned {value_type}")
            elif var_type != value_type and var_type != 'float': # Simplistic catch-all
                if var_type in ['string', 'bool', 'array'] and var_type != value_type:
                    raise SemanticError(f"Type mismatch: Variable '{node.name}' is {var_type}, but assigned {value_type}")

        self.log(f"Assigned {value_type} to '{node.name}' ({var_type})")
        return value_type

    def visit_Identifier(self, node):
        type_ = self.lookup(node.name)
        if type_ is None:
            from qs_builtins import BUILTINS
            if node.name not in BUILTINS:
                raise SemanticError(f"Undefined variable '{node.name}' used.")
            type_ = 'builtin'
        self.log(f"Resolved identifier '{node.name}' as {type_}")
        return type_

    def visit_Block(self, node):
        self.push_scope()
        for statement in node.statements:
            self.visit(statement)
        self.pop_scope()
        return None

    def visit_If(self, node):
        cond_type = self.visit(node.condition)
        if cond_type != 'bool' and cond_type != 'int': # Support 0/1 as bool
             self.log(f"Warning: If condition is {cond_type}, expected bool/int")
        
        self.visit(node.true_branch)
        if node.false_branch:
            self.visit(node.false_branch)
        return None

    def visit_FuncCall(self, node):
        from qs_builtins import BUILTINS
        if node.name not in BUILTINS:
            if self.lookup(node.name) is None:
                raise SemanticError(f"Undefined function or variable '{node.name}' called.")
        
        for arg in node.args:
            self.visit(arg)
        self.log(f"Checked function call '{node.name}'")
        
        # Return type inference for common builtins
        builtin_returns = {
            'input': 'any',
            'to_string': 'string',
            'int': 'int',
            'float': 'float',
            'len': 'int',
            'sum': 'float',
            'sort': 'array',
            'reverse': 'array',
            'is_prime': 'bool',
            'gcd': 'int',
            'lcm': 'int',
            'fib': 'int',
            'split': 'array',
            'join': 'string'
        }
        return builtin_returns.get(node.name, 'any')

    def visit_Print(self, node):
        self.visit(node.value)
        return None

    def visit_BinaryOp(self, node):
        left_type = self.visit(node.left)
        right_type = self.visit(node.right)
        
        # Arithmetic ops
        if node.op in ['PLUS', 'MINUS', 'MUL', 'DIV']:
            if (left_type == 'string' or right_type == 'string') and node.op == 'PLUS':
                return 'string' # String concatenation
            
            # Allow 'any' to bypass strict check
            if left_type != 'any' and right_type != 'any':
                if left_type not in ['int', 'float'] or right_type not in ['int', 'float']:
                    raise SemanticError(f"Binary operator {node.op} not supported between {left_type} and {right_type}")
            
            return 'float' if (left_type == 'float' or right_type == 'float' or node.op == 'DIV') else 'int'
        
        # Comparison ops
        if node.op in ['EQ', 'NEQ', 'GT', 'LT', 'GTE', 'LTE']:
            return 'bool'
            
        # Logical ops
        if node.op in ['AND', 'OR']:
            return 'bool'
            
        return 'any'

    def visit_Array(self, node):
        for element in node.elements:
            self.visit(element)
        return 'array'

    def visit_Number(self, node):
        return 'float' if isinstance(node.value, float) else 'int'
        
    def visit_String(self, node):
        return 'string'
        
    def visit_Boolean(self, node):
        return 'bool'
