"""
Estimador de complejidad temporal y espacial.

Aplica reglas heurísticas sobre las métricas recolectadas por el
analizador y devuelve una estimación Big O junto con la justificación
en lenguaje claro y un conjunto de recomendaciones.
"""
from typing import Dict, List

from analyzer import CodeMetrics


# Orden canónico de complejidades, de mejor a peor.
COMPLEXITY_ORDER = [
    "O(1)", "O(log n)", "O(n)", "O(n log n)",
    "O(n^2)", "O(n^3)", "O(2^n)", "O(n!)",
]

# Evaluación cualitativa de cada complejidad temporal.
QUALITATIVE = {
    "O(1)":       "Excelente: tiempo constante, independiente del tamaño de la entrada.",
    "O(log n)":   "Excelente: crecimiento muy lento; ideal para entradas grandes.",
    "O(n)":       "Buena: crecimiento lineal; aceptable para la mayoría de los casos.",
    "O(n log n)": "Buena/aceptable: típica de algoritmos de ordenamiento eficientes.",
    "O(n^2)":     "Aceptable para entradas pequeñas, pero puede ser costosa para entradas grandes.",
    "O(n^3)":     "Mala para entradas medianas o grandes; revisar bucles anidados.",
    "O(2^n)":     "Mala o muy costosa: crecimiento exponencial; sólo viable para n muy pequeños.",
    "O(n!)":      "Muy mala para entradas grandes: crecimiento factorial.",
}


class ComplexityEstimator:
    """
    Decide la complejidad temporal y espacial del archivo en base a las
    métricas recolectadas. Devuelve además la justificación textual
    para que el reporte sea autoexplicativo.
    """

    def __init__(self, metrics: CodeMetrics) -> None:
        self.m = metrics

    def estimate(self) -> Dict[str, object]:
        time_complexity, time_reasons = self._estimate_time()
        space_complexity, space_reasons = self._estimate_space()
        recommendations = self._recommendations(time_complexity, space_complexity)
        return {
            "time_complexity": time_complexity,
            "time_justification": time_reasons,
            "space_complexity": space_complexity,
            "space_justification": space_reasons,
            "qualitative": QUALITATIVE.get(time_complexity, "Sin clasificación."),
            "recommendations": recommendations,
        }

    # ------------------------------------------------------------------
    # Estimación temporal
    # ------------------------------------------------------------------

    def _estimate_time(self):
        m = self.m
        reasons: List[str] = []

        # 1) Recursividad múltiple → exponencial (típico Fibonacci recursivo).
        if m.multi_recursive_functions:
            funcs = ", ".join(m.multi_recursive_functions)
            reasons.append(
                f"Se detectó recursividad múltiple en: {funcs} "
                f"(la función se llama a sí misma más de una vez en el cuerpo). "
                f"Es el patrón clásico de complejidad exponencial."
            )
            return "O(2^n)", reasons

        # 2) Bucles anidados → complejidad polinómica.
        if m.max_loop_depth >= 3:
            reasons.append(
                f"Se detectaron {m.max_loop_depth} bucles anidados, "
                f"lo que sugiere una complejidad polinómica de orden cúbico."
            )
            return "O(n^3)", reasons

        if m.max_loop_depth == 2:
            reasons.append(
                "Se detectaron dos bucles anidados (un bucle dentro de otro), "
                "por lo tanto se estima una complejidad cuadrática."
            )
            return "O(n^2)", reasons

        if m.max_loop_depth == 1:
            # Un bucle simple + sort()/sorted() dominante → O(n log n).
            if m.sort_calls > 0:
                reasons.append(
                    f"Se detectó un bucle simple combinado con {m.sort_calls} "
                    f"llamada(s) a sort/sorted, lo que sugiere una complejidad O(n log n)."
                )
                return "O(n log n)", reasons
            # Un único while que divide su variable de control por una constante.
            if m.log_pattern_in_while and m.while_loops >= 1 and m.for_loops == 0:
                reasons.append(
                    "Se detectó un while donde una variable se divide sucesivamente "
                    "(por ejemplo n = n // 2), patrón típico de complejidad logarítmica."
                )
                return "O(log n)", reasons
            reasons.append(
                "Se detectó un único bucle (for/while) sin anidamiento, "
                "por lo tanto se estima una complejidad lineal."
            )
            return "O(n)", reasons

        # 3) Sin bucles: revisar otros patrones.
        if m.log_pattern_in_while:
            reasons.append(
                "Se detectó un while con división sucesiva de una variable, "
                "por lo tanto se estima una complejidad logarítmica."
            )
            return "O(log n)", reasons

        if m.has_recursion and not m.multi_recursive_functions:
            reasons.append(
                "Se detectó recursividad simple (la función se llama a sí misma "
                "una vez por invocación), se asume una complejidad lineal."
            )
            return "O(n)", reasons

        if m.sort_calls > 0:
            reasons.append(
                f"Se detectaron {m.sort_calls} llamada(s) a sort/sorted; "
                f"el ordenamiento domina con complejidad O(n log n)."
            )
            return "O(n log n)", reasons

        reasons.append(
            "No se detectaron bucles relevantes ni recursividad, "
            "por lo tanto se estima una complejidad constante."
        )
        return "O(1)", reasons

    # ------------------------------------------------------------------
    # Estimación espacial
    # ------------------------------------------------------------------

    def _estimate_space(self):
        m = self.m
        reasons: List[str] = []

        if m.nested_data_creation:
            reasons.append(
                "Se detectó la creación de estructuras anidadas (matrices o "
                "comprensiones de listas dentro de listas), lo que sugiere "
                "una complejidad espacial cuadrática."
            )
            return "O(n^2)", reasons

        total_structs = sum(m.data_structures.values()) + sum(m.comprehensions.values())
        if total_structs > 0:
            reasons.append(
                f"Se detectaron {total_structs} estructura(s) de datos "
                f"(listas, diccionarios, sets, tuplas o comprensiones) que "
                f"podrían crecer con la entrada."
            )
            return "O(n)", reasons

        if m.has_recursion:
            reasons.append(
                "La recursividad consume pila proporcional a la profundidad "
                "de llamadas, lo que se aproxima como O(n)."
            )
            return "O(n)", reasons

        reasons.append(
            "No se detectan estructuras que crezcan con la entrada, "
            "por lo tanto se estima complejidad espacial constante."
        )
        return "O(1)", reasons

    # ------------------------------------------------------------------
    # Recomendaciones de mejora
    # ------------------------------------------------------------------

    def _recommendations(self, time_c: str, space_c: str) -> List[str]:
        m = self.m
        recs: List[str] = []

        if m.multi_recursive_functions:
            recs.append(
                "Aplicar memoización o programación dinámica para evitar "
                "recalcular subproblemas (puede reducir de O(2^n) a O(n))."
            )
        if m.max_loop_depth >= 2:
            recs.append(
                "Revisar los bucles anidados: a veces pueden reemplazarse por "
                "estructuras auxiliares (sets/diccionarios) para bajar de O(n^2) a O(n)."
            )
        if m.while_loops > 0 and not m.log_pattern_in_while and m.max_loop_depth == 1:
            recs.append(
                "Si el while no avanza dividiendo la entrada, evaluar si puede "
                "hacerlo (búsqueda binaria) para mejorar a O(log n)."
            )
        if m.sort_calls == 0 and m.max_loop_depth >= 2:
            recs.append(
                "Ordenar previamente los datos a veces permite aplicar técnicas "
                "más eficientes (two-pointers, búsqueda binaria)."
            )
        if space_c in ("O(n)", "O(n^2)"):
            recs.append(
                "Evaluar si las estructuras intermedias son realmente necesarias "
                "o si pueden reemplazarse por generadores/iteración perezosa."
            )
        if not recs:
            recs.append(
                "El código ya presenta una complejidad razonable. "
                "Mantener el estilo claro y modular."
            )
        return recs
