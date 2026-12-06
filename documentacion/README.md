# Documentación del proyecto

Contiene el reporte técnico y todas las evidencias generadas por la aplicación.

| Ruta | Contenido |
|---|---|
| `Reporte.docx`, `Reporte.pdf` | Reporte técnico (15–20 páginas de contenido, portada e índice aparte) |
| `evidencias.json` | Resultados de los 13 casos procesados e información para el reporte |
| `evidencias/` | Resultados y trazas CSV generados por `scripts/ejecutar_experimentos.py` |
| `figuras/` | Arquitectura, diagramas de algoritmos, rutas, laberinto, optimización e interfaz |
| `tablas/` | Tablas auxiliares en Markdown |
| `demo/` | Caso nuevo, guion de demostración y defensa individual |
| `contenido.py` | Texto del reporte, estructurado por secciones |
| `generar_reporte.py` | Renderiza `Reporte.docx` y `Reporte.pdf` |
| `preparar_evidencias.py` | Convierte las evidencias de la app en `evidencias.json` y genera las figuras |

## Regenerar desde cero

Desde la raíz del repositorio:

```powershell
python -m pip install -r requirements.txt
python scripts/ejecutar_experimentos.py
python documentacion/preparar_evidencias.py
python documentacion/generar_reporte.py
```

Después de regenerar, verifica con:

```powershell
python -m unittest discover -s tests -v
```

El generador respeta la guía de redacción: portada, índice, sangría en cada segundo párrafo,
fórmulas y términos en inglés en cursiva, tablas y figuras numeradas y hasta 20 páginas de contenido.
