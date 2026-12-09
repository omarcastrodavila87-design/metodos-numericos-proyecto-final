# SignalLab Numérico

Aplicación web hecha con Streamlit para analizar datos tabulados con métodos numéricos.
Proyecto del curso **Métodos Numéricos** · Facultad de Ingeniería Electrónica y Eléctrica (FIEE), UNMSM.

- **Hecho por:** Omar Esteban Castro Davila y Carlos Alejandro Añamuro Quispe
- **Docente:** Josué Miranda
- **Curso:** Métodos Numéricos
- **Año:** 2026

**App:** https://signallab-mnum-ricos-hebaeb7aw24xenujqpyblt.streamlit.app/

## Qué hace

| Módulo | Métodos |
|---|---|
| Interpolación | Lagrange, Newton (diferencias divididas) y spline cúbico natural |
| Raíces | Bisección, Newton-Raphson, secante y raíces de datos tabulados (spline + bisección) |
| Derivación | Diferencias centrales (datos o f(x)); fórmula unilateral de 3 puntos en los extremos |
| Integración | Simpson 1/3 compuesto (datos o f(x)) |
| EDO | Runge-Kutta de 4.º orden para y' = f(x, y) |

Cada método muestra su gráfica, su tabla y una **resolución resumida** (se puede ocultar con la casilla de la barra lateral).

## Archivos

- `app.py`: interfaz de Streamlit (5 pestañas).
- `interpolacion.py`: `lagrange`, `newton`, `diferencias_divididas`, `spline_cubico`.
- `raices.py`: `biseccion`, `newton_raphson`, `secante`, `raices_en_tabla`, `compilar_funcion` y `compilar_expresion` (leen f sin usar `eval`).
- `derivacion.py`: `derivada_central`.
- `integracion.py`: `simpson13`, `simpson13_funcion`.
- `edo.py`: `rk4`.
- `resolucion.py`: textos y tablas de la resolución resumida.
- `estilo.py`: fondo y banner de la FIEE-UNMSM (constantes de color, `OPACIDAD_PANEL` y `ANCHO_MAX` al inicio).
- `requirements.txt`: librerías necesarias.
- `datos_ejemplo.csv` (opcional), `fondo_fiee.jpg` (opcional, < 1,5 MB), `logo_fiee.png` (opcional).

## Cómo usarla

1. Sube un archivo CSV o Excel con al menos dos columnas numéricas (o usa los datos de ejemplo).
2. Elige las variables x e y en la barra lateral.
3. Elige la pestaña del módulo y completa los datos que pide.

## Ejecutar en tu computadora

```
pip install -r requirements.txt
streamlit run app.py
```

## Validaciones y límites

- Se necesitan al menos dos columnas numéricas y dos filas con valores en x e y; las filas vacías se omiten.
- Los valores repetidos en x se rechazan con un mensaje de error.
- La app avisa si se extrapola y si Lagrange o Newton usan más de 12 nodos (fenómeno de Runge).
- Derivación: mínimo 3 puntos. Simpson 1/3: paso uniforme y número par de subintervalos.
- RK4: el paso h se ajusta para llegar exactamente a x final (máximo 20 000 pasos).
- En f(x) y f(x, y) se permiten: x (e y en EDO), números, `+ - * / **`, `pi`, `e` y `sin cos tan exp log sqrt abs arctan tanh`.
