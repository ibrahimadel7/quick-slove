import math
from PyQt5.QtWidgets import QInputDialog

def qs_fib(n):
    if n <= 1:
        return n
    a, b = 0, 1
    for _ in range(int(n) - 1):
        a, b = b, a + b
    return b

def qs_is_even(x):
    return x % 2 == 0

def qs_is_odd(x):
    return x % 2 != 0

def qs_sum(arr):
    return sum(arr)

def qs_len(arr):
    return len(arr)

def qs_max_window_sum(arr, k):
    if not arr or k <= 0 or len(arr) < k:
        return 0
    k = int(k)
    current_sum = sum(arr[:k])
    max_sum = current_sum
    
    for i in range(len(arr) - k):
        current_sum = current_sum - arr[i] + arr[i+k]
        max_sum = max(max_sum, current_sum)
        
    return max_sum

def qs_binary_search(arr, target):
    left, right = 0, len(arr) - 1
    while left <= right:
        mid = (left + right) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    return -1

# --- New Extended Builtins ---

def qs_input(prompt):
    text, ok = QInputDialog.getText(None, "Quick Slove Input", str(prompt))
    if ok:
        return text
    return ""

def qs_to_int(x):
    try:
        return int(float(x))
    except (ValueError, TypeError):
        return 0

def qs_to_float(x):
    try:
        return float(x)
    except (ValueError, TypeError):
        return 0.0

def qs_to_string(x):
    if isinstance(x, bool):
        return "true" if x else "false"
    return str(x)

def qs_type_of(x):
    if isinstance(x, bool): return "boolean"
    if isinstance(x, (int, float)): return "number"
    if isinstance(x, str): return "string"
    if isinstance(x, list): return "array"
    return "unknown"

def qs_sort(arr):
    return sorted(arr)

def qs_reverse(arr):
    return list(reversed(arr))

def qs_gcd(a, b):
    return math.gcd(int(a), int(b))

def qs_factorial(n):
    return math.factorial(int(n))

def qs_is_prime(n):
    try:
        n = int(n)
        if n <= 1: return False
        for i in range(2, int(math.sqrt(n)) + 1):
            if n % i == 0: return False
        return True
    except:
        return False

def qs_substring(s, start, end):
    return str(s)[int(start):int(end)]

def qs_split(s, sep):
    return str(s).split(str(sep))

def qs_join(arr, sep):
    return str(sep).join(str(x) for x in arr)

def qs_contains(collection, item):
    if isinstance(collection, list) or isinstance(collection, str):
        return item in collection
    return False

BUILTINS = {
    # Core
    "fib": qs_fib,
    "is_even": qs_is_even,
    "is_odd": qs_is_odd,
    "sum": qs_sum,
    "len": qs_len,
    "max_window_sum": qs_max_window_sum,
    "binary_search": qs_binary_search,
    
    # System & Types
    "input": qs_input,
    "to_int": qs_to_int,
    "to_float": qs_to_float,
    "to_string": qs_to_string,
    "type_of": qs_type_of,
    
    # Algorithms & Utilities
    "sort": qs_sort,
    "reverse": qs_reverse,
    "gcd": qs_gcd,
    "factorial": qs_factorial,
    "is_prime": qs_is_prime,
    "substring": qs_substring,
    "split": qs_split,
    "join": qs_join,
    "contains": qs_contains
}
