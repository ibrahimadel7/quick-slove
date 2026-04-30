from ast_nodes import *

class IRInstruction:
    def __init__(self, op, result, arg1=None, arg2=None):
        self.op = op
        self.result = result
        self.arg1 = arg1
        self.arg2 = arg2

    def __repr__(self):
        res = f"{self.result} = " if self.result else ""
        arg1_str = str(self.arg1) if self.arg1 is not None else ""
        arg2_str = f" {self.op} {self.arg2}" if self.arg2 is not None else ""
        
        if self.op in ['LABEL', 'JUMP', 'JUMP_IF_FALSE', 'PRINT', 'ENTER_SCOPE', 'EXIT_SCOPE', 'HALT', 'CALL', 'ARRAY_LIT']:
            if self.op == 'LABEL': return f"LABEL {self.result}"
            if self.op == 'JUMP': return f"JUMP {self.result}"
            if self.op == 'JUMP_IF_FALSE': return f"IF NOT {self.arg1} JUMP {self.result}"
            if self.op == 'PRINT': return f"PRINT {self.arg1}"
            if self.op == 'ENTER_SCOPE': return "ENTER_SCOPE"
            if self.op == 'EXIT_SCOPE': return "EXIT_SCOPE"
            if self.op == 'HALT': return "HALT"
            if self.op == 'CALL': return f"{self.result} = CALL {self.arg1}({', '.join(map(str, self.arg2))})"
            if self.op == 'ARRAY_LIT': return f"{self.result} = [{', '.join(map(str, self.arg2))}]"
            
        return f"{res}{arg1_str}{arg2_str}"

class IRGenerator:
    def __init__(self):
        self.instructions = []
        self.temp_count = 0
        self.label_count = 0

    def new_temp(self):
        self.temp_count += 1
        return f"t{self.temp_count}"

    def new_label(self, prefix="L"):
        self.label_count += 1
        return f"{prefix}{self.label_count}"

    def emit(self, op, result=None, arg1=None, arg2=None):
        instr = IRInstruction(op, result, arg1, arg2)
        self.instructions.append(instr)
        return result

    def generate(self, node):
        self.instructions = []
        self.visit(node)
        self.emit('HALT')
        return self.instructions

    def visit(self, node):
        method_name = f'visit_{node.__class__.__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        pass

    def visit_Program(self, node):
        for stmt in node.statements:
            self.visit(stmt)

    def visit_Block(self, node):
        self.emit('ENTER_SCOPE')
        for stmt in node.statements:
            self.visit(stmt)
        self.emit('EXIT_SCOPE')

    def visit_Number(self, node):
        return node.value

    def visit_String(self, node):
        return f'"{node.value}"'

    def visit_Boolean(self, node):
        return "true" if node.value else "false"

    def visit_Identifier(self, node):
        return node.name

    def visit_BinaryOp(self, node):
        left = self.visit(node.left)
        right = self.visit(node.right)
        temp = self.new_temp()
        self.emit(node.op, temp, left, right)
        return temp

    def visit_VarDecl(self, node):
        val = self.visit(node.value)
        self.emit('MOVE', node.name, val)

    def visit_Assign(self, node):
        val = self.visit(node.value)
        self.emit('MOVE', node.name, val)

    def visit_Print(self, node):
        val = self.visit(node.value)
        self.emit('PRINT', None, val)

    def visit_If(self, node):
        else_label = self.new_label("ELSE")
        end_label = self.new_label("END_IF")
        
        cond = self.visit(node.condition)
        self.emit('JUMP_IF_FALSE', else_label if node.false_branch else end_label, cond)
        
        self.visit(node.true_branch)
        if node.false_branch:
            self.emit('JUMP', end_label)
            self.emit('LABEL', else_label)
            self.visit(node.false_branch)
            
        self.emit('LABEL', end_label)

    def visit_FuncCall(self, node):
        args = [self.visit(arg) for arg in node.args]
        temp = self.new_temp()
        self.emit('CALL', temp, node.name, args)
        return temp

    def visit_Array(self, node):
        elements = [self.visit(el) for el in node.elements]
        temp = self.new_temp()
        self.emit('ARRAY_LIT', temp, None, elements)
        return temp
