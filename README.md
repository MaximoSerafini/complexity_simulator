# Simulador de Complejidad Computacional

Proyecto desarrollado para la materia **Modelos y Simulación**.

Esta herramienta analiza un archivo `.py` y estima de forma automática su
**complejidad computacional temporal y espacial** utilizando el árbol
sintáctico abstracto (`ast`) y un conjunto de reglas heurísticas.
Además genera una **gráfica comparativa** del crecimiento de distintas
complejidades y un **reporte de texto** exportable.

## ¿Qué hace?

- Recorre el código con `ast` (no por búsqueda de texto plano).
- Cuenta funciones, bucles `for`/`while`, `if`/`elif`/`else`, llamadas, etc.
- Detecta:
  - Bucles anidados y su profundidad máxima.
  - Recursividad directa (simple y múltiple).
  - Patrones tipo `n = n // 2` dentro de `while`.
  - Uso de listas, diccionarios, sets, tuplas y comprensiones.
  - Creación de estructuras anidadas (matrices).
- Estima la complejidad **Big O** temporal y espacial.
- Justifica la estimación en lenguaje claro.
- Sugiere mejoras de rendimiento.
- Genera `complexity_graph.png` (gráfica) y `reporte_complejidad.txt` (reporte).

## Instalación

Requisitos: **Python 3.9+**.

```bash
pip install -r requirements.txt
```

(Instala `matplotlib`, `fastapi`, `uvicorn` y `python-multipart`.)

## Cómo ejecutarlo

Desde la carpeta `complexity_simulator/`:

### Modo Web (recomendado, interfaz gráfica)

```bash
python app.py
```

Abrir en el navegador: **http://localhost:8000**

Features de la interfaz web:
- Editor de código con resaltado de sintaxis Python (CodeMirror).
- Drag & drop de archivos `.py` o subida con botón.
- Chips de ejemplos rápidos (los 5 incluidos).
- Tarjetas grandes con la complejidad temporal y espacial estimadas, coloreadas según severidad.
- Grilla de métricas (funciones, bucles, recursividad, etc.).
- Justificación y recomendaciones en lenguaje claro.
- Gráfica comparativa interactiva con Chart.js (tooltips por hover, escala logarítmica).
- Descarga del reporte `.txt` y de la gráfica `.png` (matplotlib).

### Modo CLI (sin interfaz)

```bash
# Analiza un archivo y termina.
python main.py examples/bucles_anidados.py

# Modo interactivo por consola.
python main.py
```

## Ejemplos incluidos

| Archivo                            | Complejidad esperada |
|------------------------------------|----------------------|
| `examples/calculadora.py`          | O(1)                 |
| `examples/busqueda_lineal.py`      | O(n)                 |
| `examples/logaritmica.py`          | O(log n)             |
| `examples/bucles_anidados.py`      | O(n²)                |
| `examples/fibonacci_recursivo.py`  | O(2^n)               |

## Estructura del proyecto

```
complexity_simulator/
├── app.py                      # Backend FastAPI (modo web)
├── main.py                     # Punto de entrada CLI + menú interactivo
├── analyzer.py                 # Recorrido AST y recolección de métricas
├── complexity_estimator.py     # Heurísticas para inferir Big O
├── graph_generator.py          # Gráfica comparativa con matplotlib
├── report_generator.py         # Reporte en consola y archivo .txt
├── requirements.txt            # Dependencias Python
├── static/                     # Frontend web
│   ├── index.html              #   - SPA principal (Tailwind CDN)
│   ├── styles.css              #   - estilos propios (editor, animaciones)
│   └── app.js                  #   - lógica: CodeMirror + Chart.js + fetch API
├── examples/                   # Archivos de prueba
└── README.md
```

## Endpoints HTTP

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/` | SPA principal |
| POST | `/api/analyze` | JSON `{code, filename}` → métricas + estimación |
| POST | `/api/analyze-file` | `multipart/form-data` con archivo `.py` |
| POST | `/api/report` | JSON → descarga `reporte_complejidad.txt` |
| POST | `/api/graph` | JSON → descarga `complexity_graph.png` (matplotlib) |
| GET | `/api/examples` | Lista los ejemplos disponibles con su código |

## Salida

Al ejecutar el simulador con un archivo, ocurren tres cosas:

1. Se imprime el **reporte completo en consola** con métricas, complejidad
   estimada, justificación y recomendaciones.
2. Se guarda `reporte_complejidad.txt` con el mismo contenido.
3. Se guarda `complexity_graph.png` con la curva detectada **resaltada**.

## Limitaciones

- Es un **analizador heurístico**, no un compilador profesional.
- No ejecuta el código, sólo lo inspecciona estáticamente.
- La detección de O(n log n) y O(n!) es **conservadora**: sólo se reporta
  cuando hay señales claras (uso de `sort`/`sorted`, o recursividad muy
  particular). En casos ambiguos se prefiere subestimar antes que
  arriesgar una clasificación errónea.
- No infiere el tamaño real de las entradas: asume que las variables que
  controlan bucles representan a `n`.
- No analiza llamadas a funciones de bibliotecas externas (por ejemplo,
  un `pandas.merge` se contabiliza como una llamada simple).

## ¿Qué significa Big O?

La notación **Big O** describe cómo crece el tiempo (o el espacio)
requerido por un algoritmo a medida que aumenta el tamaño de la entrada
`n`. Se concentra en el comportamiento asintótico: importa cómo escala,
no la constante exacta ni los términos de menor orden.

| Notación   | Significado intuitivo                                     |
|------------|-----------------------------------------------------------|
| O(1)       | Tiempo constante (no depende de n).                       |
| O(log n)   | Crece muy lento (búsqueda binaria, división por 2).       |
| O(n)       | Crece linealmente con la entrada.                         |
| O(n log n) | Típica de ordenamientos eficientes (mergesort, timsort).  |
| O(n²)      | Dos bucles anidados.                                      |
| O(n³)      | Tres bucles anidados.                                     |
| O(2^n)     | Recursividad múltiple (Fibonacci recursivo sin memoizar). |
| O(n!)      | Permutaciones (TSP por fuerza bruta).                     |

## Cómo interpretar la gráfica

`complexity_graph.png` muestra las curvas teóricas en escala simétrica
logarítmica (`symlog`). La curva correspondiente a la complejidad
estimada del archivo analizado aparece **resaltada con línea gruesa** y
marcada en la leyenda como "Complejidad estimada del código". Esto
permite comparar visualmente qué tan eficiente es el código analizado
frente a las distintas clases de complejidad.

## Ejemplo de uso completo

```bash
$ python main.py examples/fibonacci_recursivo.py

================================================================
REPORTE DE COMPLEJIDAD COMPUTACIONAL
Materia: Modelos y Simulación
================================================================
Archivo analizado : .../examples/fibonacci_recursivo.py

[ MÉTRICAS DEL CÓDIGO ]
  Funciones definidas       : 1
    └─ fibonacci
  Bucles for                : 1
  ...
  Recursividad detectada    : sí
    └─ funciones recursivas        : fibonacci
    └─ recursividad múltiple en    : fibonacci

[ COMPLEJIDAD ESTIMADA ]
  Tiempo  : O(2^n)
    → Se detectó recursividad múltiple en: fibonacci ...

[ RECOMENDACIONES ]
  • Aplicar memoización o programación dinámica ...

Gráfica generada en: .../complexity_graph.png
================================================================
```
