"""Estructuras de datos compartidas por los seis módulos del sistema experto.

Cada módulo recibe y devuelve estos objetos, de modo que ninguno depende de
cómo está implementado otro (principio de inversión de dependencias).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple

# Tipos de problema que el sistema reconoce.
TIPO_GRAFO = "grafo"
TIPO_LABERINTO = "laberinto"
TIPO_OPTIMIZACION = "optimizacion"

# Familias de algoritmos (grupos de evaluación del módulo 6).
FAMILIA_BUSQUEDA = "busqueda"
FAMILIA_OPTIMIZACION = "optimizacion"

Arista = Tuple[str, float]
Adyacencia = Dict[str, List[Arista]]


# --------------------------------------------------------------------------- Módulo 1
@dataclass
class ArchivoCargado:
    """Resultado del módulo 1: archivo recibido desde la interfaz."""

    nombre: str
    texto: str
    contenido: Optional[Any] = None
    error: Optional[str] = None

    @property
    def es_valido(self) -> bool:
        """Indica si el archivo se pudo leer como JSON."""
        return self.error is None


# --------------------------------------------------------------------------- Módulo 2
@dataclass
class Problema:
    """Representación interna única de cualquier entrada aceptada.

    Los grafos, árboles y laberintos se guardan como lista de adyacencia
    ``{nodo: [(vecino, costo), ...]}``. El paisaje discreto del algoritmo
    genético se guarda en ``dominio`` y ``valores_objetivo``.
    """

    tipo: str
    formato: str
    nombre: str = "Problema sin nombre"
    adyacencia: Adyacencia = field(default_factory=dict)
    costos_explicitos: bool = False
    heuristica: Dict[str, float] = field(default_factory=dict)
    evaluacion_nodos: Dict[str, float] = field(default_factory=dict)
    inicio: Optional[str] = None
    objetivo: Optional[str] = None
    dirigido: Optional[bool] = None
    # Laberinto
    matriz: List[List[int]] = field(default_factory=list)
    movimientos: int = 4
    costo_movimiento: float = 1.0
    # Optimización (paisaje discreto)
    dominio: Dict[str, float] = field(default_factory=dict)
    valores_objetivo: List[float] = field(default_factory=list)

    @property
    def nodos(self) -> List[str]:
        """Nodos del grafo en el orden en que fueron declarados."""
        return list(self.adyacencia)

    def vecinos(self, nodo: str) -> List[Arista]:
        """Vecinos de un nodo en el orden declarado, con su costo."""
        return self.adyacencia.get(nodo, [])

    def costo_arista(self, origen: str, destino: str) -> Optional[float]:
        """Costo de la arista origen→destino o ``None`` si no existe."""
        for vecino, costo in self.vecinos(origen):
            if vecino == destino:
                return costo
        return None

    def costo_ruta(self, ruta: List[str]) -> float:
        """Suma de los costos de las aristas de una ruta."""
        total = 0.0
        for origen, destino in zip(ruta, ruta[1:]):
            costo = self.costo_arista(origen, destino)
            total += costo if costo is not None else float("inf")
        return total


@dataclass
class Validacion:
    """Resultado del módulo 2: hechos detectados, errores y advertencias."""

    valido: bool
    problema: Optional[Problema] = None
    errores: List[str] = field(default_factory=list)
    advertencias: List[str] = field(default_factory=list)
    hechos: Dict[str, Any] = field(default_factory=dict)


# --------------------------------------------------------------------------- Módulo 3
@dataclass
class Pregunta:
    """Pregunta dinámica del módulo 3.

    ``control`` indica a la interfaz qué componente usar: ``opcion``,
    ``entero``, ``decimal``, ``coordenada`` o ``json``.
    """

    id: str
    texto: str
    control: str
    motivo: str
    categoria: str
    opciones: List[str] = field(default_factory=list)
    etiquetas: Dict[str, str] = field(default_factory=dict)
    valor_sugerido: Any = None
    minimo: Optional[float] = None
    maximo: Optional[float] = None
    requerida: bool = True
    etapa: int = 1


@dataclass
class Configuracion:
    """Respuestas del usuario ya interpretadas (salida del módulo 3)."""

    meta: Optional[str] = None
    modo_optimizacion: str = "maximizar"
    max_laterales: int = 0
    reinicios: int = 0
    max_iteraciones: int = 100
    fuente_evaluacion: Optional[str] = None
    poblacion: int = 10
    generaciones: int = 30
    prob_cruce: float = 0.8
    prob_mutacion: float = 0.1
    semilla: int = 42
    respuestas: Dict[str, Any] = field(default_factory=dict)


# --------------------------------------------------------------------------- Módulo 4
@dataclass
class Regla:
    """Regla de producción IF–THEN de la base de conocimientos."""

    id: str
    tipo: str  # compatibilidad, pertinencia o experimento
    si: str
    entonces: str
    cuando: Callable[["MemoriaTrabajo"], bool] = field(repr=False)
    accion: Callable[["MemoriaTrabajo"], None] = field(repr=False)
    fundamento: str = ""
    referencia: str = ""


@dataclass
class Experimento:
    """Experimento con los seis elementos que exige el manual (sección 7)."""

    id: str
    nombre: str
    pregunta: str
    hipotesis: str
    algoritmos: List[str]
    alternativas: List[str]
    metricas: List[str]
    condiciones: str
    criterio: str
    familia: str
    justificacion: str
    reglas: List[str] = field(default_factory=list)
    descartados: Dict[str, str] = field(default_factory=dict)
    datos_requeridos: List[str] = field(default_factory=list)


@dataclass
class MemoriaTrabajo:
    """Memoria de trabajo del motor de inferencia (hechos + conclusiones)."""

    hechos: Dict[str, Any]
    compatibles: Dict[str, str] = field(default_factory=dict)
    incompatibles: Dict[str, str] = field(default_factory=dict)
    recomendados: List[str] = field(default_factory=list)
    contrastes: List[str] = field(default_factory=list)
    justificaciones: List[str] = field(default_factory=list)
    solicitudes: List[str] = field(default_factory=list)
    experimentos: List[Experimento] = field(default_factory=list)
    reglas_activadas: List[str] = field(default_factory=list)


@dataclass
class PlanEjecucion:
    """Salida del módulo 4: recomendación justificada y experimentos."""

    recomendados: List[str]
    contrastes: List[str]
    compatibles: Dict[str, str]
    incompatibles: Dict[str, str]
    justificaciones: List[str]
    solicitudes: List[str]
    experimentos: List[Experimento]
    reglas_activadas: List[Regla]
    experimento_sugerido: Optional[str] = None


# --------------------------------------------------------------------------- Módulo 5
@dataclass
class Resultado:
    """Evidencias comunes de cualquier algoritmo (manual 8.3)."""

    algoritmo: str
    familia: str
    exito: bool = False
    condicion_terminacion: str = ""
    columnas_traza: List[str] = field(default_factory=list)
    traza: List[Dict[str, Any]] = field(default_factory=list)
    iteraciones: int = 0
    tiempo_ms: float = 0.0
    memoria_kb: float = 0.0
    parametros: Dict[str, Any] = field(default_factory=dict)
    notas: List[str] = field(default_factory=list)
    animacion: List[Dict[str, Any]] = field(default_factory=list)
    verificacion: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ResultadoBusqueda(Resultado):
    """Resultado de BFS, DFS, UCS, Greedy y A*."""

    ruta: List[str] = field(default_factory=list)
    orden_busqueda: List[str] = field(default_factory=list)
    criterio_orden: str = "nodos expandidos"
    costo_total: Optional[float] = None
    nodos_expandidos: int = 0
    garantia: str = "Sin garantía de optimalidad"

    @property
    def longitud(self) -> Optional[int]:
        """Número de aristas de la ruta encontrada."""
        return len(self.ruta) - 1 if self.exito else None


@dataclass
class ResultadoOptimizacion(Resultado):
    """Resultado de Hill Climbing y del algoritmo genético."""

    mejor_solucion: Any = None
    mejor_valor: Optional[float] = None
    recorrido: List[str] = field(default_factory=list)
    estados_evaluados: List[str] = field(default_factory=list)
    evaluaciones: int = 0
    reinicios: int = 0
    convergencia: List[float] = field(default_factory=list)
    optimo_global: Optional[float] = None


# --------------------------------------------------------------------------- Módulo 6
@dataclass
class Comparacion:
    """Salida del módulo 6."""

    familia: str
    criterio: str
    filas: List[Dict[str, Any]]
    condiciones: List[str]
    limitaciones: List[str]
    favorecidos: List[str]
    conclusion: Dict[str, str]
    hipotesis: str
    hipotesis_cumplida: Optional[bool]
    verificacion_hipotesis: str
    comparable: bool = True
    graficas: Dict[str, Dict[str, Any]] = field(default_factory=dict)
