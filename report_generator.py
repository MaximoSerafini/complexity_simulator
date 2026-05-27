"""
Generación y salida del reporte final.

Toma las métricas y la estimación del estimador, arma un reporte
prolijo en texto plano y lo expone por dos vías: impresión por
consola y guardado en `reporte_complejidad.txt`.
"""
import os
from typing import Dict, List

from analyzer import CodeMetrics


def build_report(file_path: str, metrics: CodeMetrics,
                 estimation: Dict, graph_path: str = None) -> str:
    """Arma el texto del reporte como un único string multilínea."""
    m = metrics
    e = estimation

    lines: List[str] = []
    sep = "=" * 64

    lines.append(sep)
    lines.append("REPORTE DE COMPLEJIDAD COMPUTACIONAL")
    lines.append("Materia: Modelos y Simulación")
    lines.append(sep)
    lines.append(f"Archivo analizado : {os.path.abspath(file_path)}")
    lines.append("")

    # --- Métricas estructurales ---------------------------------------
    lines.append("[ MÉTRICAS DEL CÓDIGO ]")
    lines.append(f"  Funciones definidas       : {m.functions}")
    if m.function_names:
        lines.append(f"    └─ {', '.join(m.function_names)}")
    lines.append(f"  Bucles for                : {m.for_loops}")
    lines.append(f"  Bucles while              : {m.while_loops}")
    lines.append(f"  Sentencias if             : {m.if_statements}")
    lines.append(f"  Ramas elif                : {m.elif_branches}")
    lines.append(f"  Ramas else                : {m.else_branches}")
    lines.append(f"  Llamadas a funciones      : {m.function_calls}")
    lines.append(f"  Anidamiento máx. bucles   : {m.max_loop_depth}")
    lines.append(f"  Anidamiento máx. ifs      : {m.max_conditional_depth}")
    lines.append(f"  Recursividad detectada    : {'sí' if m.has_recursion else 'no'}")
    if m.recursive_functions:
        lines.append(f"    └─ funciones recursivas        : {', '.join(m.recursive_functions)}")
    if m.multi_recursive_functions:
        lines.append(f"    └─ recursividad múltiple en    : {', '.join(m.multi_recursive_functions)}")
    lines.append(f"  Llamadas a sort/sorted    : {m.sort_calls}")
    lines.append(f"  Patrón log n en while     : {'sí' if m.log_pattern_in_while else 'no'}")
    lines.append(f"  Operaciones dentro de bucles: {m.operations_in_loops}")
    lines.append("")

    # --- Estructuras de datos -----------------------------------------
    lines.append("[ ESTRUCTURAS DE DATOS DETECTADAS ]")
    for k, v in m.data_structures.items():
        lines.append(f"  {k:<10}: {v}")
    for k, v in m.comprehensions.items():
        lines.append(f"  comp. {k:<5}: {v}")
    lines.append(f"  Creación anidada (matrices): {'sí' if m.nested_data_creation else 'no'}")
    lines.append("")

    # --- Complejidad estimada -----------------------------------------
    lines.append("[ COMPLEJIDAD ESTIMADA ]")
    lines.append(f"  Tiempo  : {e['time_complexity']}")
    for r in e["time_justification"]:
        lines.append(f"    → {r}")
    lines.append(f"  Espacio : {e['space_complexity']}")
    for r in e["space_justification"]:
        lines.append(f"    → {r}")
    lines.append("")

    # --- Evaluación cualitativa ---------------------------------------
    lines.append("[ EVALUACIÓN CUALITATIVA ]")
    lines.append(f"  {e['qualitative']}")
    lines.append("")

    # --- Recomendaciones ----------------------------------------------
    lines.append("[ RECOMENDACIONES ]")
    for r in e["recommendations"]:
        lines.append(f"  • {r}")
    lines.append("")

    if graph_path:
        lines.append(f"Gráfica generada en: {graph_path}")
    else:
        lines.append("Gráfica disponible en la interfaz web (Chart.js interactivo).")
    lines.append(sep)

    return "\n".join(lines)


def print_report(report: str) -> None:
    """Imprime el reporte en consola."""
    print(report)


def save_report(report: str, path: str) -> None:
    """Guarda el reporte en disco y avisa al usuario dónde quedó."""
    abs_path = os.path.abspath(path)
    with open(abs_path, "w", encoding="utf-8") as f:
        f.write(report)
    print(f"\nReporte guardado en: {abs_path}")
