import json

class ASTNode:
    def to_dict(self):
        result = {"type": self.__class__.__name__}
        for key, value in self.__dict__.items():
            if isinstance(value, ASTNode):
                result[key] = value.to_dict()
            elif isinstance(value, list) and all(isinstance(v, ASTNode) for v in value):
                result[key] = [v.to_dict() for v in value]
            elif isinstance(value, list):
                result[key] = value
            else:
                result[key] = value
        return result
        
    def __str__(self):
        return json.dumps(self.to_dict(), indent=2)

class Program(ASTNode):
    def __init__(self, statements):
        self.statements = statements

class Number(ASTNode):
    def __init__(self, value):
        self.value = value

class Boolean(ASTNode):
    def __init__(self, value):
        self.value = value

class String(ASTNode):
    def __init__(self, value):
        self.value = value

class Identifier(ASTNode):
    def __init__(self, name):
        self.name = name

class Array(ASTNode):
    def __init__(self, elements):
        self.elements = elements

class BinaryOp(ASTNode):
    def __init__(self, left, op, right):
        self.left = left
        self.op = op
        self.right = right

class VarDecl(ASTNode):
    def __init__(self, name, value, var_type=None):
        self.name = name
        self.value = value
        self.var_type = var_type

class Assign(ASTNode):
    def __init__(self, name, value):
        self.name = name
        self.value = value

class Print(ASTNode):
    def __init__(self, value):
        self.value = value

class If(ASTNode):
    def __init__(self, condition, true_branch, false_branch=None):
        self.condition = condition
        self.true_branch = true_branch
        self.false_branch = false_branch

class Block(ASTNode):
    def __init__(self, statements):
        self.statements = statements

class FuncCall(ASTNode):
    def __init__(self, name, args):
        self.name = name
        self.args = args
