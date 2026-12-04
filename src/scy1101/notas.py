"""Calificación en escala chilena 1,0-7,0 (apoyo docente).

- :func:`nota_desde_puntaje`: puntaje → nota con exigencia (por defecto 60 %).
- :func:`nota_desde_logros`: indicadores con nivel de logro (100/80/60/30/0 %) y peso.
- :func:`nota_final`: parciales EP1 30 %, EP2 30 %, EP3 40 % (= 60 % de la nota) + EFT 40 %.

Escala lineal por tramos:

.. math::

    N(p) = \\begin{cases}
        N_{\\min} + (N_a - N_{\\min})\\,\\dfrac{p}{e\\,P} & p < e\\,P \\\\[1ex]
        N_a + (N_{\\max} - N_a)\\,\\dfrac{p - e\\,P}{(1-e)\\,P} & p \\ge e\\,P
    \\end{cases}

con :math:`P` el puntaje máximo, :math:`e` la exigencia y :math:`N_a = 4{,}0` la nota de
aprobación.
"""

from __future__ import annotations

import math

NIVELES_LOGRO = (100, 80, 60, 30, 0)
PESOS_PARCIALES = {"ep1": 0.30, "ep2": 0.30, "ep3": 0.40}
PESO_PRESENTACION = 0.60
PESO_EFT = 0.40


def _redondear(nota: float) -> float:
    """Redondeo comercial a un decimal (3,95 → 4,0), no el de banquero de ``round``."""
    # El 1e-9 absorbe el error de punto flotante (3,95 se guarda como 3,94999…).
    return math.floor(nota * 10 + 0.5 + 1e-9) / 10


def nota_desde_puntaje(
    puntaje: float,
    maximo: float,
    exigencia: float = 0.60,
    nota_min: float = 1.0,
    nota_aprobacion: float = 4.0,
    nota_max: float = 7.0,
) -> float:
    """Convierte un puntaje en nota con la escala por tramos del módulo."""
    if maximo <= 0 or not 0 < exigencia < 1:
        raise ValueError("maximo debe ser positivo y exigencia estar en (0, 1)")
    if not 0 <= puntaje <= maximo:
        raise ValueError(f"puntaje fuera de rango: {puntaje} (máximo {maximo})")
    corte = exigencia * maximo
    if puntaje < corte:
        nota = nota_min + (nota_aprobacion - nota_min) * puntaje / corte
    else:
        nota = nota_aprobacion + (nota_max - nota_aprobacion) * (puntaje - corte) / (maximo - corte)
    return _redondear(nota)


def nota_desde_logros(logros: dict[str, int], pesos: dict[str, float], **escala) -> float:
    """Nota a partir de niveles de logro por indicador.

    Args:
        logros: ``{indicador: nivel}`` con nivel en :data:`NIVELES_LOGRO`.
        pesos: ``{indicador: peso}``; deben sumar 1 (se valida, por si la tabla trae errores).
    """
    if set(logros) != set(pesos):
        raise ValueError(f"Indicadores distintos: {sorted(set(logros) ^ set(pesos))}")
    if not math.isclose(sum(pesos.values()), 1.0, abs_tol=1e-9):
        raise ValueError(f"Los pesos suman {sum(pesos.values()):.3f}, no 1")
    invalidos = {k: v for k, v in logros.items() if v not in NIVELES_LOGRO}
    if invalidos:
        raise ValueError(f"Niveles de logro inválidos: {invalidos}")
    porcentaje = sum(logros[k] * pesos[k] for k in logros)
    return nota_desde_puntaje(porcentaje, 100.0, **escala)


def nota_final(ep1: float, ep2: float, ep3: float, eft: float) -> float:
    """Nota final del curso: 60 % parciales (30/30/40) + 40 % EFT."""
    notas = {"ep1": ep1, "ep2": ep2, "ep3": ep3}
    parciales = sum(notas[k] * peso for k, peso in PESOS_PARCIALES.items())
    return _redondear(parciales * PESO_PRESENTACION + eft * PESO_EFT)
