from ast_nodes import *

class CodeGenerator:
    def __init__(self):
        self.instructions = []

    def emit(self, instr):
        self.instructions.append(instr)

    def generate(self, ir_instructions):
        self.instructions = ["; --- Quick Slove Generated Assembly from IR ---"]
        
        for instr in ir_instructions:
            self.visit_ir(instr)
            
        return "\n".join(self.instructions)

    def visit_ir(self, instr):
        op = instr.op
        
        if op == 'MOVE':
            self.push_val(instr.arg1)
            self.emit(f"STORE_VAR {instr.result}")
            
        elif op in ['PLUS', 'MINUS', 'MUL', 'DIV', 'EQ', 'NEQ', 'GT', 'LT', 'GTE', 'LTE', 'AND', 'OR']:
            self.push_val(instr.arg1)
            self.push_val(instr.arg2)
            
            ops = {
                'PLUS': 'ADD', 'MINUS': 'SUB', 'MUL': 'MUL', 'DIV': 'DIV',
                'EQ': 'CMP_EQ', 'NEQ': 'CMP_NEQ', 'GT': 'CMP_GT', 'LT': 'CMP_LT',
                'GTE': 'CMP_GTE', 'LTE': 'CMP_LTE', 'AND': 'LOGIC_AND', 'OR': 'LOGIC_OR'
            }
            self.emit(ops.get(op))
            self.emit(f"STORE_VAR {instr.result}")
            
        elif op == 'PRINT':
            self.push_val(instr.arg1)
            self.emit("PRINT")
            
        elif op == 'LABEL':
            self.emit(f"LABEL {instr.result}")
            
        elif op == 'JUMP':
            self.emit(f"JUMP {instr.result}")
            
        elif op == 'JUMP_IF_FALSE':
            self.push_val(instr.arg1)
            self.emit(f"JUMP_IF_FALSE {instr.result}")
            
        elif op == 'ENTER_SCOPE':
            self.emit("ENTER_SCOPE")
            
        elif op == 'EXIT_SCOPE':
            self.emit("EXIT_SCOPE")
            
        elif op == 'HALT':
            self.emit("HALT")
            
        elif op == 'CALL':
            for arg in instr.arg2:
                self.push_val(arg)
            self.emit(f"CALL {instr.arg1}, {len(instr.arg2)}")
            self.emit(f"STORE_VAR {instr.result}")

        elif op == 'ARRAY_LIT':
            for el in instr.arg2:
                self.push_val(el)
            self.emit(f"MAKE_ARRAY {len(instr.arg2)}")
            self.emit(f"STORE_VAR {instr.result}")

    def push_val(self, val):
        if isinstance(val, (int, float)):
            self.emit(f"PUSH_CONST {val}")
        elif isinstance(val, str) and (val.startswith('"') or val.startswith("'")):
            self.emit(f"PUSH_CONST {val}")
        elif val in ['true', 'false']:
             self.emit(f"PUSH_CONST {1 if val == 'true' else 0}")
        else:
            # It's a variable or temp
            self.emit(f"LOAD_VAR {val}")
