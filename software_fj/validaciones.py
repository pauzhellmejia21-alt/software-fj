"""Funciones de validación reutilizables por todos los módulos.

Rechazan booleanos, textos, NaN e infinitos, y comprueban rangos.
Así cada clase valida con una sola línea y el criterio es el mismo en todo el sistema.
"""

import math

from .excepciones import CalculoInconsistenteError, DatosInvalidosError


def validar_numero(valor, nombre, minimo=None, maximo=None,
                   minimo_incluido=True, maximo_incluido=True,
                   error=DatosInvalidosError):
    """Valida un número real y lo devuelve sin modificarlo.

    - Rechaza bool (en Python True es 1), textos y None.
    - Rechaza NaN e infinitos.
    - Comprueba el rango indicado (límites incluidos o excluidos).
    """
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise error(f"{nombre} debe ser un número (no texto ni booleano).")
    try:
        finito = math.isfinite(valor)
    except OverflowError:  # enteros gigantes que no caben en un float
        finito = False
    if not finito:
        raise error(f"{nombre} debe ser un número finito (no NaN ni infinito).")
    if minimo is not None and (valor < minimo or (valor == minimo and not minimo_incluido)):
        simbolo = ">=" if minimo_incluido else ">"
        raise error(f"{nombre} debe ser {simbolo} {minimo}.")
    if maximo is not None and (valor > maximo or (valor == maximo and not maximo_incluido)):
        simbolo = "<=" if maximo_incluido else "<"
        raise error(f"{nombre} debe ser {simbolo} {maximo}.")
    return valor


def validar_entero(valor, nombre, minimo=None):
    """Valida un entero real (bool y decimales no son enteros válidos)."""
    if isinstance(valor, bool) or not isinstance(valor, int):
        raise DatosInvalidosError(f"{nombre} debe ser un número entero (no booleano ni decimal).")
    if minimo is not None and valor < minimo:
        raise DatosInvalidosError(f"{nombre} debe ser un entero igual o mayor que {minimo}.")
    return valor


def validar_impuesto(impuesto):
    """El impuesto es una tasa entre 0 (0 %) y 1 (100 %)."""
    return validar_numero(impuesto, "El impuesto", 0, 1, error=CalculoInconsistenteError)


def validar_descuento(descuento):
    """El descuento es una tasa en [0, 1): un 100 % dejaría el costo en cero."""
    return validar_numero(descuento, "El descuento", 0, 1,
                          maximo_incluido=False, error=CalculoInconsistenteError)


def validar_costo(costo):
    """El costo debe ser positivo y finito antes de guardarse o cambiar un estado."""
    return validar_numero(costo, "El costo", 0, minimo_incluido=False,
                          error=CalculoInconsistenteError)
