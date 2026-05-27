"""
Ejemplo 4: Fibonacci recursivo.
Complejidad esperada: O(2^n).

La función se llama a sí misma DOS veces por invocación
(fibonacci(n - 1) + fibonacci(n - 2)), lo que produce un árbol
de llamadas exponencial. Es el ejemplo canónico de cómo NO
implementar Fibonacci en la práctica (se mejora con memoización
hasta llegar a O(n)).
"""


def fibonacci(n):
    if n < 2:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)


if __name__ == "__main__":
    for i in range(10):
        print(f"fib({i}) = {fibonacci(i)}")
