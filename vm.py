class VMError(Exception):
    pass

class QuickSloveVM:
    def __init__(self, instructions_str):
        self.instructions = [line.strip() for line in instructions_str.split('\n') if line.strip() and not line.startswith(';')]
        self.stack = []
        self.globals = {}
        self.scopes = [{}] # Stack of scopes
        self.pc = 0        # Program counter
        self.labels = {}   # Label to PC mapping
        self.output = []
        
        self._pre_pass()

    def _pre_pass(self):
        """Build label mapping and remove LABEL instructions for efficiency."""
        cleaned_instrs = []
        pc = 0
        for instr in self.instructions:
            if instr.startswith('LABEL '):
                label_name = instr.split(' ')[1]
                self.labels[label_name] = pc
            else:
                cleaned_instrs.append(instr)
                pc += 1
        self.instructions = cleaned_instrs

    def run(self):
        while self.pc < len(self.instructions):
            instr = self.instructions[self.pc]
            parts = instr.split(' ', 1)
            op = parts[0]
            arg = parts[1] if len(parts) > 1 else None
            
            # Handle comments in instruction lines
            if ';' in (arg or ''):
                arg = arg.split(';')[0].strip()

            if op == 'HALT':
                break
            elif op == 'PUSH_CONST':
                val = arg
                # Try to convert to float/int
                try:
                    if '.' in val:
                        val = float(val)
                    else:
                        val = int(val)
                except:
                    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
                        val = val[1:-1] # String
                    elif val.lower() == 'true':
                        val = True
                    elif val.lower() == 'false':
                        val = False
                self.stack.append(val)
            elif op == 'LOAD_VAR':
                name = arg
                found = False
                for scope in reversed(self.scopes):
                    if name in scope:
                        self.stack.append(scope[name])
                        found = True
                        break
                if not found:
                    from qs_builtins import BUILTINS
                    if name in BUILTINS:
                        self.stack.append(BUILTINS[name])
                    else:
                        raise VMError(f"Undefined variable '{name}'")
            elif op == 'STORE_VAR':
                name = arg
                val = self.stack.pop()
                # Check if it exists in any scope for update, otherwise define in current
                updated = False
                for scope in reversed(self.scopes):
                    if name in scope:
                        scope[name] = val
                        updated = True
                        break
                if not updated:
                    self.scopes[-1][name] = val
            elif op == 'ADD':
                b = self.stack.pop()
                a = self.stack.pop()
                self.stack.append(a + b)
            elif op == 'SUB':
                b = self.stack.pop()
                a = self.stack.pop()
                self.stack.append(a - b)
            elif op == 'MUL':
                b = self.stack.pop()
                a = self.stack.pop()
                self.stack.append(a * b)
            elif op == 'DIV':
                b = self.stack.pop()
                a = self.stack.pop()
                self.stack.append(a / b)
            elif op == 'CMP_EQ':
                b = self.stack.pop()
                a = self.stack.pop()
                self.stack.append(a == b)
            elif op == 'CMP_NEQ':
                b = self.stack.pop()
                a = self.stack.pop()
                self.stack.append(a != b)
            elif op == 'CMP_GT':
                b = self.stack.pop()
                a = self.stack.pop()
                self.stack.append(a > b)
            elif op == 'CMP_LT':
                b = self.stack.pop()
                a = self.stack.pop()
                self.stack.append(a < b)
            elif op == 'CMP_GTE':
                b = self.stack.pop()
                a = self.stack.pop()
                self.stack.append(a >= b)
            elif op == 'CMP_LTE':
                b = self.stack.pop()
                a = self.stack.pop()
                self.stack.append(a <= b)
            elif op == 'LOGIC_AND':
                b = self.stack.pop()
                a = self.stack.pop()
                self.stack.append(a and b)
            elif op == 'LOGIC_OR':
                b = self.stack.pop()
                a = self.stack.pop()
                self.stack.append(a or b)
            elif op == 'ENTER_SCOPE':
                self.scopes.append({})
            elif op == 'EXIT_SCOPE':
                self.scopes.pop()
            elif op == 'PRINT':
                val = self.stack.pop()
                self.output.append(str(val))
            elif op == 'JUMP':
                self.pc = self.labels[arg]
                continue
            elif op == 'JUMP_IF_FALSE':
                cond = self.stack.pop()
                if not cond:
                    self.pc = self.labels[arg]
                    continue
            elif op == 'CALL':
                parts = [p.strip() for p in arg.split(',')]
                name = parts[0]
                argc = int(parts[1])
                args = []
                for _ in range(argc):
                    args.insert(0, self.stack.pop())
                
                from qs_builtins import BUILTINS
                if name in BUILTINS:
                    res = BUILTINS[name](*args)
                    self.stack.append(res)
                else:
                    raise VMError(f"Function '{name}' not found in builtins (User functions not supported in VM yet)")
            elif op == 'MAKE_ARRAY':
                argc = int(arg)
                arr = []
                for _ in range(argc):
                    arr.insert(0, self.stack.pop())
                self.stack.append(arr)
            else:
                raise VMError(f"Unknown opcode: {op}")
            
            self.pc += 1
        return "\n".join(self.output)

    def get_symbol_table_str(self):
        visible = {}
        for scope in self.scopes:
            visible.update(scope)
        lines = []
        for k, v in visible.items():
            if not callable(v):
                lines.append(f"{k} = {v}")
        return "\n".join(lines)
