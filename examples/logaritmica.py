"""
Ejemplo 5: Complejidad logarítmica.
Complejidad esperada: O(log n).

El while divide sucesivamente la variable `n` por 2 en cada
iteración. Después de aproximadamente log2(n) pasos, n llega a 1
y el bucle termina. Es el patrón típico de la búsqueda binaria.
"""


def dividir_a_la_mitad(n):
    """Cuenta cuántas veces se puede dividir n por 2 antes de llegar a 1."""
    pasos = 0
    while n > 1:
        n = n // 2
        pasos += 1
    return pasos


def busqueda_binaria(lista, objetivo):
    """Búsqueda binaria iterativa sobre una lista ordenada."""
    izquierda = 0
    derecha = len(lista) - 1
    while izquierda <= derecha:
        medio = (izquierda + derecha) // 2
        if lista[medio] == objetivo:
            return medio
        elif lista[medio] < objetivo:
            izquierda = medio + 1
        else:
            derecha = medio - 1
    return -1


if __name__ == "__main__":
    print(dividir_a_la_mitad(1024))            # 10
    print(busqueda_binaria([1, 3, 5, 7, 9, 11, 13], 7))
