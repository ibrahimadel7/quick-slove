class IROptimizer:
    def optimize(self, ir_instructions):
        # 1. Constant Folding on 3AC
        optimized = []
        constants = {} # Map temps/vars to constant values

        for instr in ir_instructions:
            # Try to fold if it's an arithmetic operation
            if instr.op in ['PLUS', 'MINUS', 'MUL', 'DIV', 'EQ', 'NEQ', 'GT', 'LT', 'GTE', 'LTE', 'AND', 'OR']:
                arg1 = constants.get(instr.arg1, instr.arg1)
                arg2 = constants.get(instr.arg2, instr.arg2)
                
                if isinstance(arg1, (int, float)) and isinstance(arg2, (int, float)):
                    res = self.fold(instr.op, arg1, arg2)
                    if res is not None:
                        constants[instr.result] = res
                        # Emit a MOVE instead of the operation if it was folded
                        from ir_gen import IRInstruction
                        optimized.append(IRInstruction('MOVE', instr.result, res))
                        continue
                elif isinstance(arg1, str) and (arg1.startswith('"') or arg1.startswith("'")) and \
                     isinstance(arg2, str) and (arg2.startswith('"') or arg2.startswith("'")) and instr.op == 'PLUS':
                     # String concat folding
                     res = f'"{arg1[1:-1]}{arg2[1:-1]}"'
                     constants[instr.result] = res
                     from ir_gen import IRInstruction
                     optimized.append(IRInstruction('MOVE', instr.result, res))
                     continue

            # Constant propagation for MOVE
            if instr.op == 'MOVE':
                val = constants.get(instr.arg1, instr.arg1)
                if isinstance(val, (int, float, str)):
                    constants[instr.result] = val
                    instr.arg1 = val

            optimized.append(instr)
            
        return optimized

    def fold(self, op, l, r):
        try:
            if op == 'PLUS': return l + r
            if op == 'MINUS': return l - r
            if op == 'MUL': return l * r
            if op == 'DIV' and r != 0: return l / r
            if op == 'EQ': return l == r
            if op == 'NEQ': return l != r
            if op == 'GT': return l > r
            if op == 'LT': return l < r
            if op == 'GTE': return l >= r
            if op == 'LTE': return l <= r
            if op == 'AND': return l and r
            if op == 'OR': return l or r
        except:
            return None
        return None
