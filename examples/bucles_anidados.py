"""
Ejemplo 3: Bucles anidados.
Complejidad esperada: O(n^2).

Dos bucles anidados producen n * n iteraciones, lo que da una
complejidad cuadrática. La matriz resultante también ocupa O(n^2)
en espacio.
"""


def matriz_suma_indices(n):
    matriz = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            matriz[i][j] = i + j
    return matriz


def tabla_de_multiplicar(n):
    tabla = []
    for i in range(1, n + 1):
        fila = []
        for j in range(1, n + 1):
            fila.append(i * j)
        tabla.append(fila)
    return tabla


if __name__ == "__main__":
    print(matriz_suma_indices(4))
    print(tabla_de_multiplicar(5))
