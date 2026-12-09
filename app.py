"""SignalLab Numérico — Métodos Numéricos, FIEE-UNMSM (2026).
Módulos: Interpolación, Raíces, Derivación, Integración (Simpson 1/3) y EDO (Runge-Kutta 4)."""
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

st.set_page_config(page_title="SignalLab Numérico · FIEE-UNMSM", page_icon="⚡", layout="wide")

import estilo
import resolucion as rs
from interpolacion import lagrange, newton, spline_cubico, diferencias_divididas
from raices import (biseccion, newton_raphson, secante, raices_en_tabla,
                    compilar_funcion, compilar_expresion)
from derivacion import derivada_central
from integracion import simpson13, simpson13_funcion
from edo import rk4

AUTORES = "Omar Esteban Castro Davila · Carlos Alejandro Añamuro Quispe"
DOCENTE = "Josué Miranda"
CURSO = "Métodos Numéricos"
ANIO = "2026"

estilo.aplicar_fondo()
estilo.banner(
    "SignalLab Numérico",
    "Interpolación, raíces, derivación, integración y ecuaciones diferenciales · curso Métodos Numéricos",
    ficha=(f"<b>Hecho por:</b> {AUTORES}<br>"
           f"<b>Docente:</b> {DOCENTE} · <b>Curso:</b> {CURSO} · <b>Año:</b> {ANIO}"))


def datos_ejemplo():
    """datos_ejemplo.csv del repositorio; si no existe o no se puede leer, usa una señal amortiguada."""
    try:
        return pd.read_csv(Path(__file__).with_name("datos_ejemplo.csv"))
    except Exception:
        t = np.arange(0, 6.5, 0.5)
        return pd.DataFrame({"tiempo_s": t, "voltaje_V": np.round(5 * np.exp(-0.3 * t) * np.cos(1.5 * t), 3)})


def mostrar(fig):
    st.pyplot(fig)
    plt.close(fig)


def tabla(df, formato="{:.8g}", alto=None):
    # height=None provoca StreamlitInvalidHeightError en versiones nuevas: solo se pasa si hay un valor.
    kw = {"height": int(alto)} if alto else {}
    numericas = df.select_dtypes("number").columns      # las columnas de texto (p. ej. "fórmula") no llevan formato numérico
    st.dataframe(df.style.format({c: formato for c in numericas}, na_rep=""), hide_index=True, **kw)


def lista(pasos):
    st.markdown("\n".join(f"{i}. {s}" for i, s in enumerate(pasos, 1)))


# ======================= Barra lateral: entrada y validación =======================
with st.sidebar:
    st.header("Datos")
    archivo = st.file_uploader("Subir CSV / Excel", type=["csv", "xlsx"])
    try:
        if archivo is None:
            df = datos_ejemplo()
            st.caption("Sin archivo: se usan datos de ejemplo.")
        else:
            archivo.seek(0)
            if archivo.name.lower().endswith(".csv"):
                df = pd.read_csv(archivo, sep=None, engine="python")   # detecta , o ;
            else:
                df = pd.read_excel(archivo)
    except Exception as e:
        st.error(f"No se pudo leer el archivo: {e}")
        st.stop()

    numericas = df.select_dtypes("number").columns.tolist()
    if len(numericas) < 2:
        st.error("El archivo necesita al menos dos columnas numéricas.")
        st.stop()
    cx = st.selectbox("Variable x", numericas)
    cy = st.selectbox("Variable y", [c for c in numericas if c != cx])

    datos = df[[cx, cy]].dropna().sort_values(cx)
    if len(datos) < 2:
        st.error("Se necesitan al menos 2 filas con valores en x e y.")
        st.stop()
    x, y = datos[cx].to_numpy(float), datos[cy].to_numpy(float)
    st.metric("n.º de puntos válidos", len(x))
    if len(df) > len(datos):
        st.caption(f"Se omitieron {len(df) - len(datos)} filas con valores vacíos.")
    mostrar_res = st.checkbox("Mostrar resolución paso a paso", value=True)

    st.divider()
    st.caption("**Hecho por:**  \n" + AUTORES.replace(" · ", "  \n"))
    st.caption(f"**Docente:** {DOCENTE}  \n**Curso:** {CURSO}  \n**Año:** {ANIO}")

tab_int, tab_raiz, tab_der, tab_integ, tab_edo = st.tabs(
    ["Interpolación", "Raíces", "Derivación", "Integración", "EDO (RK4)"])

# ============================== Pestaña Interpolación ==============================
with tab_int:
    metodo = st.radio("Método", ["Lagrange", "Newton", "Spline cúbico"], horizontal=True)
    xq = st.number_input("Evaluar en x =", value=float(np.mean(x)), format="%g")
    try:
        coef = None
        if metodo == "Lagrange":
            f = lambda t: lagrange(x, y, t)
        elif metodo == "Newton":
            f = lambda t: newton(x, y, t)
        else:
            f, _, coef = spline_cubico(x, y)
        yq = float(f(xq)[0])
    except ValueError as e:
        st.error(str(e))
    else:
        st.success(f"{metodo}: valor interpolado en x = {xq:g}  →  {yq:.8g}")
        if not (x.min() <= xq <= x.max()):
            st.warning("x está fuera del rango de los datos: es extrapolación y el error puede ser grande.")
        if metodo != "Spline cúbico" and len(x) > 12:
            st.warning("Con muchos nodos el polinomio puede oscilar (fenómeno de Runge); compáralo con el spline.")
        xs = np.linspace(min(x.min(), xq), max(x.max(), xq), 500)
        fig, ax = plt.subplots(figsize=(7, 3.6))
        ax.plot(xs, f(xs), color="#1f5fa8", label=metodo)
        ax.scatter(x, y, color="black", zorder=3, label="datos")
        ax.scatter([xq], [yq], color="red", zorder=4, label="punto evaluado")
        ax.set_xlabel(cx); ax.set_ylabel(cy); ax.grid(alpha=0.3); ax.legend()
        mostrar(fig)

        if mostrar_res:
            st.markdown("#### Resolución resumida")
            if metodo == "Lagrange":
                st.latex(r"P(x)=\sum_{i=0}^{n} y_i\,L_i(x),\qquad L_i(x)=\prod_{j\neq i}\frac{x-x_j}{x_i-x_j}")
                st.caption(f"Con los {len(x)} nodos se forma un polinomio de grado {len(x) - 1}. Aporte de cada nodo en x = {xq:g}:")
                res, total = rs.terminos_lagrange(x, y, xq)
                tabla(res, alto=min(38 * (len(res) + 1), 300))
                st.markdown(f"P({xq:g}) = Σ yᵢ·Lᵢ(x) = **{total:.8g}**")
            elif metodo == "Newton":
                st.latex(r"P(x)=f[x_0]+f[x_0,x_1](x-x_0)+f[x_0,x_1,x_2](x-x_0)(x-x_1)+\cdots")
                st.caption(f"Los coeficientes cₖ salen de la tabla de diferencias divididas. Aporte de cada término en x = {xq:g}:")
                res, total = rs.terminos_newton(x, y, xq)
                tabla(res, alto=min(38 * (len(res) + 1), 300))
                st.markdown(f"P({xq:g}) = Σ cₖ·∏(x − xⱼ) = **{total:.8g}**")
            else:
                lista(rs.pasos_spline(x, coef, xq))

        if metodo == "Newton":
            st.caption("Tabla de diferencias divididas (la primera fila contiene los coeficientes de Newton)")
            T = diferencias_divididas(x, y)
            n = len(x)
            for j in range(1, n):
                T[n - j:, j] = np.nan
            nombres = [cx, cy] + [f"orden {k}" for k in range(1, n)]
            tabla(pd.DataFrame(np.column_stack([x, T]), columns=nombres), "{:.6g}")
        if metodo == "Spline cúbico":
            st.caption("Coeficientes por tramo: S(t) = a + b·dx + c·dx² + d·dx³, con dx = t − xᵢ")
            c = pd.DataFrame(coef, columns=["a", "b", "c", "d"])
            c.insert(0, "xᵢ", x[:-1]); c.insert(1, "xᵢ₊₁", x[1:])
            tabla(c, "{:.6g}")

# ================================ Pestaña Raíces ================================
with tab_raiz:
    fuente = st.radio("Origen de la función", ["Función f(x) escrita", "Datos tabulados (spline)"], horizontal=True)

    if fuente.startswith("Datos"):
        try:
            ev = spline_cubico(x, y)[0]
            raices = raices_en_tabla(x, y, ev)
        except ValueError as e:
            st.error(str(e))
        else:
            if raices:
                st.success("Raíces aproximadas: " + ", ".join(f"{r:.6g}" for r in raices))
            else:
                st.info("Ninguna muestra cambia de signo. Eso no demuestra que no exista una raíz, solo que los datos no la muestran.")
            xs = np.linspace(x.min(), x.max(), 500)
            fig, ax = plt.subplots(figsize=(7, 3.6))
            ax.plot(xs, ev(xs), color="#1f5fa8", label="spline cúbico")
            ax.scatter(x, y, color="black", zorder=3, label="datos")
            ax.axhline(0, color="gray", lw=0.8)
            if raices:
                ax.scatter(raices, [0] * len(raices), color="red", zorder=4, label="raíces")
            ax.set_xlabel(cx); ax.set_ylabel(cy); ax.grid(alpha=0.3); ax.legend()
            mostrar(fig)
            if mostrar_res:
                st.markdown("#### Resolución resumida")
                lista(rs.pasos_tabla(x, y, ev))
    else:
        texto = st.text_input("f(x) =", "x**3 - x - 2", help="Ejemplos: cos(x) - x, exp(-x) - x, x^2 - 4")
        try:
            f = compilar_funcion(texto)
        except ValueError as e:
            st.error(str(e))
        else:
            met = st.radio("Método", ["Bisección", "Newton-Raphson", "Secante"], horizontal=True)
            tol = st.select_slider("Tolerancia", options=[1e-4, 1e-6, 1e-8, 1e-10, 1e-12], value=1e-8,
                                   format_func=lambda v: f"{v:.0e}")
            try:
                if met == "Bisección":
                    c1, c2 = st.columns(2)
                    a = c1.number_input("a", value=1.0, step=0.1, format="%g", key="r_a")
                    b = c2.number_input("b", value=2.0, step=0.1, format="%g", key="r_b")
                    r, filas, ok = biseccion(f, a, b, tol)
                    cols, puntos = ["k", "a", "b", "xm", "f(xm)", "error"], [a, b]
                    pasos = lambda: rs.pasos_biseccion(f, a, b, filas, tol, ok, r)
                elif met == "Newton-Raphson":
                    x0 = st.number_input("x0", value=1.5, step=0.1, format="%g", key="r_nx0")
                    r, filas, ok = newton_raphson(f, x0, tol=tol)
                    cols, puntos = ["k", "x_k", "f(x_k)", "f'(x_k)", "x_k+1", "error"], [x0]
                    pasos = lambda: rs.pasos_newton_raphson(f, filas, tol, ok, r)
                else:
                    c1, c2 = st.columns(2)
                    x0 = c1.number_input("x0", value=1.0, step=0.1, format="%g", key="r_sx0")
                    x1 = c2.number_input("x1", value=2.0, step=0.1, format="%g", key="r_sx1")
                    r, filas, ok = secante(f, x0, x1, tol)
                    cols, puntos = ["k", "x_k-1", "x_k", "x_k+1", "f(x_k+1)", "error"], [x0, x1]
                    pasos = lambda: rs.pasos_secante(f, filas, tol, ok, r)
            except ValueError as e:
                st.error(str(e))
            else:
                if not np.isfinite(r):
                    st.error("El método divergió (resultado no finito). Cambia los valores iniciales.")
                else:
                    (st.success if ok else st.warning)(
                        f"Raíz aproximada: {r:.10g}   (f(raíz) = {f(r):.2e})"
                        + ("" if ok else " — no se alcanzó la tolerancia en el máximo de iteraciones"))
                    lo, hi = min(puntos + [r]), max(puntos + [r])
                    pad = 0.25 * (hi - lo) or 1.0
                    xs = np.linspace(lo - pad, hi + pad, 500)
                    fig, ax = plt.subplots(figsize=(7, 3.6))
                    ax.plot(xs, f(xs), color="#1f5fa8", label="f(x)")
                    ax.axhline(0, color="gray", lw=0.8)
                    ax.scatter([r], [0], color="red", zorder=3, label="raíz aproximada")
                    ax.set_xlabel("x"); ax.set_ylabel("f(x)"); ax.grid(alpha=0.3); ax.legend()
                    mostrar(fig)
                    if mostrar_res:
                        st.markdown("#### Resolución resumida")
                        lista(pasos())
                    st.caption("Tabla de iteraciones")
                    tabla(pd.DataFrame(filas, columns=cols).astype({"k": int}), "{:.10g}")

# ============================== Pestaña Derivación ==============================
with tab_der:
    st.latex(r"f'(x_i)\approx\frac{y_{i+1}-y_{i-1}}{2h}\quad\text{(diferencia central)}")
    fuente_d = st.radio("Origen", ["Datos tabulados", "Función f(x) escrita"], horizontal=True, key="d_fuente")

    if fuente_d.startswith("Datos"):
        try:
            d, tipo = derivada_central(x, y)
        except ValueError as e:
            st.error(str(e))
        else:
            fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7, 5), sharex=True)
            ax1.plot(x, y, "o-", color="#1f5fa8", label=cy)
            ax1.set_ylabel(cy); ax1.grid(alpha=0.3); ax1.legend()
            ax2.plot(x, d, "s-", color="#c8102e", label=f"d{cy}/d{cx}")
            ax2.axhline(0, color="gray", lw=0.8)
            ax2.set_xlabel(cx); ax2.set_ylabel("derivada"); ax2.grid(alpha=0.3); ax2.legend()
            mostrar(fig)
            st.caption("Derivada en cada punto (los extremos usan una fórmula de 3 puntos)")
            tabla(pd.DataFrame({cx: x, cy: y, "f′(x)": d, "fórmula": tipo}), "{:.8g}")
            if mostrar_res:
                st.markdown("#### Resolución resumida")
                i = st.selectbox("Punto a detallar", list(range(len(x))), index=min(1, len(x) - 1),
                                 format_func=lambda k: f"x = {x[k]:g}", key="d_punto")
                lista(rs.pasos_derivada(x, y, i, d))
    else:
        texto = st.text_input("f(x) =", "sin(x)", key="d_texto", help="Ejemplos: x**3, exp(-x)*cos(x)")
        try:
            fd = compilar_funcion(texto)
        except ValueError as e:
            st.error(str(e))
        else:
            c1, c2 = st.columns(2)
            x0 = c1.number_input("x₀", value=1.0, step=0.1, format="%g", key="d_x0")
            h = c2.select_slider("Paso h", options=[1e-1, 1e-2, 1e-3, 1e-4, 1e-5, 1e-6], value=1e-4,
                                 format_func=lambda v: f"{v:.0e}", key="d_h")
            d0 = (fd(x0 + h) - fd(x0 - h)) / (2 * h)
            if not np.isfinite(d0):
                st.error("La derivada no es finita en ese punto. Prueba con otro x₀ o revisa f(x).")
            else:
                st.success(f"f′({x0:g}) ≈ {d0:.10g}")
                xs = np.linspace(x0 - 2, x0 + 2, 400)
                fig, ax = plt.subplots(figsize=(7, 3.6))
                ax.plot(xs, fd(xs), color="#1f5fa8", label="f(x)")
                ax.plot(xs, fd(x0) + d0 * (xs - x0), "--", color="#c8102e", label="recta tangente")
                ax.scatter([x0], [fd(x0)], color="black", zorder=3)
                ax.set_xlabel("x"); ax.set_ylabel("f(x)"); ax.grid(alpha=0.3); ax.legend()
                mostrar(fig)
                if mostrar_res:
                    st.markdown("#### Resolución resumida")
                    lista(rs.pasos_derivada_funcion(fd, x0, h, d0))

# ============================== Pestaña Integración ==============================
with tab_integ:
    st.latex(r"I\approx\frac{h}{3}\Big[y_0+4\sum y_{\text{impar}}+2\sum y_{\text{par}}+y_n\Big]")
    fuente_i = st.radio("Origen", ["Datos tabulados", "Función f(x) escrita"], horizontal=True, key="i_fuente")

    if fuente_i.startswith("Datos"):
        i0, i1 = st.select_slider("Intervalo de integración (en x)", options=list(range(len(x))),
                                  value=(0, len(x) - 1), format_func=lambda k: f"{x[k]:g}", key="i_rango")
        xi, yi = x[i0:i1 + 1], y[i0:i1 + 1]
        try:
            I, info = simpson13(xi, yi)
        except ValueError as e:
            st.error(str(e))
        else:
            st.success(f"∫ {cy} d{cx} desde {xi[0]:g} hasta {xi[-1]:g} ≈ {I:.8g}")
            fig, ax = plt.subplots(figsize=(7, 3.6))
            ax.plot(xi, yi, "o-", color="#1f5fa8", label=cy)
            ax.fill_between(xi, yi, alpha=0.25, color="#1f5fa8")
            ax.axhline(0, color="gray", lw=0.8)
            ax.set_xlabel(cx); ax.set_ylabel(cy); ax.grid(alpha=0.3); ax.legend()
            mostrar(fig)
            if mostrar_res:
                st.markdown("#### Resolución resumida")
                lista(rs.pasos_simpson(info, I))
            st.caption("Coeficientes de Simpson 1/3")
            tabla(rs.tabla_simpson(info), "{:.8g}")
    else:
        texto = st.text_input("f(x) =", "x**2", key="i_texto", help="Ejemplos: sin(x), exp(-x**2)")
        try:
            fi = compilar_funcion(texto)
        except ValueError as e:
            st.error(str(e))
        else:
            c1, c2, c3 = st.columns(3)
            a = c1.number_input("a", value=0.0, step=0.5, format="%g", key="i_a")
            b = c2.number_input("b", value=2.0, step=0.5, format="%g", key="i_b")
            n = c3.number_input("n (par)", value=10, min_value=2, step=2, key="i_n")
            try:
                I, info = simpson13_funcion(fi, a, b, int(n))
            except ValueError as e:
                st.error(str(e))
            else:
                if not np.isfinite(I):
                    st.error("La integral no es finita. Revisa f(x) y el intervalo.")
                else:
                    st.success(f"∫ f(x) dx desde {a:g} hasta {b:g} ≈ {I:.10g}")
                    xs = np.linspace(a, b, 400)
                    fig, ax = plt.subplots(figsize=(7, 3.6))
                    ax.plot(xs, fi(xs), color="#1f5fa8", label="f(x)")
                    ax.fill_between(xs, fi(xs), alpha=0.25, color="#1f5fa8")
                    ax.scatter(info["x"], info["y"], color="black", zorder=3, s=14, label="nodos")
                    ax.axhline(0, color="gray", lw=0.8)
                    ax.set_xlabel("x"); ax.set_ylabel("f(x)"); ax.grid(alpha=0.3); ax.legend()
                    mostrar(fig)
                    if mostrar_res:
                        st.markdown("#### Resolución resumida")
                        lista(rs.pasos_simpson(info, I))
                    st.caption("Coeficientes de Simpson 1/3")
                    tabla(rs.tabla_simpson(info), "{:.8g}", alto=300)

# ================================ Pestaña EDO ================================
with tab_edo:
    st.latex(r"y'=f(x,y),\quad y_{n+1}=y_n+\frac{h}{6}\,(k_1+2k_2+2k_3+k_4)")
    texto = st.text_input("f(x, y) =", "-2*y + x", key="e_texto",
                          help="Usa x e y. Ejemplos: -0.5*y, x - y, y*(1 - y)")
    try:
        fe = compilar_expresion(texto, ("x", "y"))
    except ValueError as e:
        st.error(str(e))
    else:
        c1, c2, c3, c4 = st.columns(4)
        x0 = c1.number_input("x₀", value=0.0, step=0.5, format="%g", key="e_x0")
        y0 = c2.number_input("y(x₀)", value=1.0, step=0.5, format="%g", key="e_y0")
        xf = c3.number_input("x final", value=2.0, step=0.5, format="%g", key="e_xf")
        h = c4.number_input("Paso h", value=0.1, min_value=1e-6, step=0.05, format="%g", key="e_h")
        try:
            xs, ys, filas, h_usado = rk4(fe, x0, y0, h, xf)
        except ValueError as e:
            st.error(str(e))
        else:
            st.success(f"y({xf:g}) ≈ {ys[-1]:.10g}   (h usado = {h_usado:.6g}, {len(xs) - 1} pasos)")
            if abs(h_usado - h) > 1e-12:
                st.caption(f"El paso se ajustó de {h:g} a {h_usado:.6g} para llegar exactamente a x = {xf:g}.")
            fig, ax = plt.subplots(figsize=(7, 3.6))
            ax.plot(xs, ys, "o-", ms=3, color="#1f5fa8", label="RK4")
            ax.set_xlabel("x"); ax.set_ylabel("y"); ax.grid(alpha=0.3); ax.legend()
            mostrar(fig)
            if mostrar_res:
                st.markdown("#### Resolución resumida")
                lista(rs.pasos_rk4(filas, h_usado))
            st.caption("Tabla de pasos")
            tabla(pd.DataFrame(filas, columns=["n", "xₙ", "yₙ", "k₁", "k₂", "k₃", "k₄"]).astype({"n": int}),
                  "{:.8g}", alto=300)

estilo.pie(f"SignalLab Numérico · {CURSO} · Docente: {DOCENTE} · "
           f"Hecho por {AUTORES} · {ANIO}")
