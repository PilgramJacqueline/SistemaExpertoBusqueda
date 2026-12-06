# Sistema experto para seleccionar, ejecutar y comparar algoritmos de búsqueda y optimización

Proyecto integrador de **Fundamentos de Inteligencia Artificial**.

El sistema recibe un problema en JSON (grafo, árbol, laberinto o paisaje de optimización), detecta sus propiedades,
hace solo las preguntas necesarias, aplica reglas IF–THEN para recomendar algoritmos y diseñar experimentos,
ejecuta los algoritmos con trazas animadas y compara los resultados con una conclusión automática.

**Integrantes:** Jacqueline Pilgram Montes de Oca, Maximiliano Baranda Carvajal, Getsai Angulo Rojas.

## Instalación y ejecución (local)

Requiere Python 3.10 o superior.

```powershell
python -m pip install -r requirements.txt
python app.py
```

Se abre el navegador en `http://127.0.0.1:8000`. La interfaz funciona sin internet.
Para detener el servidor: `Ctrl + C` en la terminal.

**Pruebas automáticas (casos de aceptación de la sección 10):**

```powershell
python -m unittest discover -s tests -v
```

**Reproducir las evidencias sin abrir la interfaz** (se guardan en `documentacion/evidencias/`):

```powershell
python scripts/ejecutar_experimentos.py
```

**Demostración con un caso nuevo** (imprime la decisión de cada módulo; guion en `documentacion/demo/transcripcion.md`):

```powershell
python scripts/demo.py
```

## Flujo de la interfaz

1. **Carga:** arrastra o elige un `.json` (o un ejemplo de `ejemplos_json/`).
2. **Validación:** formato detectado, errores específicos, advertencias, hechos y vista previa.
3. **Preguntas dinámicas:** primero el objetivo; después los datos faltantes; al final los parámetros pertinentes.
4. **Inferencia:** reglas activadas (en orden de disparo), recomendación, técnicas descartadas y experimentos.
5. **Ejecución y trazas:** por algoritmo, animación paso a paso, tabla de iteraciones, orden de búsqueda,
   ruta o mejor solución, resumen y condición de terminación. Descargas en PNG, CSV y JSON.
6. **Comparación:** tabla, gráficas, condiciones, verificación de la hipótesis y conclusión automática.

El botón **Reiniciar proceso** borra todo para cargar otro archivo sin tocar el código.

## Estructura

```
app.py                      Servidor local FastAPI: API + interfaz web
interfaz/                   Interfaz web (HTML, CSS y JavaScript sin dependencias externas)
sistema_experto/
├── modelos.py              Estructuras de datos compartidas
├── carga.py                Módulo 1: carga de archivos JSON
├── validacion.py           Módulo 2: formatos 4.1–4.5, validación y hechos
├── preguntas.py            Módulo 3: preguntas dinámicas por etapas
├── inferencia.py           Módulo 4: base de conocimientos, reglas IF–THEN y experimentos
├── ejecucion.py            Módulo 5: ejecución con tiempo y memoria
├── comparacion.py          Módulo 6: métricas, condiciones y conclusión
├── visualizacion.py        Datos de dibujo para la interfaz
├── servicio.py             Coordina los seis módulos
└── algoritmos/             Un archivo por algoritmo
    ├── base.py             Interfaz común (Algoritmo, AlgoritmoBusqueda, AlgoritmoOptimizacion)
    ├── bfs.py  dfs.py  ucs.py  greedy.py  a_estrella.py
    ├── hill_climbing.py    Simple, con laterales y con reinicios aleatorios
    └── genetico.py         Algoritmo genético (opcional)
ejemplos_json/              Casos de prueba de la sección 10 (ver su README)
tests/test_sistema.py       Pruebas automáticas
scripts/ejecutar_experimentos.py
documentacion/              Reporte técnico, evidencias, figuras y generadores (ver su README)
```

## Documentación

La carpeta `documentacion/` contiene `Reporte.docx`, `Reporte.pdf`, las evidencias y las figuras del proyecto.
Para regenerarla:

```powershell
python scripts/ejecutar_experimentos.py
python documentacion/preparar_evidencias.py
python documentacion/generar_reporte.py
```

## Diseño (SOLID)

- **Responsabilidad única:** cada archivo de `sistema_experto/` implementa un solo módulo del manual; `app.py` solo expone la API.
- **Abierto/cerrado:** un algoritmo nuevo se agrega con un archivo en `algoritmos/` y una línea en `algoritmos/__init__.py`.
- **Sustitución de Liskov:** todos los algoritmos implementan `resolver(problema, configuracion)` y devuelven un `Resultado`.
- **Segregación de interfaces:** búsqueda (`ResultadoBusqueda`) y optimización (`ResultadoOptimizacion`) tienen sus propios campos.
- **Inversión de dependencias:** la interfaz solo conoce `servicio.py`; los módulos se comunican con las estructuras de `modelos.py`.

## Formatos JSON aceptados

| Sección | Ejemplo |
|---|---|
| 4.1 Sin costos | `{"A": ["B", "C"], "B": ["A"], "C": ["A"]}` |
| 4.2 Ponderado | `{"A": {"B": 2, "C": 4}, "B": {"A": 2}, "C": {"A": 4}}` |
| 4.3 Laberinto | `{"laberinto": [[0, 0, 1], [1, 0, 0]]}` |
| 4.4 Con heurística | `{"grafo": {"S": [["A", 2]], "A": []}, "heuristica": {"S": 2, "A": 0}}` |
| 4.5 Optimización | `{"tipo": "optimizacion", "dominio": {"min": 0, "max": 4, "paso": 1}, "valores_objetivo": [1, 3, 2, 5, 4]}` |

Campos opcionales en `ejemplos_json/README.md`.

## Decisiones de implementación

- **BFS:** cola FIFO; marca visitado al encolar; prueba la meta al extraer.
- **DFS:** pila LIFO; marca visitado al extraer (evita ciclos); explora primero el primer vecino declarado.
- **UCS:** cola de prioridad por g(n); sin costos explícitos usa costo 1 y lo informa.
- **Greedy:** prioridad por h(n); ignora g(n).
- **A\*:** prioridad por f(n) = g(n) + h(n); desempate por menor h(n); reabre nodos si encuentra un g menor.
- **Hill Climbing:** máximo ascenso (o descenso); evalúa f(x) por nodo, los números de las transiciones como
  evaluación local del movimiento (no como g(n)), h(n) en laberintos o los valores del paisaje. Variantes:
  simple, con laterales y con reinicios aleatorios (semilla fija).
- **Genético:** individuo = índice del dominio en binario; torneo de 2, cruce de un punto, mutación por bit y elitismo.
- **Heurística:** nunca se inventa en grafos generales; en laberintos se calcula Manhattan (4 movimientos) o Chebyshev (8).
