"""Ecuaciones diferenciales de primer orden: método de Runge-Kutta de cuarto orden (RK4)."""
import numpy as np


def rk4(f, x0, y0, h, xf, max_pasos=20000):
    """Resuelve y' = f(x, y), y(x0) = y0 hasta x = xf. El paso se ajusta a h = (xf − x0)/n con n entero.
    Devuelve (xs, ys, filas, h_usado); filas = (n, xₙ, yₙ, k1, k2, k3, k4)."""
    if h <= 0:
        raise ValueError("El paso h debe ser positivo.")
    if xf <= x0:
        raise ValueError("x final debe ser mayor que x₀.")
    n = max(1, int(np.ceil((xf - x0) / h - 1e-9)))
    if n > max_pasos:
        raise ValueError(f"Con h = {h:g} se necesitan {n} pasos (máximo {max_pasos}). Aumenta h.")
    h = (xf - x0) / n
    xs = x0 + h * np.arange(n + 1)
    ys = np.empty(n + 1)
    ys[0] = y0
    filas = []
    for i in range(n):
        x, y = xs[i], ys[i]
        k1 = f(x, y)
        k2 = f(x + h / 2, y + h * k1 / 2)
        k3 = f(x + h / 2, y + h * k2 / 2)
        k4 = f(x + h, y + h * k3)
        ys[i + 1] = y + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        filas.append((i, x, y, k1, k2, k3, k4))
        if not np.isfinite(ys[i + 1]):
            raise ValueError(f"La solución se vuelve infinita cerca de x = {xs[i + 1]:g}. "
                             "Prueba con un h menor o revisa f(x, y).")
    filas.append((n, xs[-1], ys[-1], np.nan, np.nan, np.nan, np.nan))
    return xs, ys, filas, h
