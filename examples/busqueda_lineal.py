"""
Ejemplo 2: Búsqueda lineal.
Complejidad esperada: O(n).

Recorre la lista de izquierda a derecha hasta encontrar el objetivo.
En el peor caso (objetivo al final o ausente) hace n comparaciones.
"""


def buscar(lista, objetivo):
    for i in range(len(lista)):
        if lista[i] == objetivo:
            return i
    return -1


if __name__ == "__main__":
    datos = [4, 8, 15, 16, 23, 42]
    print(buscar(datos, 23))
    print(buscar(datos, 99))
