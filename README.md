<div align="center">
 
# 🕸️ Visualizador de grafos
 
**Dibuja una gráfica con el ratón y encuentra su camino euleriano o su ruta más corta.**
 
[![Publicar sitio](https://github.com/emiliano43230-wq/p-gina_visualizador_de_grafos.github.io/actions/workflows/publish.yml/badge.svg)](https://github.com/emiliano43230-wq/p-gina_visualizador_de_grafos.github.io/actions/workflows/publish.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Pygame](https://img.shields.io/badge/Pygame-interfaz-2e8b57)
![Quarto](https://img.shields.io/badge/Quarto-documentación-39729E)
 
### 📖 [Ver el sitio de documentación](https://emiliano43230-wq.github.io/p-gina_visualizador_de_grafos.github.io/)
 
<img src="img/captura_dibujo.png" alt="Ventana del programa con una gráfica de 15 vértices y el menú de opciones" width="560">
 
</div>
 
---
 
## ✨ ¿Qué hace?
 
Dibujas una gráfica sobre una ventana de 800×600 píxeles y el programa resuelve dos problemas clásicos de la teoría de gráficas:
 
| | Problema | Algoritmo |
|---|---|---|
| 🔁 | Recorrer **todas** las aristas exactamente una vez (camino o circuito euleriano) | Tipo **Fleury** |
| 📍 | Encontrar la **ruta más corta** entre dos vértices (el peso de cada arista es su longitud en píxeles) | **Dijkstra** |
 
El sitio de documentación explica la teoría, muestra diagramas generados con el propio código y describe cómo está hecha la implementación, incluidos sus errores conocidos.
 
---
 
## 🚀 Probarlo en 1 minuto
 
Necesitas **Python 3.10 o superior**.
 
```bash
pip install pygame
cd codigo
python main.py
```
 
### 🎮 Controles
 
| Acción | Qué pasa |
|---|---|
| **Clic izquierdo** en un espacio vacío | Crea un vértice y lo une con el vértice actual |
| **Clic izquierdo** sobre un vértice | Une el vértice actual con ese vértice |
| **Clic derecho** sobre un vértice | Lo convierte en el vértice actual |
| `ENTER` | Termina el dibujo (mínimo 2 vértices) y abre el menú |
| `1` | Busca el camino euleriano |
| `2` | Busca la ruta más corta: clic en dos vértices, o `R` para elegirlos al azar |
| `R` / `T` | Otra ruta / otro recorrido euleriano |
| `ENTER` tras un resultado | Empieza una gráfica nueva |
 
> 💡 **Para el camino euleriano**, la gráfica debe tener 0 o 2 vértices de grado impar. Si no, el programa te avisa en pantalla.
 
---
 
## 🗂️ ¿Qué hay en este repositorio?
 
```
📁 codigo/
   ├── main.py              ← interfaz con Pygame
   └── backend.py           ← gráfica y algoritmos (sin dependencias gráficas)
📁 teoria/                  ← páginas: grafos, Dijkstra y eulerianos
📁 implementacion/          ← páginas: arquitectura y notas técnicas
📁 scripts/
   ├── generar_diagramas.py       ← genera las figuras de img/
   └── verificar_limitaciones.py  ← reproduce los errores documentados
📁 img/                     ← diagramas y capturas
📄 index.qmd · _quarto.yml  ← página de inicio y configuración del sitio
📁 .github/workflows/       ← publicación automática en GitHub Pages
```
 
---
 
## 🌐 Ver el sitio en tu computadora
 
Necesitas [Quarto](https://quarto.org/docs/get-started/).
 
```bash
git clone https://github.com/emiliano43230-wq/p-gina_visualizador_de_grafos.github.io.git
cd p-gina_visualizador_de_grafos.github.io
pip install -r requirements.txt
python scripts/generar_diagramas.py
quarto preview
```
 
> Los enlaces «Relación con el código» usan el marcador `TU-USUARIO/proyecto-grafos`. GitHub Actions lo reemplaza solo al publicar; en local no.
 
---
 
## 🔄 Publicación automática
 
Cada `push` a `main` ejecuta `.github/workflows/publish.yml`:
 
1. Genera los diagramas.
2. Renderiza el sitio con Quarto.
3. Lo despliega en GitHub Pages.
 
Para que funcione, en **Settings → Pages → Source** debe estar seleccionado **GitHub Actions** y el repositorio debe ser **público**.
 
---
 
## 🖼️ Diagramas y capturas
 
- Los diagramas de `img/` se generan con `scripts/generar_diagramas.py`, sin aleatoriedad y a partir de `codigo/backend.py`.
- Las imágenes `captura_*.png` son capturas del programa. Las que dicen «Captura pendiente» son marcadores: se reemplazan subiendo una captura real con el mismo nombre.
 
---
 
## ⚠️ Nota
 
`codigo/backend.py` y `codigo/main.py` no se modifican desde el sitio. Los casos límite conocidos, como Dijkstra en gráficas disconexas, están descritos en la página **Notas técnicas y errores conocidos**.
 
