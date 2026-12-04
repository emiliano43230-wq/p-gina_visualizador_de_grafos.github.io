#!/usr/bin/env python3
"""
Reproduce, SIN modificar el backend, los comportamientos descritos en
``implementacion/limitaciones.qmd``.

Uso (desde la raíz del repositorio):

    python scripts/verificar_limitaciones.py

Cada caso imprime el resultado real obtenido al llamar a ``codigo/backend.py``.
El script siempre termina con código 0: su objetivo es documentar, no fallar.
"""

import contextlib
import importlib.util
import io
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("backend_proyecto", RAIZ / "codigo" / "backend.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)


def silencio(funcion, *args):
    """Oculta los ``print`` de depuración del backend."""
    with contextlib.redirect_stdout(io.StringIO()):
        return funcion(*args)


def cargar(vertices, aristas):
    silencio(B.default_settings)
    for vid, coords in vertices.items():
        silencio(B.add_vertex, vid, coords)
    for arista in aristas:
        silencio(B.add_edge, arista)


def intentar(titulo, funcion):
    try:
        resultado = funcion()
        print(f"{titulo}\n    -> sin error: {resultado}")
    except Exception as exc:
        print(f"{titulo}\n    -> {type(exc).__name__}: {exc}")


def main():
    # Grafo disconexo: componentes {1, 2} y {3, 4}
    disconexo = ({1: (0, 0), 2: (10, 0), 3: (100, 100), 4: (110, 100)}, [(1, 2), (3, 4)])
    # Grafo conexo sencillo: 1 - 2 - 3
    conexo = ({1: (0, 0), 2: (10, 0), 3: (10, 10)}, [(1, 2), (2, 3)])

    print("== Dijkstra ==")
    cargar(*conexo)
    intentar("[control] conexo, dijkstra_algorithm(1, 3)", lambda: silencio(B.dijkstra_algorithm, 1, 3))
    cargar(*disconexo)
    intentar("[1] disconexo, destino inalcanzable: dijkstra_algorithm(1, 3)",
             lambda: silencio(B.dijkstra_algorithm, 1, 3))
    cargar(*disconexo)
    intentar("[2] disconexo, destino alcanzable: dijkstra_algorithm(1, 2)",
             lambda: silencio(B.dijkstra_algorithm, 1, 2))
    cargar(*conexo)
    intentar("[3] origen == destino: dijkstra_algorithm(1, 1)", lambda: silencio(B.dijkstra_algorithm, 1, 1))
    cargar({1: (0, 0), 2: (10, 0), 3: (50, 50)}, [(1, 2)])
    intentar("[4] vértice aislado como destino: dijkstra_algorithm(1, 3)",
             lambda: silencio(B.dijkstra_algorithm, 1, 3))

    print("\n== Euler ==")
    triangulos = (
        {1: (0, 0), 2: (10, 0), 3: (5, 8), 4: (100, 0), 5: (110, 0), 6: (105, 8)},
        [(1, 2), (2, 3), (3, 1), (4, 5), (5, 6), (6, 4)],
    )
    cargar(*triangulos)
    tipo, impares = silencio(B.is_eulerian)
    camino = silencio(B.find_eulerian_path, tipo, impares)
    print(f"[5] dos triángulos disjuntos: is_eulerian() -> {tipo}; "
          f"find_eulerian_path() recorre {len(camino)} de {len(B.edges)} aristas: {camino}")

    print("\n== Aristas ==")
    cargar({1: (0, 0)}, [(1, 1)])
    print(f"[6] add_edge((1, 1)) acepta un bucle: edges = {B.edges}")

    print("\n== Recursión ==")
    n = 1500
    cadena = ({i: (i, 0) for i in range(1, n + 1)}, [(i, i + 1) for i in range(1, n)])
    cargar(*cadena)
    intentar(f"[7] is_connected sobre una cadena de {n} vértices (límite de recursión: "
             f"{sys.getrecursionlimit()})", lambda: silencio(B.is_connected, B.edges, B.vertices))
    return 0


if __name__ == "__main__":
    sys.exit(main())
