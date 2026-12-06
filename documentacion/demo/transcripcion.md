# Guion de demostración y defensa individual

Esta guía permite ejecutar un **caso nuevo** (no incluido en `ejemplos_json/`) y explicar en voz alta
las decisiones del motor, los algoritmos y los resultados. Cubre el criterio de demostración y dominio
individual de la rúbrica de software.

## Caso

`documentacion/demo/caso_demo.json` describe un grafo con costos y heurística:

- Nodos: `S`, `A`, `B`, `C`.
- Aristas: `S→A = 2`, `S→B = 5`, `A→C = 2`, `B→C = 1`.
- Heurística: `h(S)=4`, `h(A)=2`, `h(B)=1`, `h(C)=0`.
- Respuestas de la demostración: objetivo `menor_costo`, inicio `S`, meta `C`.

## Ejecución

```powershell
python scripts/demo.py
```

También se puede cargar el JSON en la interfaz (`python app.py`), responder `S` y `C` y elegir EXP3.

## Qué explicar en cada módulo

1. **Carga y validación.** El formato detectado es «lista de pares (vecino, costo) (4.4)». El validador
   comprueba que los costos son no negativos y que la heurística es completa y termina en 0.
2. **Preguntas dinámicas.** Solo se piden `meta`, `inicio` y `objetivo`; no se pregunta por heurística ni
   por modo de optimización porque el tipo de problema ya los determina.
3. **Inferencia.** Se activan las reglas `C1`, `C3`, `C5`, `C6`, `C8`, `C10` y `P4`. La regla `P4`
   recomienda A* porque el objetivo es menor costo, los costos son no negativos y `h` es admisible.
   El algoritmo genético se descarta con la regla `C10`: requiere el esquema 4.5.
   Cada regla muestra su fundamento y su referencia bibliográfica en pantalla.
4. **Experimento.** EXP3 contrasta A*, UCS y Greedy con la misma entrada. Hipótesis: A* iguala el costo
   de UCS expandiendo igual o menos nodos; Greedy puede ser más caro.
5. **Ejecución y trazas.** A* y UCS obtienen costo 4 con la ruta `S → A → C`; Greedy obtiene costo 6
   con `S → B → C` por seguir `h(B)=1` en lugar del costo acumulado. Cada resultado incluye una
   verificación explícita: traza registrada, condición de terminación, tiempo y memoria medidos,
   ruta válida, costo reproducible y pasos coherentes.
6. **Comparación.** La conclusión registra un empate entre A* y UCS (costo 4) y advierte que una sola
   instancia no permite generalizar sobre tiempo o memoria. No se declara un ganador universal.

## Puntos a destacar en la defensa

- La recomendación no es «ejecutar todos»: es una decisión explicable con reglas y referencias.
- La compatibilidad (qué se puede ejecutar) es distinta de la pertinencia (qué conviene ejecutar).
- Greedy ilustra por qué una heurística atractiva no garantiza el menor costo.
- La verificación por algoritmo hace comprobable cada resultado, no solo la tabla final.
