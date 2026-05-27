"""
Analizador de código basado en AST.

Recorre el árbol sintáctico de un archivo Python y recolecta métricas
estructurales: funciones, bucles, condicionales, recursividad, estructuras
de datos, etc. NO ejecuta el código; sólo lo inspecciona estáticamente.
"""
import ast
from dataclasses import dataclass, field
from typing import Dict, List, Set


@dataclass
class CodeMetrics:
    """Contenedor de todas las métricas que recolectamos del código."""

    functions: int = 0
    function_names: List[str] = field(default_factory=list)
    for_loops: int = 0
    while_loops: int = 0
    if_statements: int = 0
    elif_branches: int = 0
    else_branches: int = 0
    function_calls: int = 0
    max_loop_depth: int = 0
    max_conditional_depth: int = 0
    has_recursion: bool = False
    recursive_functions: List[str] = field(default_factory=list)
    multi_recursive_functions: List[str] = field(default_factory=list)
    data_structures: Dict[str, int] = field(
        default_factory=lambda: {"list": 0, "dict": 0, "set": 0, "tuple": 0}
    )
    comprehensions: Dict[str, int] = field(
        default_factory=lambda: {"list": 0, "dict": 0, "set": 0, "generator": 0}
    )
    nested_data_creation: bool = False
    log_pattern_in_while: bool = False
    sort_calls: int = 0
    operations_in_loops: int = 0


class CodeAnalyzer:
    """
    Recorre el AST de un archivo Python y arma un objeto CodeMetrics que
    luego usará ComplexityEstimator para inferir la complejidad Big O.
    """

    def __init__(self, source: str) -> None:
        self.source = source
        # ast.parse construye el árbol sintáctico abstracto del archivo.
        self.tree = ast.parse(source)
        self.metrics = CodeMetrics()

    def analyze(self) -> CodeMetrics:
        # Primero recolectamos las funciones y detectamos recursividad,
        # porque necesitamos saber qué nombres son funciones definidas
        # por el usuario antes de inspeccionar las llamadas.
        self._collect_functions()
        # Luego recorremos el árbol llevando el control de la profundidad
        # de anidamiento de bucles y condicionales.
        self._walk(self.tree, loop_depth=0, cond_depth=0)
        return self.metrics

    # ------------------------------------------------------------------
    # Recolección de funciones y detección de recursividad
    # ------------------------------------------------------------------

    def _collect_functions(self) -> None:
        for node in ast.walk(self.tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                self.metrics.functions += 1
                self.metrics.function_names.append(node.name)
                self._check_recursion(node)

    def _check_recursion(self, func: ast.FunctionDef) -> None:
        """Marca una función como recursiva si se llama a sí misma."""
        self_calls = 0
        for sub in ast.walk(func):
            if isinstance(sub, ast.Call):
                if self._get_call_name(sub) == func.name:
                    self_calls += 1
        if self_calls >= 1:
            self.metrics.has_recursion = True
            self.metrics.recursive_functions.append(func.name)
        if self_calls >= 2:
            # Recursividad múltiple (p. ej. fib(n-1) + fib(n-2)).
            # Es el patrón típico que produce complejidad exponencial.
            self.metrics.multi_recursive_functions.append(func.name)

    @staticmethod
    def _get_call_name(node: ast.Call) -> str:
        """Devuelve el nombre invocado: foo() → 'foo', obj.foo() → 'foo'."""
        if isinstance(node.func, ast.Name):
            return node.func.id
        if isinstance(node.func, ast.Attribute):
            return node.func.attr
        return ""

    # ------------------------------------------------------------------
    # Recorrido con seguimiento de profundidad
    # ------------------------------------------------------------------

    def _walk(self, node, loop_depth: int, cond_depth: int) -> None:
        """
        Recorre el árbol nivel por nivel actualizando las métricas y
        propagando la profundidad de anidamiento correspondiente.
        """
        for child in ast.iter_child_nodes(node):
            new_loop_depth = loop_depth
            new_cond_depth = cond_depth

            # ---- Bucles ----
            if isinstance(child, ast.For):
                self.metrics.for_loops += 1
                new_loop_depth = loop_depth + 1
                self.metrics.max_loop_depth = max(
                    self.metrics.max_loop_depth, new_loop_depth
                )
                self._count_operations_in_loop(child)

            elif isinstance(child, ast.While):
                self.metrics.while_loops += 1
                new_loop_depth = loop_depth + 1
                self.metrics.max_loop_depth = max(
                    self.metrics.max_loop_depth, new_loop_depth
                )
                self._count_operations_in_loop(child)
                if self._is_log_pattern(child):
                    self.metrics.log_pattern_in_while = True

            # ---- Condicionales ----
            elif isinstance(child, ast.If):
                self.metrics.if_statements += 1
                new_cond_depth = cond_depth + 1
                self.metrics.max_conditional_depth = max(
                    self.metrics.max_conditional_depth, new_cond_depth
                )
                # En el AST, `elif` se representa como un If anidado dentro
                # de la rama `orelse` del If padre.
                if child.orelse:
                    if len(child.orelse) == 1 and isinstance(child.orelse[0], ast.If):
                        self.metrics.elif_branches += 1
                    else:
                        self.metrics.else_branches += 1

            # ---- Llamadas a funciones ----
            elif isinstance(child, ast.Call):
                self.metrics.function_calls += 1
                name = self._get_call_name(child)
                if name in ("sort", "sorted"):
                    self.metrics.sort_calls += 1

            # ---- Literales de estructuras de datos ----
            elif isinstance(child, ast.List):
                self.metrics.data_structures["list"] += 1
                if any(isinstance(e, (ast.List, ast.Tuple)) for e in child.elts):
                    self.metrics.nested_data_creation = True
            elif isinstance(child, ast.Dict):
                self.metrics.data_structures["dict"] += 1
            elif isinstance(child, ast.Set):
                self.metrics.data_structures["set"] += 1
            elif isinstance(child, ast.Tuple):
                self.metrics.data_structures["tuple"] += 1

            # ---- Comprensiones (cada generador equivale a un bucle) ----
            elif isinstance(child, ast.ListComp):
                self.metrics.comprehensions["list"] += 1
                new_loop_depth = loop_depth + len(child.generators)
                self.metrics.max_loop_depth = max(
                    self.metrics.max_loop_depth, new_loop_depth
                )
                if self._is_nested_comprehension(child):
                    self.metrics.nested_data_creation = True
            elif isinstance(child, ast.DictComp):
                self.metrics.comprehensions["dict"] += 1
                new_loop_depth = loop_depth + len(child.generators)
                self.metrics.max_loop_depth = max(
                    self.metrics.max_loop_depth, new_loop_depth
                )
            elif isinstance(child, ast.SetComp):
                self.metrics.comprehensions["set"] += 1
                new_loop_depth = loop_depth + len(child.generators)
                self.metrics.max_loop_depth = max(
                    self.metrics.max_loop_depth, new_loop_depth
                )
            elif isinstance(child, ast.GeneratorExp):
                self.metrics.comprehensions["generator"] += 1

            # ---- Asignaciones que crean matrices ----
            elif isinstance(child, (ast.Assign, ast.AnnAssign)):
                value = child.value
                if value is not None and self._creates_matrix(value):
                    self.metrics.nested_data_creation = True

            # Continuar bajando con la profundidad correspondiente.
            self._walk(child, new_loop_depth, new_cond_depth)

    # ------------------------------------------------------------------
    # Heurísticas auxiliares
    # ------------------------------------------------------------------

    def _count_operations_in_loop(self, loop_node) -> None:
        """Suma operaciones (BinOp, AugAssign, Compare) dentro del bucle."""
        for sub in ast.walk(loop_node):
            if isinstance(sub, (ast.BinOp, ast.AugAssign, ast.Compare)):
                self.metrics.operations_in_loops += 1

    def _is_log_pattern(self, while_node: ast.While) -> bool:
        """
        Detecta el patrón típico de O(log n) dentro de un while:
        una variable de la condición se divide sucesivamente
        (n = n // 2, n //= 2, n >>= 1, etc.).
        """
        condition_vars: Set[str] = set()
        for n in ast.walk(while_node.test):
            if isinstance(n, ast.Name):
                condition_vars.add(n.id)

        div_ops = (ast.FloorDiv, ast.Div, ast.RShift)

        for sub in ast.walk(while_node):
            # Caso n //= 2 o n >>= 1.
            if isinstance(sub, ast.AugAssign):
                if (
                    isinstance(sub.target, ast.Name)
                    and sub.target.id in condition_vars
                    and isinstance(sub.op, div_ops)
                ):
                    return True
            # Caso n = n // 2.
            elif isinstance(sub, ast.Assign):
                if (
                    len(sub.targets) == 1
                    and isinstance(sub.targets[0], ast.Name)
                    and sub.targets[0].id in condition_vars
                    and isinstance(sub.value, ast.BinOp)
                    and isinstance(sub.value.op, div_ops)
                ):
                    return True
        return False

    def _is_nested_comprehension(self, node: ast.ListComp) -> bool:
        """
        Detecta comprensiones que generan una matriz, por ejemplo:
        [[0] * n for _ in range(n)]   o   [[x for x in row] for row in m]
        """
        # Comprensión cuyo elemento es otra comprensión o lista.
        if isinstance(node.elt, (ast.ListComp, ast.List, ast.Tuple)):
            return True
        # Más de un generador en la misma comprensión.
        if len(node.generators) > 1:
            return True
        # Patrón [0] * n  o  n * [0]
        for sub in ast.walk(node.elt):
            if isinstance(sub, ast.BinOp) and isinstance(sub.op, ast.Mult):
                if isinstance(sub.left, (ast.List, ast.Tuple)) or isinstance(
                    sub.right, (ast.List, ast.Tuple)
                ):
                    return True
        return False

    def _creates_matrix(self, value) -> bool:
        """Devuelve True si el valor crea una estructura anidada (matriz)."""
        if isinstance(value, ast.ListComp) and self._is_nested_comprehension(value):
            return True
        if isinstance(value, ast.List):
            if any(isinstance(e, (ast.List, ast.Tuple)) for e in value.elts):
                return True
        return False
