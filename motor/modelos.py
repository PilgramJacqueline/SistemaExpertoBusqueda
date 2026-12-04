"""Estructuras de datos compartidas por los seis módulos del sistema."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Callable, Dict, List, Optional


@dataclass
class Hecho:
    """Hecho observado durante el análisis del problema (base de conocimientos)."""

    nombre: str
    valor: Any
    origen: str = "validación"

    def como_texto(self) -> str:
        return f"{self.nombre} = {self.valor}"


@dataclass
class Validacion:
    """Resultado del módulo 2: análisis y validación de la entrada."""

    valido: bool
    errores: List[str] = field(default_factory=list)
    advertencias: List[str] = field(default_factory=list)
    faltantes: List[str] = field(default_factory=list)
    hechos: Dict[str, Any] = field(default_factory=dict)
    tipo_problema: str = "grafo"
    datos: Dict[str, Any] = field(default_factory=dict)

    @property
    def listo_para_inferir(self) -> bool:
        """Solo se puede inferir si la estructura es válida; los faltantes se preguntan."""
        return self.valido

    def a_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class Pregunta:
    """Pregunta dinámica del módulo 3: solo se formula si falta información."""

    id: str
    texto: str
    opciones: List[str]
    recomendada: str
    campo: str
    explicacion: str = ""


@dataclass
class Traza:
    """Un paso registrado durante la ejecución de un algoritmo."""

    paso: int
    actual: str
    frontera: List[str] = field(default_factory=list)
    g: Optional[float] = None
    h: Optional[float] = None
    f: Optional[float] = None
    evaluacion: Optional[float] = None
    accion: str = ""

    def como_fila(self) -> Dict[str, Any]:
        return {
            "Paso": self.paso,
            "Nodo/estado": self.actual,
            "Frontera": ", ".join(self.frontera[:12]) + (" ..." if len(self.frontera) > 12 else ""),
            "g(n)": "" if self.g is None else round(self.g, 2),
            "h(n)": "" if self.h is None else round(self.h, 2),
            "f(n)": "" if self.f is None else round(self.f, 2),
            "Eval. local": "" if self.evaluacion is None else round(self.evaluacion, 2),
            "Acción": self.accion,
        }


@dataclass
class Resultado:
    """Salida uniforme de todos los algoritmos, con métricas y traza."""

    algoritmo: str
    exito: bool = False
    ruta: List[str] = field(default_factory=list)
    costo: float = 0.0
    pasos: int = 0
    expandidos: int = 0
    descubiertos: int = 0
    tiempo_ms: float = 0.0
    estado: str = "Sin ruta"
    traza: List[Traza] = field(default_factory=list)
    detalle: Dict[str, Any] = field(default_factory=dict)
    omitido: bool = False
    motivo_omision: str = ""

    @property
    def estado_tabla(self) -> str:
        if self.omitido:
            return "OMITIDO"
        return "Éxito" if self.exito else "Sin ruta"

    def fila(self) -> Dict[str, Any]:
        return {
            "Algoritmo": self.algoritmo,
            "Estado": self.estado_tabla,
            "Pasos": self.pasos,
            "Costo": round(self.costo, 2) if self.exito else "N/A",
            "Descubiertos": self.descubiertos,
            "Expandidos": self.expandidos,
            "Tiempo (ms)": round(self.tiempo_ms, 4),
            "Ruta": " -> ".join(self.ruta) if self.exito and self.ruta else self.estado,
            "Detalle": self.motivo_omision if self.omitido else self.estado,
        }

    def a_dict(self, con_traza: bool = True) -> Dict[str, Any]:
        data = asdict(self)
        if not con_traza:
            data.pop("traza", None)
        data["estado_tabla"] = self.estado_tabla
        return data


@dataclass
class Regla:
    """Regla de producción IF-THEN de la base de conocimientos."""

    id: str
    condicion: str
    accion: str
    fundamento: str
    referencia: str
    when: Callable[[Dict[str, Any]], bool] = field(default=lambda _: False, repr=False)
    activada: bool = False


@dataclass
class Experimento:
    """Experimento diseñado por el módulo 4."""

    id: str
    nombre: str
    objetivo: str
    algoritmos: List[str]
    criterio: str
    hipotesis: str
    justificacion: str


@dataclass
class Recomendacion:
    """Plan de ejecución propuesto por el motor de inferencia."""

    principal: str
    contrastes: List[str]
    criterio: str
    hipotesis: str
    justificacion: str
    reglas_activadas: List[Regla] = field(default_factory=list)
    experimentos: List[Experimento] = field(default_factory=list)
    datos_insuficientes: bool = False

    def a_dict(self) -> Dict[str, Any]:
        return {
            "principal": self.principal,
            "contrastes": self.contrastes,
            "criterio": self.criterio,
            "hipotesis": self.hipotesis,
            "justificacion": self.justificacion,
            "reglas_activadas": [
                {"id": r.id, "condicion": r.condicion, "accion": r.accion,
                 "fundamento": r.fundamento, "referencia": r.referencia}
                for r in self.reglas_activadas
            ],
            "experimentos": [asdict(e) for e in self.experimentos],
            "datos_insuficientes": self.datos_insuficientes,
        }
