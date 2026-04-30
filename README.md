# Quick Slove

Quick Slove is a custom mini-compiler and IDE for a domain-specific language designed for clarity and efficiency. It features a full compiler pipeline (Lexical Analysis, Parsing, and Interpretation) paired with a modern PyQt5 GUI.

## Features

- **Typed Variable Declarations**: Explicitly declare variables with types like `int` and `array`.
- **Block Scoping**: Support for local scopes using curly braces `{}`.
- **Control Flow**: Robust `if`, `else if`, and `else` statements with boolean logic (`and`, `or`).
- **Rich Built-ins**: Includes algorithmic functions like Binary Search and Fibonacci, as well as utility functions for arrays and strings.
- **Modern IDE**: A dark-themed GUI built with PyQt5, featuring:
  - Real-time syntax highlighting.
  - Symbolic table view to monitor variable states.
  - Integrated output console.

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
- `interpreter.py`: AST visitor that executes the code.
- `gui.py`: PyQt5-based IDE implementation.
- `qs_builtins.py`: Implementation of built-in functions.
- `examples.txt`: Sample code snippets for testing.

## License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
