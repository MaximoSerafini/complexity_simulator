"""
Ejemplo 1: Calculadora simple.
Complejidad esperada: O(1) (tiempo constante).

Cada operación realiza un número fijo de pasos independientemente
del tamaño de los operandos.
"""


def sumar(a, b):
    return a + b


def restar(a, b):
    return a - b


def multiplicar(a, b):
    return a * b


def dividir(a, b):
    if b == 0:
        return None
    return a / b


if __name__ == "__main__":
    print(sumar(2, 3))
    print(restar(10, 4))
    print(multiplicar(5, 6))
    print(dividir(8, 2))
