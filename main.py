"""
Simulador de Complejidad Computacional
Materia: Modelos y Simulación

Punto de entrada del proyecto. Permite analizar un archivo Python
desde línea de comandos o mediante un menú interactivo simple.
"""
import os
import sys

# En Windows la consola por defecto usa cp1252 y no puede imprimir
# caracteres como →, └ o ←. Forzamos UTF-8 para evitar UnicodeEncodeError.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

from analyzer import CodeAnalyzer
from complexity_estimator import ComplexityEstimator
from graph_generator import generate_complexity_graph
from report_generator import build_report, print_report, save_report

# Carpeta donde se encuentran los ejemplos provistos con el proyecto.
EXAMPLES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "examples")


def analyze_file(file_path: str) -> None:
    """Ejecuta el pipeline completo: análisis → estimación → gráfica → reporte."""
    if not os.path.isfile(file_path):
        print(f"[Error] No se encontró el archivo: {file_path}")
        return

    with open(file_path, "r", encoding="utf-8") as f:
        source = f.read()

    # 1) Análisis estructural mediante AST.
    try:
        analyzer = CodeAnalyzer(source)
        metrics = analyzer.analyze()
    except SyntaxError as e:
        print(f"[Error] El archivo tiene errores de sintaxis: {e}")
        return

    # 2) Estimación heurística de complejidad temporal y espacial.
    estimator = ComplexityEstimator(metrics)
    estimation = estimator.estimate()

    # 3) Gráfica comparativa con la curva estimada resaltada.
    graph_path = generate_complexity_graph(
        highlighted=estimation["time_complexity"],
        output_path="complexity_graph.png",
    )

    # 4) Reporte final: consola + archivo .txt.
    report = build_report(file_path, metrics, estimation, graph_path)
    print_report(report)
    save_report(report, "reporte_complejidad.txt")


def list_examples() -> None:
    """Lista los archivos .py disponibles en la carpeta de ejemplos."""
    if not os.path.isdir(EXAMPLES_DIR):
        print("[Info] No hay carpeta de ejemplos.")
        return
    files = sorted(f for f in os.listdir(EXAMPLES_DIR) if f.endswith(".py"))
    if not files:
        print("[Info] No hay ejemplos disponibles.")
        return
    print("\nEjemplos disponibles:")
    for i, name in enumerate(files, start=1):
        print(f"  {i}. examples/{name}")


def interactive_menu() -> None:
    """Menú simple por consola para usuarios que prefieren no usar argumentos."""
    while True:
        print("\n=== Simulador de Complejidad Computacional ===")
        print("1. Analizar archivo")
        print("2. Ver ejemplos disponibles")
        print("3. Salir")
        choice = input("Opción: ").strip()
        if choice == "1":
            path = input("Ruta del archivo .py: ").strip().strip('"').strip("'")
            analyze_file(path)
        elif choice == "2":
            list_examples()
        elif choice == "3":
            print("Saliendo...")
            break
        else:
            print("[Error] Opción inválida.")


def main() -> None:
    # Si se pasa un argumento se ejecuta en modo CLI; si no, se abre el menú.
    if len(sys.argv) >= 2:
        analyze_file(sys.argv[1])
    else:
        interactive_menu()


if __name__ == "__main__":
    main()
