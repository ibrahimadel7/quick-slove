# Quick Slove

Quick Slove is a custom compiler and IDE designed for educational purposes. It implements a full compiler pipeline—from source code to virtual machine execution—providing a transparent look at each stage of compilation.

## Features

- **Full Compiler Pipeline**:
  - **Lexical Analysis**: Tokenizes source code.
  - **Syntactic Analysis**: Generates an Abstract Syntax Tree (AST).
  - **Semantic Analysis**: Enforces strict type checking and scope rules.
  - **Optimization**: Performs constant folding to simplify expressions at compile-time.
  - **Code Generation**: Translates the AST into a custom stack-based assembly.
  - **Virtual Machine**: Executes the generated assembly instructions in a controlled environment.
- **Modern IDE**: A dark-themed GUI built with PyQt5, featuring:
  - Real-time syntax highlighting.
  - Step-by-step visualization tabs for every compilation stage.
  - Symbol table view to monitor variable states and types.
  - Integrated output console (VM terminal).
- **Control Flow & Types**: Robust `if-else` logic, typed variable declarations (`int`, `float`, `string`, `bool`, `array`), and block scoping.

## Language Syntax

### Variables and Types
```qs
int x = 10
int y = x * 2 + 5
array arr = [1, 2, 3, 4, 5]
```

### Conditionals
```qs
if age >= 18 and salary > 30000 {
    print "Employed adult"
} else if age < 18 {
    print "Minor"
} else {
    print "Other stage"
}
```

### Scoping
```qs
int outer = 1
{
    int inner = 2
    print outer + inner
}
// inner is not accessible here
```

### Arrays and Built-in Functions
```qs
array vals = [10, -2, 5, 8, -4, 2]
print sum(vals)
print max_window_sum(vals, 3)
print binary_search(sort(vals), 5)
```

## Available Built-in Functions

| Function | Description |
| :--- | :--- |
| `print(value)` | Outputs a value to the console. |
| `input(prompt)` | Opens a dialog to take user input. |
| `len(array)` | Returns the length of an array. |
| `sum(array)` | Returns the sum of elements in an array. |
| `fib(n)` | Calculates the nth Fibonacci number. |
| `is_prime(n)` | Returns true if n is a prime number. |
| `binary_search(arr, target)` | Returns the index of the target in a sorted array. |
| `max_window_sum(arr, k)` | Finds the maximum sum of a sliding window of size k. |
| `sort(arr)` / `reverse(arr)` | Sorts or reverses an array. |
| `type_of(value)` | Returns the data type of the value. |

## Installation & Usage

### Prerequisites
- Python 3.x
- PyQt5 (`pip install PyQt5`)

### Running the IDE
To launch the Quick Slove IDE, run:
```bash
python main.py
```

### CLI Testing
To run the automated tests:
```bash
python test_cli.py
```

## Project Structure
- `lexer.py`: Lexical analysis and tokenization.
- `parser.py`: Recursive descent parser building the AST.
- `analyzer.py`: Semantic analyzer for type checking and scoping.
- `optimizer.py`: Constant folding optimization pass.
- `codegen.py`: Translates optimized AST into stack-based assembly.
- `vm.py`: Virtual Machine that executes assembly instructions.
- `gui.py`: PyQt5-based IDE with pipeline visualization.
- `qs_builtins.py`: Extended library of algorithmic and system functions.
- `examples.txt`: Sample code snippets for testing.

## License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
