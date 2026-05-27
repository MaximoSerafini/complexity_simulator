"""
Backend FastAPI para el Simulador de Complejidad Computacional.

Reutiliza los módulos analyzer / complexity_estimator / graph_generator /
report_generator del modo CLI y los expone vía endpoints HTTP, sirviendo
además la interfaz web estática.

Para levantarlo:
    pip install -r requirements.txt
    python app.py
    # luego abrir http://localhost:8000
"""
import os
import sys
import tempfile

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

# UTF-8 para logs en consolas Windows (cp1252).
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

from analyzer import CodeAnalyzer, CodeMetrics
from complexity_estimator import ComplexityEstimator
from graph_generator import generate_complexity_graph
from report_generator import build_report

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
EXAMPLES_DIR = os.path.join(BASE_DIR, "examples")

app = FastAPI(
    title="Simulador de Complejidad Computacional",
    description="Analizador AST + estimador Big O (Modelos y Simulación).",
    version="1.0.0",
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


# ---------------------------------------------------------------------
# Modelos
# ---------------------------------------------------------------------

class AnalyzeRequest(BaseModel):
    code: str
    filename: str = "codigo.py"


# ---------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------

def _metrics_to_dict(m: CodeMetrics) -> dict:
    """Convierte CodeMetrics a dict serializable."""
    return {
        "functions": m.functions,
        "function_names": m.function_names,
        "for_loops": m.for_loops,
        "while_loops": m.while_loops,
        "if_statements": m.if_statements,
        "elif_branches": m.elif_branches,
        "else_branches": m.else_branches,
        "function_calls": m.function_calls,
        "max_loop_depth": m.max_loop_depth,
        "max_conditional_depth": m.max_conditional_depth,
        "has_recursion": m.has_recursion,
        "recursive_functions": m.recursive_functions,
        "multi_recursive_functions": m.multi_recursive_functions,
        "data_structures": m.data_structures,
        "comprehensions": m.comprehensions,
        "nested_data_creation": m.nested_data_creation,
        "log_pattern_in_while": m.log_pattern_in_while,
        "sort_calls": m.sort_calls,
        "operations_in_loops": m.operations_in_loops,
    }


def _run_analysis(code: str):
    """Corre analizador + estimador, traduce SyntaxError → HTTP 400."""
    try:
        analyzer = CodeAnalyzer(code)
        metrics = analyzer.analyze()
    except SyntaxError as e:
        raise HTTPException(
            status_code=400,
            detail=f"El código tiene errores de sintaxis: {e}",
        )
    estimator = ComplexityEstimator(metrics)
    estimation = estimator.estimate()
    return metrics, estimation


# ---------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------

@app.get("/", response_class=HTMLResponse)
def root():
    """Sirve la SPA."""
    with open(os.path.join(STATIC_DIR, "index.html"), encoding="utf-8") as f:
        return f.read()


@app.post("/api/analyze")
def analyze_endpoint(req: AnalyzeRequest):
    """Analiza código pegado y devuelve métricas + estimación."""
    metrics, estimation = _run_analysis(req.code)
    return {
        "filename": req.filename,
        "metrics": _metrics_to_dict(metrics),
        "estimation": estimation,
    }


@app.post("/api/analyze-file")
async def analyze_file_endpoint(file: UploadFile = File(...)):
    """Analiza un archivo .py subido (multipart/form-data)."""
    raw = await file.read()
    code = raw.decode("utf-8", errors="replace")
    metrics, estimation = _run_analysis(code)
    return JSONResponse({
        "filename": file.filename,
        "code": code,
        "metrics": _metrics_to_dict(metrics),
        "estimation": estimation,
    })


@app.post("/api/report")
def report_endpoint(req: AnalyzeRequest):
    """Genera y devuelve el reporte .txt como descarga."""
    metrics, estimation = _run_analysis(req.code)
    report = build_report(req.filename, metrics, estimation, graph_path=None)
    return Response(
        content=report,
        media_type="text/plain; charset=utf-8",
        headers={
            "Content-Disposition": 'attachment; filename="reporte_complejidad.txt"'
        },
    )


@app.post("/api/graph")
def graph_endpoint(req: AnalyzeRequest):
    """Genera la gráfica matplotlib y la devuelve como PNG."""
    _, estimation = _run_analysis(req.code)
    tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
    tmp.close()
    generate_complexity_graph(estimation["time_complexity"], tmp.name)
    return FileResponse(
        tmp.name,
        media_type="image/png",
        filename="complexity_graph.png",
    )


@app.get("/api/examples")
def examples_endpoint():
    """Devuelve los archivos de ejemplo con su contenido."""
    if not os.path.isdir(EXAMPLES_DIR):
        return []
    items = []
    for name in sorted(os.listdir(EXAMPLES_DIR)):
        if name.endswith(".py"):
            with open(os.path.join(EXAMPLES_DIR, name), encoding="utf-8") as f:
                items.append({"name": name, "code": f.read()})
    return items


# ---------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------

if __name__ == "__main__":
    import uvicorn

    print("=" * 60)
    print(" Simulador de Complejidad Computacional - Modo Web")
    print(" Abrir en el navegador: http://localhost:8000")
    print("=" * 60)
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
