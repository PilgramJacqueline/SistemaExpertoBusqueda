# Sistema experto para selección, ejecución y comparación de algoritmos de búsqueda y optimización

Proyecto integrador de **Fundamentos de Inteligencia Artificial**. El sistema recibe problemas descritos en JSON,
detecta sus propiedades, aplica reglas IF–THEN para recomendar algoritmos, ejecuta experimentos con trazas y explica
la comparación según un criterio declarado por la persona usuaria.

**Integrantes:** Jacqueline Pilgram Montes de Oca, Maximiliano Baranda Carvajal, Getsai Angulo Rojas.

---

## Productos entregados

- Aplicación gráfica en Streamlit (`app.py`) con los seis módulos obligatorios.
- Motor simbólico con 10 reglas IF–THEN y encadenamiento hacia adelante (`motor/`).
- Siete algoritmos: BFS, DFS, UCS, Greedy, A*, Hill Climbing y algoritmo genético opcional.
- Ocho casos JSON de prueba en `casos/`.
- Reporte técnico en `reporte/Reporte.docx` y `reporte/Reporte.pdf`, generado con evidencia real.
- Script reproducible de experimentos y pruebas automáticas.

---

## Estructura

```
SistemaExpertoBusqueda/
├── app.py                       Interfaz Streamlit (módulos 1-6)
├── requirements.txt
├── motor/
│   ├── modelos.py               Estructuras: Validacion, Regla, Resultado, Traza, Recomendacion
│   ├── validacion.py            Módulo 2: clasificación, validación y hechos
│   ├── preguntas.py             Módulo 3: preguntas dinámicas
│   ├── base_conocimiento.py     Módulo 4: reglas IF-THEN e inferencia
│   ├── algoritmos.py            Módulo 5: algoritmos con trazas y métricas
│   ├── experimentos.py          Módulos 5-6: ejecución, comparación y conclusión
│   └── visualizacion.py         Figuras: arquitectura, grafos, laberintos y comparación
├── casos/                       Ocho archivos JSON de prueba
├── scripts/ejecutar_experimentos.py   Genera evidencias.json, tablas y figuras
├── reporte/
│   ├── contenido.py             Texto del reporte (alimentado por la evidencia)
│   ├── generar_reporte.py       Renderiza Reporte.docx y Reporte.pdf
│   ├── evidencias.json          Resultados reales de los ocho casos
│   ├── figuras/                 Figuras generadas
│   └── tablas/                  Tablas Markdown
└── tests/test_motor.py          Pruebas automáticas
```

---

## Instalación y ejecución

Requiere Python 3.10 o superior.

```powershell
python -m pip install -r requirements.txt
```

**Interfaz gráfica:**

```powershell
streamlit run app.py
```

Se abre `http://localhost:8501`. En la barra lateral se elige un caso o se sube un `.json`.
El flujo es: validar → responder preguntas → revisar reglas activadas → ejecutar experimentos → comparar.

**Reproducir toda la evidencia del reporte:**

```powershell
python scripts/ejecutar_experimentos.py
python reporte/generar_reporte.py
```

**Pruebas automáticas:**

```powershell
python -m unittest discover -s tests -v
```

---

## Los seis módulos

| Módulo | Entrada | Proceso | Salida |
|---|---|---|---|
| 1. Carga | Archivo `.json` | Componente visible de subida en Streamlit | JSON disponible |
| 2. Validación | JSON crudo | Clasifica estructura, dirección, costos, heurística, consistencia y errores | Hechos y advertencias |
| 3. Preguntas | Hechos y datos faltantes | Formula solo las preguntas necesarias | Respuestas estructuradas |
| 4. Inferencia | Hechos + criterio | Encadenamiento hacia adelante con reglas IF–THEN | Recomendación, hipótesis y experimentos |
| 5. Trazas | Plan de ejecución | Ejecuta los algoritmos y registra cada paso | Tablas de iteraciones y rutas |
| 6. Comparación | Métricas | Aplica el criterio declarado y redacta conclusión | Tabla comparativa y explicación |

### Reglas IF–THEN (resumen)

| ID | Condición | Acción |
|---|---|---|
| R1 | Faltan datos obligatorios | No ejecutar; solicitarlos |
| R2 | Costos negativos o nodos inexistentes | Rechazar la entrada |
| R3 | Objetivo inalcanzable | Reportar «Sin camino» y contrastar BFS/DFS/UCS |
| R4 | Heurística no admisible | Descartar Greedy/A* como garantes; usar UCS |
| R5 | Menor costo sin heurística | Usar UCS; contrastar BFS y DFS |
| R6 | Menor costo con heurística admisible | Usar A*; contrastar UCS y Greedy |
| R7 | Menos pasos con costos unitarios | Usar BFS; contrastar DFS |
| R8 | Laberinto con Manhattan | Usar A*; contrastar BFS y Greedy |
| R9 | Optimización local | Usar HC; contrastar con GA |
| R10 | Heurística y prioridad de rapidez | Usar Greedy; contrastar con A* |

### Casos de prueba

| Caso | Propiedad que evalúa |
|---|---|
| C1 | Grafo ponderado con heurística admisible |
| C2 | Heurística engañosa (no admisible) |
| C3 | Grafo ponderado sin heurística |
| C4 | Objetivo inalcanzable |
| C5 | Archivo defectuoso (dato faltante y costo negativo) |
| C6 | Laberinto con heurística Manhattan |
| C7 | Optimización local HC frente a GA |
| C8 | Árbol sin costos (formato de listas) |

---

## Formatos JSON admitidos

Grafo ponderado (documentación):

```json
{"inicio":"A","objetivo":"H","criterio":"menor_costo",
 "grafo":{"A":[{"destino":"B","costo":2}],"B":[{"destino":"H","costo":7}],"H":[]},
 "heuristica":{"A":7,"B":7,"H":0}}
```

Grafo simple (manual): `{"A": ["B", "C"], "B": ["A", "D"], ...}` → costo unitario por arista.

Laberinto: `{"tipo":"laberinto","matriz":["S0001","00001","1000M"]}` → se generan el grafo de 4 vecindades y la heurística de Manhattan.

Optimización: campos `evaluacion` por arista y bloque `genetico` con `semilla`, `poblacion` y `evaluaciones`.

---

## Publicar en GitHub

### Opción 1: tú creas el repo y me das acceso

1. Crea un repositorio vacío en <https://github.com/new> (sin README ni `.gitignore`, para evitar conflictos).
2. En GitHub: **Settings → Developer settings → Personal access tokens → Tokens (classic) → Generate new token**.
3. Marca solo el permiso **repo** y define una caducidad corta. Copia el token (solo se muestra una vez).
4. Pásame la URL del repo y el token. Yo ejecuto:

```powershell
git remote add origin https://TU_TOKEN@github.com/TU_USUARIO/TU_REPO.git
git add .
git commit -m "Proyecto integrador: sistema experto de búsqueda"
git push -u origin main
```

5. Después de subir, conviene borrar el token y, si quieres, fijar el remoto sin credenciales:

```powershell
git remote set-url origin https://github.com/TU_USUARIO/TU_REPO.git
```

> No compartas un token en un chat público ni lo guardes en un archivo del repositorio.

### Opción 2: GitHub CLI en tu máquina

```powershell
winget install --id GitHub.cli
gh auth login
gh repo create SistemaExpertoBusqueda --public --source=. --remote=origin --push
```

---

## Referencias principales

Russell & Norvig (2021), Hart et al. (1968), Dijkstra (1959), Moore (1959), Tarjan (1972),
Cormen et al. (2022), Doran & Michie (1966), Pearl (1984), Selman & Gomes (2006),
Holland (1992), Mitchell (1998), Goldberg (1989), Lee (1961), Newell & Simon (1976),
Buchanan & Shortliffe (1984), Brachman & Levesque (2004). La lista completa está en el reporte.
