from qs_builtins import BUILTINS

class InterpreterError(Exception):
    pass

class Interpreter:
    def __init__(self):
        # Global environment with builtins initialized
        self.global_env = {}
        for name, func in BUILTINS.items():
            self.global_env[name] = func
            
        self.envs = [self.global_env] # Stack of environments for block scoping
        self.output = []              # Store stdout strings for GUI

    def get_symbol_table_str(self):
        # Display the current visible environment, filtering out callable builtins for clarity
        visible = {}
        for env in self.envs:
            visible.update(env)
            
        table_lines = []
        for k, v in visible.items():
            if not callable(v):
                table_lines.append(f"{k} = {v}")
        return "\n".join(table_lines)

    def define(self, name, value):
        self.envs[-1][name] = value

    def assign(self, name, value):
        for env in reversed(self.envs):
            if name in env:
                env[name] = value
                return
        raise InterpreterError(f"Undefined variable '{name}'")

    def lookup(self, name):
        for env in reversed(self.envs):
            if name in env:
                return env[name]
        raise InterpreterError(f"Undefined variable '{name}'")

    def push_env(self):
        self.envs.append({})

    def pop_env(self):
        self.envs.pop()

    def interpret(self, program):
        self.output = []
        try:
            self.visit(program)
        except InterpreterError:
            raise
        except Exception as e:
            raise InterpreterError(str(e))
        return "\n".join(self.output)

    def visit(self, node):
        method_name = f'visit_{node.__class__.__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        raise InterpreterError(f"No visit_{node.__class__.__name__} method")

    def visit_Program(self, node):
        result = None
        for statement in node.statements:
            result = self.visit(statement)
        return result

    def visit_Number(self, node):
        return node.value

    def visit_String(self, node):
        return node.value

    def visit_Boolean(self, node):
        return node.value

    def visit_Identifier(self, node):
        return self.lookup(node.name)

    def visit_Array(self, node):
        return [self.visit(element) for element in node.elements]

    def visit_BinaryOp(self, node):
        left = self.visit(node.left)
        right = self.visit(node.right)

        if node.op == 'PLUS':
            return left + right
        elif node.op == 'MINUS':
            return left - right
        elif node.op == 'MUL':
            return left * right
        elif node.op == 'DIV':
            return left / right
        elif node.op == 'EQ':
            return left == right
        elif node.op == 'NEQ':
            return left != right
        elif node.op == 'GT':
            return left > right
        elif node.op == 'LT':
            return left < right
        elif node.op == 'GTE':
            return left >= right
        elif node.op == 'LTE':
            return left <= right
        elif node.op == 'AND':
            return left and right
        elif node.op == 'OR':
            return left or right
        else:
            raise InterpreterError(f"Unknown operator {node.op}")

    def visit_VarDecl(self, node):
        value = self.visit(node.value)
        # We can implement explicit type checking later, but for now we store the variable.
        self.define(node.name, value)

    def visit_Assign(self, node):
        value = self.visit(node.value)
        self.assign(node.name, value)

    def visit_Print(self, node):
        value = self.visit(node.value)
        self.output.append(str(value))

    def visit_If(self, node):
        condition = self.visit(node.condition)
        if condition:
            self.visit(node.true_branch)
        elif node.false_branch is not None:
            self.visit(node.false_branch)

    def visit_Block(self, node):
        self.push_env()
        try:
            for statement in node.statements:
                self.visit(statement)
        finally:
            self.pop_env()

    def visit_FuncCall(self, node):
        func = self.lookup(node.name)
        if not callable(func):
            raise InterpreterError(f"'{node.name}' is not callable")
            
        args = [self.visit(arg) for arg in node.args]
        return func(*args)
