# Euler y Dijkstra con Pygame · sitio Quarto

Sitio de documentación (Quarto + GitHub Pages) de un proyecto en Python que dibuja gráficas con Pygame y calcula **caminos eulerianos** (tipo Fleury) y **rutas más cortas** (Dijkstra).

`codigo/backend.py` y `codigo/main.py` se incluyen **tal cual** para consulta; el sitio nunca los modifica.

## Estructura

```
proyecto-grafos/
├── .github/workflows/publish.yml   # genera diagramas, renderiza y despliega
├── _quarto.yml                     # configuración del sitio
├── styles.css
├── requirements.txt                # solo matplotlib (para los diagramas)
├── index.qmd
├── teoria/        grafos.qmd · dijkstra.qmd · euler.qmd
├── implementacion/ arquitectura.qmd · limitaciones.qmd
├── codigo/        backend.py · main.py
├── scripts/       generar_diagramas.py · verificar_limitaciones.py
└── img/                            # diagramas generados (reproducibles)
```

## Requisitos

- Python 3.10 o superior
- [Quarto](https://quarto.org/docs/get-started/) 1.4 o superior
- Para ejecutar el juego: `pip install pygame`

## Clonar y previsualizar

```bash
git clone https://github.com/TU-USUARIO/proyecto-grafos.git
cd proyecto-grafos
python -m venv .venv && source .venv/bin/activate   # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/generar_diagramas.py                 # regenera img/ (opcional: ya viene incluida)
quarto preview                                      # abre el sitio en el navegador
```

Los enlaces «Relación con el código» usan el marcador `TU-USUARIO/proyecto-grafos`. En GitHub Actions se reemplazan solos por tu repositorio. Para verlos bien en local:

```bash
grep -rl "TU-USUARIO/proyecto-grafos" --include="*.qmd" --include="_quarto.yml" . \
  | xargs sed -i "s#TU-USUARIO/proyecto-grafos#TU_USUARIO_REAL/NOMBRE_REPO#g"
```

## Reproducibilidad

- `scripts/generar_diagramas.py` usa posiciones fijas y ninguna aleatoriedad. Importa `codigo/backend.py`, obtiene de él las rutas y recorridos, y los valida con `assert` antes de dibujar.
- `scripts/verificar_limitaciones.py` reproduce los errores descritos en la página de notas técnicas.
- Las imágenes `captura_*.png` son **marcadores «Captura pendiente»**. Sustitúyelos por capturas reales con el mismo nombre.

## Ejecutar el juego

```bash
pip install pygame
cd codigo
python main.py
```

## Despliegue

1. En GitHub: **Settings → Pages → Build and deployment → Source: GitHub Actions**.
2. Haz `push` a `main`. El workflow publica el sitio en `https://TU-USUARIO.github.io/NOMBRE_REPO/`.
3. Cada nuevo `push` a `main` vuelve a desplegar.
