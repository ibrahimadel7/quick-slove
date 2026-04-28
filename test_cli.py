from lexer import Lexer
from parser import Parser
from interpreter import Interpreter

with open("examples.txt", "r") as f:
    code = f.read()

cleaned_lines = []
for line in code.split('\n'):
    if '//' in line:
        line = line[:line.index('//')]
    cleaned_lines.append(line)
cleaned_code = '\n'.join(cleaned_lines)

print("--- TESTING EXAMPLES ---")
lexer = Lexer(cleaned_code)
tokens = lexer.tokenize()
parser = Parser(tokens)
ast = parser.parse()
interpreter = Interpreter()

try:
    for i, statement in enumerate(ast.statements):
        print(f"Executing statement {i}: {type(statement).__name__}")
        interpreter.visit(statement)
except Exception as e:
    import traceback
    traceback.print_exc()

print("\nOutput:")
print("\n".join(interpreter.output))
print("--- TEST COMPLETE ---")
