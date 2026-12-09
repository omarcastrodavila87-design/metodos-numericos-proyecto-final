"""Derivación numérica por diferencias centrales (con fórmula unilateral de 3 puntos en los extremos)."""
import numpy as np


def _derivada_parabola(xa, ya, xb, yb, xc, yc, x0):
    """Derivada en x0 del polinomio de grado 2 que pasa por (xa,ya), (xb,yb) y (xc,yc)."""
    return (ya * (2 * x0 - xb - xc) / ((xa - xb) * (xa - xc))
            + yb * (2 * x0 - xa - xc) / ((xb - xa) * (xb - xc))
            + yc * (2 * x0 - xa - xb) / ((xc - xa) * (xc - xb)))


def paso_uniforme(x, tol=1e-6):
    """Devuelve (¿paso uniforme?, h medio)."""
    dx = np.diff(np.asarray(x, float))
    h = float(dx.mean())
    return bool(np.ptp(dx) <= tol * abs(h)), h


def derivada_central(x, y):
    """f'(xᵢ) en todos los puntos. Devuelve (derivada, tipo de fórmula por punto).
    Interior: diferencia central; con paso uniforme es (yᵢ₊₁ − yᵢ₋₁)/(2h) y con paso variable es la
    derivada del polinomio de grado 2 por los tres puntos vecinos. Extremos: fórmula unilateral de 3 puntos."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    n = len(x)
    if n < 3:
        raise ValueError("Se necesitan al menos 3 puntos para derivar.")
    if np.any(np.diff(x) <= 0):
        raise ValueError("x debe ser estrictamente creciente (sin valores repetidos).")
    d = np.empty(n)
    tipo = ["central"] * n
    for i in range(1, n - 1):
        d[i] = _derivada_parabola(x[i - 1], y[i - 1], x[i], y[i], x[i + 1], y[i + 1], x[i])
    d[0] = _derivada_parabola(x[0], y[0], x[1], y[1], x[2], y[2], x[0])
    d[-1] = _derivada_parabola(x[-3], y[-3], x[-2], y[-2], x[-1], y[-1], x[-1])
    tipo[0], tipo[-1] = "adelante (3 puntos)", "atrás (3 puntos)"
    return d, tipo
