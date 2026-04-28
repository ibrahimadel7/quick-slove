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

BUILTINS = {
    "fib": qs_fib,
    "is_even": qs_is_even,
    "is_odd": qs_is_odd,
    "sum": qs_sum,
    "len": qs_len,
    "max_window_sum": qs_max_window_sum,
    "binary_search": qs_binary_search
}
