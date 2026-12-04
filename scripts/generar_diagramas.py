#!/usr/bin/env python3
"""
Genera todos los diagramas del sitio en la carpeta ``img/``.

Uso (desde la raíz del repositorio):

    pip install -r requirements.txt
    python scripts/generar_diagramas.py

Reproducibilidad
----------------
* Las posiciones de todos los vértices están fijadas en este archivo.
* No se usa aleatoriedad (se fija ``random.seed`` por si algún día se agrega).
* Los resultados de Dijkstra y de Euler NO se dibujan "a mano": se obtienen
  ejecutando ``codigo/backend.py`` (sin modificarlo) y se validan con
  comprobaciones independientes (``assert``). Si el backend cambia y deja de
  cumplir lo que el sitio explica, el script falla en lugar de dibujar algo falso.
* Las capturas de pantalla NO se inventan: se generan marcadores de posición
  con la leyenda "Captura pendiente".
"""

import contextlib
import importlib.util
import io
import random
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # sin ventana: funciona en servidores y en CI
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Patch, Rectangle

SEED = 42
random.seed(SEED)

RAIZ = Path(__file__).resolve().parent.parent
IMG = RAIZ / "img"
IMG.mkdir(exist_ok=True)

# --- Paleta (distinguible también para daltonismo) ---------------------------
AZUL = "#2a6fdb"
AZUL_CLARO = "#dbe7fb"
ROJO = "#d1495b"
VERDE = "#2e8b57"
NARANJA = "#e08a1e"
NARANJA_CLARO = "#f8dcb0"
GRIS = "#6b7280"
GRIS_CLARO = "#eef0f3"
NEGRO = "#1f2430"
BLANCO = "#ffffff"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 11,
        "axes.titleweight": "bold",
        "axes.titlesize": 12,
        "savefig.dpi": 160,
        "savefig.facecolor": BLANCO,
    }
)

METADATOS = {"Software": "scripts/generar_diagramas.py"}  # sin versión de matplotlib


# =============================================================================
# Backend real del proyecto (se importa tal cual, sin modificarlo)
# =============================================================================
def cargar_backend():
    ruta = RAIZ / "codigo" / "backend.py"
    spec = importlib.util.spec_from_file_location("backend_proyecto", ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


B = cargar_backend()


def silencio(funcion, *args, **kwargs):
    """Ejecuta una función del backend ocultando sus ``print`` de depuración."""
    with contextlib.redirect_stdout(io.StringIO()):
        return funcion(*args, **kwargs)


def cargar_grafo(vertices, aristas):
    """Carga un grafo en el backend usando su misma API pública."""
    silencio(B.default_settings)
    for vid, coords in vertices.items():
        silencio(B.add_vertex, vid, coords)
    for arista in aristas:
        silencio(B.add_edge, arista)


def guardar(fig, nombre, dpi=None):
    ruta = IMG / nombre
    fig.savefig(ruta, dpi=dpi, metadata=METADATOS, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)
    print(f"  ✔ {ruta.relative_to(RAIZ)}")


# =============================================================================
# Utilidades de dibujo (coordenadas de pantalla de Pygame: y crece hacia abajo)
# =============================================================================
def lienzo(ax, pos, margen=55):
    xs = [p[0] for p in pos.values()]
    ys = [p[1] for p in pos.values()]
    ax.set_xlim(min(xs) - margen, max(xs) + margen)
    ax.set_ylim(max(ys) + margen, min(ys) - margen)  # eje y invertido, como en Pygame
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")


def dibujar_arista(ax, p, q, color=GRIS, ancho=2.0, z=1, estilo="-"):
    ax.plot(
        [p[0], q[0]], [p[1], q[1]],
        color=color, lw=ancho, zorder=z, linestyle=estilo, solid_capstyle="round",
    )


def dibujar_nodo(ax, p, etiqueta, relleno=AZUL_CLARO, borde=NEGRO, texto=NEGRO,
                 tam=620, ancho_borde=1.8):
    ax.scatter([p[0]], [p[1]], s=tam, c=relleno, edgecolors=borde,
               linewidths=ancho_borde, zorder=3)
    ax.text(p[0], p[1], str(etiqueta), ha="center", va="center", fontsize=11,
            fontweight="bold", color=texto, zorder=4)


def etiqueta_en_arista(ax, p, q, texto, t=0.5, color=NEGRO, tam=9, dy=0):
    x = p[0] + (q[0] - p[0]) * t
    y = p[1] + (q[1] - p[1]) * t + dy
    ax.text(x, y, texto, ha="center", va="center", fontsize=tam, color=color, zorder=2.5,
            bbox=dict(boxstyle="round,pad=0.15", fc=BLANCO, ec="none", alpha=0.95))


def etiqueta_grado(ax, p, pos, grado, distancia=34):
    """Escribe g=<grado> junto al vértice, alejándola del centro del grafo."""
    cx = sum(q[0] for q in pos.values()) / len(pos)
    cy = sum(q[1] for q in pos.values()) / len(pos)
    dx, dy = p[0] - cx, p[1] - cy
    largo = (dx ** 2 + dy ** 2) ** 0.5
    if largo < 1:  # vértice justo en el centro: la etiqueta va arriba
        dx, dy, largo = 0.0, -1.0, 1.0
    ax.text(p[0] + dx / largo * distancia, p[1] + dy / largo * distancia, f"g={grado}",
            fontsize=9, color=GRIS, ha="center", va="center")


def otro_extremo(arista, vertice):
    return arista[1] if arista[0] == vertice else arista[0]


# =============================================================================
# Grafos de ejemplo (posiciones fijas)
# =============================================================================
# "Sobre": 5 vértices, 8 aristas, exactamente 2 vértices de grado impar (3 y 4)
POS_SOBRE = {1: (80, 210), 2: (290, 210), 3: (290, 400), 4: (80, 400), 5: (185, 95)}
ARISTAS_SOBRE = [(1, 2), (2, 3), (3, 4), (4, 1), (1, 3), (2, 4), (1, 5), (2, 5)]

# "Corbatín": dos triángulos que comparten el vértice 3 (todos los grados pares)
POS_CORBATIN = {1: (60, 70), 2: (60, 290), 3: (210, 180), 4: (360, 70), 5: (360, 290)}
ARISTAS_CORBATIN = [(1, 2), (2, 3), (3, 1), (3, 4), (4, 5), (5, 3)]

# K4: los cuatro vértices con grado 3 (cuatro vértices impares)
POS_K4 = {1: (70, 70), 2: (290, 70), 3: (290, 290), 4: (70, 290)}
ARISTAS_K4 = [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]

# Grafo ponderado para Dijkstra (pesos = distancia euclidiana, como en el proyecto)
POS_DIJKSTRA = {
    1: (70, 300), 2: (210, 120), 3: (220, 470), 4: (400, 300),
    5: (480, 520), 6: (560, 110), 7: (740, 340),
}
ARISTAS_DIJKSTRA = [
    (1, 2), (1, 3), (2, 4), (3, 4), (3, 5), (4, 5),
    (4, 6), (2, 6), (5, 7), (6, 7), (4, 7),
]
INICIO_DIJKSTRA, FIN_DIJKSTRA = 1, 7


# =============================================================================
# 1) Representaciones de un grafo
# =============================================================================
def generar_representaciones():
    cargar_grafo(POS_SOBRE, ARISTAS_SOBRE)
    n = len(POS_SOBRE)
    matriz = [[0] * n for _ in range(n)]
    grados = {v: 0 for v in POS_SOBRE}
    for u, v in B.edges:
        matriz[u - 1][v - 1] = matriz[v - 1][u - 1] = 1
        grados[u] += 1
        grados[v] += 1
    # Lema del apretón de manos: suma de grados = 2|E|
    assert sum(grados.values()) == 2 * len(B.edges)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 5.2), gridspec_kw={"width_ratios": [1.15, 1]})

    for u, v in B.edges:
        dibujar_arista(ax1, POS_SOBRE[u], POS_SOBRE[v])
    for v, p in POS_SOBRE.items():
        impar = grados[v] % 2 == 1
        dibujar_nodo(ax1, p, v, relleno="#f7c9d0" if impar else AZUL_CLARO)
        etiqueta_grado(ax1, p, POS_SOBRE, grados[v])
    lienzo(ax1, POS_SOBRE)
    ax1.set_title("Grafo no dirigido (rosa = grado impar)")
    ax1.text(0.5, -0.04, f"edges = {B.edges}", transform=ax1.transAxes, ha="center",
             va="top", fontsize=8.5, family="monospace", color=NEGRO, wrap=True)

    ax2.matshow(matriz, cmap="Blues", vmin=0, vmax=1.7)
    for i in range(n):
        for j in range(n):
            ax2.text(j, i, matriz[i][j], ha="center", va="center", fontsize=12,
                     color=BLANCO if matriz[i][j] else GRIS)
    ax2.set_xticks(range(n), [str(v) for v in range(1, n + 1)])
    ax2.set_yticks(range(n), [str(v) for v in range(1, n + 1)])
    ax2.xaxis.set_ticks_position("top")
    ax2.set_title("Matriz de adyacencia (simétrica)", pad=26)
    ax2.tick_params(length=0)
    for lado in ax2.spines.values():
        lado.set_visible(False)

    fig.tight_layout()
    guardar(fig, "grafo_representaciones.png")


# =============================================================================
# 2) Dijkstra: traza independiente + comprobación contra el backend
# =============================================================================
def pesos_del_backend():
    cargar_grafo(POS_DIJKSTRA, ARISTAS_DIJKSTRA)
    return silencio(B.calculate_edges_weight)


def traza_dijkstra(inicio, vertices, aristas, pesos):
    """Réplica paso a paso del algoritmo para poder dibujar cada estado."""
    perm, temp, prev = {inicio: 0.0}, {}, {}
    actual = inicio
    estados = []
    while True:
        # Relajación de las aristas del vértice recién fijado
        for arista in aristas:
            if actual not in arista:
                continue
            w = otro_extremo(arista, actual)
            if w in perm:
                continue
            candidato = perm[actual] + pesos[arista]
            if w not in temp or candidato < temp[w]:
                temp[w] = candidato
                prev[w] = actual
        estados.append({"actual": actual, "perm": dict(perm), "temp": dict(temp), "prev": dict(prev)})
        if len(perm) == len(vertices):
            break
        actual = min(temp, key=temp.get)  # mismo criterio que closest_from_temporal
        perm[actual] = temp.pop(actual)
    return estados


def ruta_desde_prev(prev, inicio, fin):
    camino, v = [], fin
    while v != inicio:
        camino.append(frozenset((v, prev[v])))
        v = prev[v]
    return camino


def generar_dijkstra():
    pesos = pesos_del_backend()
    estados = traza_dijkstra(INICIO_DIJKSTRA, POS_DIJKSTRA, ARISTAS_DIJKSTRA, pesos)

    # --- Comprobación: la traza coincide con el backend real -----------------
    ruta_backend = silencio(B.dijkstra_algorithm, INICIO_DIJKSTRA, FIN_DIJKSTRA)
    final = estados[-1]
    assert {frozenset(a) for a in ruta_backend} == set(ruta_desde_prev(final["prev"], INICIO_DIJKSTRA, FIN_DIJKSTRA)), \
        "La traza de Dijkstra no coincide con backend.dijkstra_algorithm"

    # Estados a mostrar: inicio, 1.er paso, primera mejora de etiqueta temporal, final
    mejora = next(
        (i for i in range(1, len(estados))
         if any(estados[i]["temp"].get(w, float("inf")) < estados[i - 1]["temp"].get(w, float("inf"))
                for w in estados[i - 1]["temp"])),
        2,
    )
    indices = sorted({0, 1, mejora, len(estados) - 1})[:4]
    while len(indices) < 4:  # por si el grafo tuviera pocos pasos
        indices.append(indices[-1])

    fig, ejes = plt.subplots(2, 2, figsize=(11.5, 8.4))
    for ax, i in zip(ejes.flat, indices):
        e = estados[i]
        # Aristas del árbol de predecesores (tentativas = naranja, definitivas = azul)
        for w, u in e["prev"].items():
            definitiva = w in e["perm"]
            dibujar_arista(ax, POS_DIJKSTRA[u], POS_DIJKSTRA[w],
                           color=AZUL if definitiva else NARANJA,
                           ancho=3.4 if definitiva else 2.4,
                           estilo="-" if definitiva else (0, (4, 3)), z=2)
        for a, b in ARISTAS_DIJKSTRA:
            dibujar_arista(ax, POS_DIJKSTRA[a], POS_DIJKSTRA[b], color="#c9ced6", ancho=1.2, z=1)
        for v, p in POS_DIJKSTRA.items():
            if v in e["perm"]:
                dibujar_nodo(ax, p, v, relleno=AZUL, texto=BLANCO, tam=520,
                             borde=ROJO if v == e["actual"] else NEGRO,
                             ancho_borde=3.2 if v == e["actual"] else 1.6)
                ax.text(p[0], p[1] + 46, f"{e['perm'][v]:.1f}", ha="center", fontsize=9.5,
                        fontweight="bold", color=AZUL)
            elif v in e["temp"]:
                dibujar_nodo(ax, p, v, relleno=NARANJA_CLARO, tam=520)
                ax.text(p[0], p[1] + 46, f"{e['temp'][v]:.1f}", ha="center", fontsize=9.5,
                        style="italic", color="#a35f00")
            else:
                dibujar_nodo(ax, p, v, relleno=BLANCO, borde=GRIS, texto=GRIS, tam=520)
                ax.text(p[0], p[1] + 46, "∞", ha="center", fontsize=10, color=GRIS)
        lienzo(ax, POS_DIJKSTRA, margen=70)
        if i == 0:
            titulo = f"Inicio: se fija el vértice {INICIO_DIJKSTRA} (d = 0)"
        elif i == len(estados) - 1:
            titulo = "Final: todos los vértices son permanentes"
        else:
            titulo = f"Se fija el vértice {e['actual']} y se relajan sus vecinos"
        ax.set_title(titulo, fontsize=11)

    leyenda = [
        Patch(fc=AZUL, ec=NEGRO, label="Permanente (valor definitivo)"),
        Patch(fc=NARANJA_CLARO, ec=NEGRO, label="Temporal (mejor valor hasta ahora)"),
        Patch(fc=BLANCO, ec=GRIS, label="Aún no alcanzado (∞)"),
        Patch(fc=BLANCO, ec=ROJO, label="Vértice recién fijado"),
    ]
    fig.legend(handles=leyenda, loc="lower center", ncol=4, frameon=False, fontsize=10)
    fig.tight_layout(rect=(0, 0.045, 1, 1))
    guardar(fig, "dijkstra_pasos.png")

    # --- Ruta final con pesos de aristas -------------------------------------
    fig, ax = plt.subplots(figsize=(9.5, 6.4))
    en_ruta = {frozenset(a) for a in ruta_backend}
    for arista in ARISTAS_DIJKSTRA:
        p, q = POS_DIJKSTRA[arista[0]], POS_DIJKSTRA[arista[1]]
        usada = frozenset(arista) in en_ruta
        dibujar_arista(ax, p, q, color=AZUL if usada else "#b8bec9", ancho=5 if usada else 1.8)
        etiqueta_en_arista(ax, p, q, f"{pesos[arista]:.1f}", color=AZUL if usada else GRIS,
                           tam=9.5 if usada else 8.5)
    for v, p in POS_DIJKSTRA.items():
        if v == INICIO_DIJKSTRA:
            dibujar_nodo(ax, p, v, relleno=VERDE, texto=BLANCO, borde=NEGRO)
        elif v == FIN_DIJKSTRA:
            dibujar_nodo(ax, p, v, relleno=ROJO, texto=BLANCO, borde=NEGRO)
        else:
            dibujar_nodo(ax, p, v)
    lienzo(ax, POS_DIJKSTRA, margen=70)
    total = final["perm"][FIN_DIJKSTRA]
    ax.set_title(f"Ruta más corta {INICIO_DIJKSTRA} → {FIN_DIJKSTRA}: longitud {total:.1f} px")
    ax.text(0.5, -0.01, f"ruta = {ruta_backend}   (lista de aristas, de destino a origen)",
            transform=ax.transAxes, ha="center", va="top", fontsize=9, family="monospace")
    guardar(fig, "dijkstra_ruta.png")


# =============================================================================
# 3) Euler: clasificación y recorridos
# =============================================================================
NOMBRE_CLASE = {1: "circuito euleriano", 2: "camino euleriano", 0: "no euleriano"}


def clasificar(vertices, aristas):
    cargar_grafo(vertices, aristas)
    tipo, impares = silencio(B.is_eulerian)
    return tipo, impares, dict(B.degrees)


def generar_euler_clasificacion():
    casos = [
        ("Corbatín", POS_CORBATIN, ARISTAS_CORBATIN, 1),
        ("Sobre", POS_SOBRE, ARISTAS_SOBRE, 2),
        ("K4", POS_K4, ARISTAS_K4, 0),
    ]
    fig, ejes = plt.subplots(1, 3, figsize=(12.5, 4.6))
    for ax, (nombre, pos, aristas, esperado) in zip(ejes, casos):
        tipo, impares, grados = clasificar(pos, aristas)
        assert tipo == esperado, f"{nombre}: el backend devolvió {tipo}, se esperaba {esperado}"
        for u, v in aristas:
            dibujar_arista(ax, pos[u], pos[v])
        for v, p in pos.items():
            es_impar = grados[v] % 2 == 1
            dibujar_nodo(ax, p, v, relleno="#f7c9d0" if es_impar else AZUL_CLARO, tam=540)
            etiqueta_grado(ax, p, pos, grados[v])
        lienzo(ax, pos)
        n_impares = sum(g % 2 for g in grados.values())
        detalle = "todos los grados pares" if n_impares == 0 else f"{n_impares} grados impares"
        ax.set_title(f"{nombre}\n{NOMBRE_CLASE[tipo]} · {detalle}", fontsize=11)
    fig.tight_layout()
    guardar(fig, "euler_clasificacion.png")


def orientar(camino, inicio):
    """Convierte la lista de aristas del backend en pasos dirigidos y valida el recorrido."""
    actual, pasos = inicio, []
    for arista in camino:
        assert actual in arista, f"El recorrido no es continuo en {arista} (vértice actual {actual})"
        siguiente = otro_extremo(arista, actual)
        pasos.append((actual, siguiente))
        actual = siguiente
    return pasos, actual


def dibujar_recorrido(ax, pos, aristas, titulo):
    tipo, impares, _ = clasificar(pos, aristas)
    camino = silencio(B.find_eulerian_path, tipo, impares)
    inicio = B.edges[0][0] if tipo == 1 else impares[0]
    pasos, fin = orientar(camino, inicio)

    # Validaciones independientes del algoritmo
    assert len(camino) == len(aristas), "El recorrido no usa todas las aristas"
    assert len({frozenset(a) for a in camino}) == len(aristas), "Se repitió alguna arista"
    if tipo == 1:
        assert fin == inicio, "Un circuito debe terminar donde empezó"
    else:
        assert {inicio, fin} == set(impares), "Un camino debe unir los dos vértices impares"

    for u, v in aristas:
        dibujar_arista(ax, pos[u], pos[v], color="#d5d9e0", ancho=1.6)
    for k, (u, v) in enumerate(pasos, start=1):
        ax.annotate(
            "", xy=pos[v], xytext=pos[u],
            arrowprops=dict(arrowstyle="-|>", color=AZUL, lw=2.4, shrinkA=15, shrinkB=15,
                            mutation_scale=16),
            zorder=2,
        )
        p, q = pos[u], pos[v]
        t = 0.30 + 0.05 * (k % 3)  # desfase leve para que no se encimen en el cruce de diagonales
        ax.text(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, str(k), ha="center",
                va="center", fontsize=9, fontweight="bold", color=NEGRO, zorder=5,
                bbox=dict(boxstyle="circle,pad=0.22", fc=BLANCO, ec=AZUL, lw=1.4))
    for v, p in pos.items():
        if v == inicio:
            dibujar_nodo(ax, p, v, relleno=VERDE, texto=BLANCO, tam=540)
        elif tipo == 2 and v == fin:
            dibujar_nodo(ax, p, v, relleno=ROJO, texto=BLANCO, tam=540)
        else:
            dibujar_nodo(ax, p, v, tam=540)
    lienzo(ax, pos)
    ax.set_title(f"{titulo}\n" + " → ".join(str(x) for x in [inicio] + [b for _, b in pasos]),
                 fontsize=10.5)


def generar_euler_recorridos():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5.4))
    dibujar_recorrido(ax1, POS_CORBATIN, ARISTAS_CORBATIN, "Circuito euleriano (Corbatín)")
    dibujar_recorrido(ax2, POS_SOBRE, ARISTAS_SOBRE, "Camino euleriano (Sobre)")
    fig.tight_layout()
    guardar(fig, "euler_recorridos.png")


# =============================================================================
# 4) Arquitectura y máquina de estados de main.py
# =============================================================================
def caja(ax, cx, cy, ancho, alto, texto, relleno, borde=NEGRO, fs=10.5, negrita_primera=True):
    ax.add_patch(FancyBboxPatch((cx - ancho / 2, cy - alto / 2), ancho, alto,
                                boxstyle="round,pad=0.02,rounding_size=0.18",
                                fc=relleno, ec=borde, lw=1.6, zorder=2))
    lineas = texto.split("\n")
    n = len(lineas)
    for i, linea in enumerate(lineas):
        y = cy + (n - 1) / 2 * 0.34 - i * 0.34
        ax.text(cx, y, linea, ha="center", va="center", fontsize=fs, zorder=3,
                fontweight="bold" if (i == 0 and negrita_primera) else "normal", color=NEGRO)
    return {"cx": cx, "cy": cy, "w": ancho, "h": alto}


def punto_borde(c, hacia):
    """Punto del borde de la caja ``c`` en dirección al punto ``hacia``."""
    dx, dy = hacia[0] - c["cx"], hacia[1] - c["cy"]
    if dx == 0 and dy == 0:
        return c["cx"], c["cy"]
    escala = min((c["w"] / 2) / abs(dx) if dx else float("inf"),
                 (c["h"] / 2) / abs(dy) if dy else float("inf"))
    return c["cx"] + dx * escala, c["cy"] + dy * escala


def flecha_xy(ax, p, q, texto="", pos_texto=None, color=NEGRO, fs=9, estilo="-", ancho=1.8):
    """Flecha entre dos puntos explícitos, con etiqueta opcional en ``pos_texto``."""
    ax.annotate("", xy=q, xytext=p,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=ancho, shrinkA=0, shrinkB=0,
                                linestyle=estilo, mutation_scale=15), zorder=1)
    if texto:
        x, y = pos_texto if pos_texto else ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        ax.text(x, y, texto, ha="center", va="center", fontsize=fs, color=color, zorder=4,
                bbox=dict(boxstyle="round,pad=0.18", fc=BLANCO, ec="none", alpha=0.95))


def flecha_paralela(ax, a, b, desplaza, **kwargs):
    """Flecha de la caja ``a`` a la caja ``b`` desplazada en perpendicular (para ida y vuelta)."""
    ini = punto_borde(a, (b["cx"], b["cy"]))
    fin = punto_borde(b, (a["cx"], a["cy"]))
    dx, dy = fin[0] - ini[0], fin[1] - ini[1]
    largo = (dx ** 2 + dy ** 2) ** 0.5
    nx, ny = -dy / largo * desplaza, dx / largo * desplaza
    flecha_xy(ax, (ini[0] + nx, ini[1] + ny), (fin[0] + nx, fin[1] + ny), **kwargs)


def generar_arquitectura():
    fig, ax = plt.subplots(figsize=(10, 5.9))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 6.2)
    ax.axis("off")

    usuario = caja(ax, 3.2, 5.5, 2.8, 0.9, "Usuario\nratón y teclado", GRIS_CLARO)
    main = caja(ax, 3.2, 3.1, 3.6, 2.2, "main.py\nBucle de Pygame\neventos → estado → render", AZUL_CLARO)
    pantalla = caja(ax, 3.2, 0.7, 3.6, 0.9, "Ventana 800×600\nvértices, aristas, rutas", GRIS_CLARO)

    ax.add_patch(Rectangle((7.4, 0.35), 3.3, 5.5, fc="#e6f3ec", ec=VERDE, lw=1.6, zorder=0))
    ax.text(9.05, 5.55, "backend.py", ha="center", fontsize=11, fontweight="bold", color=NEGRO)
    caja(ax, 9.05, 4.5, 2.9, 0.9, "Estado del grafo\nvertices · edges · degrees", BLANCO, fs=9.2)
    caja(ax, 9.05, 3.1, 2.9, 0.9, "Dijkstra\ndijkstra_algorithm", BLANCO, fs=9.2)
    caja(ax, 9.05, 1.7, 2.9, 0.9, "Euler (tipo Fleury)\nis_eulerian · eulerian_circut", BLANCO, fs=8.6)

    flecha_xy(ax, (3.2, 5.05), (3.2, 4.2), "eventos", (4.05, 4.62))
    flecha_xy(ax, (3.2, 2.0), (3.2, 1.15), "dibuja", (3.95, 1.58))
    flecha_xy(ax, (5.0, 3.85), (7.6, 4.5), "add_vertex\nadd_edge", (6.3, 4.62), color=VERDE)
    flecha_xy(ax, (5.0, 3.1), (7.6, 3.1), "ruta más corta", (6.3, 3.4), color=VERDE)
    flecha_xy(ax, (5.0, 2.35), (7.6, 1.7), "camino\neuleriano", (6.3, 1.55), color=VERDE)
    ax.set_title("Arquitectura: main.py (interfaz) y backend.py (grafo y algoritmos)")
    guardar(fig, "arquitectura.png")


def generar_estados():
    fig, ax = plt.subplots(figsize=(12.5, 6.4))
    ax.set_xlim(0, 15)
    ax.set_ylim(0, 8)
    ax.axis("off")

    D = caja(ax, 1.7, 4.0, 2.4, 1.0, "Dibujo\ndrawing", AZUL_CLARO)
    M = caja(ax, 6.0, 4.0, 2.4, 1.0, "Menú\nmenu", AZUL_CLARO)
    N = caja(ax, 6.0, 7.0, 3.0, 1.0, "No euleriana\nno_euleriana", "#f7c9d0")
    E = caja(ax, 10.0, 6.0, 2.6, 1.0, "Euleriano\neuleriano", AZUL_CLARO)
    P = caja(ax, 10.0, 2.0, 2.6, 1.0, "Pesos\npesos", AZUL_CLARO)
    R = caja(ax, 13.3, 4.0, 2.4, 1.0, "Reiniciar\nreiniciar", NARANJA_CLARO)

    # Transiciones principales
    flecha_xy(ax, (2.9, 4.0), (4.8, 4.0), "ENTER\n(≥ 2 vértices)", (3.85, 4.62))
    flecha_xy(ax, (6.6, 4.5), (8.7, 5.65), "1\n(euleriana)", (8.15, 4.8))
    flecha_xy(ax, (6.0, 4.5), (6.0, 6.5), "1\n(> 2 impares)", (4.95, 5.5))
    flecha_xy(ax, (6.0, 3.5), (8.7, 2.35), "2", (7.0, 2.65))
    # "No euleriana" -> Dibujo (con codo)
    ax.plot([4.5, 1.7], [7.0, 7.0], color=NEGRO, lw=1.8, zorder=1)
    flecha_xy(ax, (1.7, 7.0), (1.7, 4.5))
    ax.text(3.1, 7.32, "ENTER", ha="center", fontsize=9, color=NEGRO)

    # Hacia "Reiniciar" (negro) y regreso (gris), en paralelo
    flecha_paralela(ax, E, R, 0.17, texto="fin de la\nanimación", pos_texto=(12.7, 5.65))
    flecha_paralela(ax, R, E, 0.17, texto="T", pos_texto=(10.95, 4.55), color=GRIS)
    flecha_paralela(ax, P, R, -0.17, texto="2 clics\no R", pos_texto=(12.75, 2.4))
    flecha_paralela(ax, R, P, -0.17, texto="R", pos_texto=(10.95, 3.45), color=GRIS)

    # Reiniciar -> Dibujo (ENTER), por debajo de todo
    ax.plot([13.3, 13.3, 1.7], [3.5, 0.7, 0.7], color=GRIS, lw=1.7, linestyle=(0, (5, 4)), zorder=0)
    flecha_xy(ax, (1.7, 0.7), (1.7, 3.5), color=GRIS, estilo=(0, (5, 4)), ancho=1.7)
    ax.text(7.5, 0.7, "ENTER (reinicia la gráfica)", ha="center", va="center", fontsize=9,
            color=GRIS, bbox=dict(boxstyle="round,pad=0.2", fc=BLANCO, ec="none"))
    ax.set_title("Modos de main.py (banderas booleanas) y teclas que los cambian")
    guardar(fig, "maquina_estados.png")


# =============================================================================
# 5) Grafo disconexo (para la página de limitaciones)
# =============================================================================
def resultado_de(funcion):
    try:
        silencio(funcion)
        return "sin error"
    except Exception as exc:  # se documenta el tipo de excepción real
        return type(exc).__name__


def generar_disconexo():
    pos = {1: (60, 170), 2: (200, 70), 3: (340, 200), 4: (480, 100)}
    aristas = [(1, 2), (3, 4)]
    cargar_grafo(pos, aristas)
    r13 = resultado_de(lambda: B.dijkstra_algorithm(1, 3))
    cargar_grafo(pos, aristas)
    r12 = resultado_de(lambda: B.dijkstra_algorithm(1, 2))

    fig, ax = plt.subplots(figsize=(9, 4.4))
    for u, v in aristas:
        dibujar_arista(ax, pos[u], pos[v], color=GRIS, ancho=2.6)
    ax.plot([200, 340], [70, 200], color=ROJO, lw=2, linestyle=(0, (4, 4)), zorder=1)
    ax.text(270, 125, "sin arista", color=ROJO, fontsize=9.5, ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.2", fc=BLANCO, ec="none"))
    for v, p in pos.items():
        dibujar_nodo(ax, p, v)
    lienzo(ax, pos, margen=60)
    ax.set_title("Grafo disconexo: componentes {1, 2} y {3, 4}")
    ax.text(0.5, -0.02,
            f"dijkstra_algorithm(1, 3) → {r13}\ndijkstra_algorithm(1, 2) → {r12}   (¡aunque 2 sí es alcanzable!)",
            transform=ax.transAxes, ha="center", va="top", fontsize=9.5, family="monospace")
    guardar(fig, "grafo_disconexo.png")


# =============================================================================
# 6) Marcadores de posición para capturas de pantalla (NO son capturas reales)
# =============================================================================
def marcador(nombre, descripcion):
    if (IMG / nombre).exists():  # no pisar una captura real que ya se haya colocado
        print(f"  = img/{nombre} ya existe: se conserva")
        return
    fig = plt.figure(figsize=(8, 6))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, 800)
    ax.set_ylim(600, 0)
    ax.axis("off")
    ax.add_patch(Rectangle((6, 6), 788, 588, fc=GRIS_CLARO, ec=GRIS, lw=2, ls=(0, (6, 4))))
    ax.text(400, 270, "Captura pendiente", ha="center", va="center", fontsize=26,
            fontweight="bold", color=GRIS)
    ax.text(400, 330, descripcion, ha="center", va="center", fontsize=13, color=GRIS)
    ax.text(400, 372, "Sustituir por una captura real de la ventana de main.py (800×600)",
            ha="center", va="center", fontsize=10, color=GRIS, style="italic")
    fig.savefig(IMG / nombre, dpi=100, metadata=METADATOS)
    plt.close(fig)
    print(f"  ✔ img/{nombre}")


def generar_marcadores():
    marcador("captura_dibujo.png", "Modo dibujo: vértices rojos y aristas negras")
    marcador("captura_dijkstra.png", "Modo pesos: ruta más corta en azul oscuro")
    marcador("captura_euler.png", "Modo euleriano: aristas pintadas una por una")


# =============================================================================
def main():
    print(f"Generando diagramas en {IMG.relative_to(RAIZ)}/ ...")
    generar_representaciones()
    generar_dijkstra()
    generar_euler_clasificacion()
    generar_euler_recorridos()
    generar_arquitectura()
    generar_estados()
    generar_disconexo()
    generar_marcadores()
    print("Listo.")


if __name__ == "__main__":
    sys.exit(main())
