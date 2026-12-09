"""Integración numérica: regla compuesta de Simpson 1/3."""
import numpy as np


def simpson13(x, y):
    """Simpson 1/3 compuesto sobre datos tabulados. Exige paso uniforme y un número par de subintervalos.
    Devuelve (integral, info) con info = {n, h, x, y, coef}."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    n = len(x) - 1
    if n < 2 or n % 2:
        raise ValueError(f"Simpson 1/3 necesita un número par de subintervalos (mínimo 2) y aquí hay {max(n, 0)}. "
                         "Ajusta el intervalo para que contenga un número impar de puntos (3, 5, 7, …).")
    dx = np.diff(x)
    if np.any(dx <= 0):
        raise ValueError("x debe ser estrictamente creciente (sin valores repetidos).")
    if np.ptp(dx) > 1e-6 * abs(dx.mean()):
        raise ValueError("Simpson 1/3 requiere puntos equiespaciados y en este intervalo el paso no es uniforme.")
    h = float(dx.mean())
    coef = np.ones(n + 1)
    coef[1:-1:2], coef[2:-1:2] = 4, 2
    I = h / 3 * float(np.dot(coef, y))
    return I, {"n": n, "h": h, "x": x, "y": y, "coef": coef}


def simpson13_funcion(f, a, b, n):
    """Simpson 1/3 compuesto para una función f en [a, b] con n subintervalos (n par)."""
    if not b > a:
        raise ValueError("Se necesita b > a.")
    if n < 2 or n % 2:
        raise ValueError("n debe ser par y al menos 2.")
    x = np.linspace(a, b, n + 1)
    return simpson13(x, f(x))
