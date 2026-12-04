"""El mismo dashboard en Dash 4 (IL3.2).

    uv run python apps/dashboard_dash.py      # abre http://127.0.0.1:8050

Diferencias con Streamlit: Dash separa **layout** (qué componentes hay) y **callbacks**
(qué cambia cuando el usuario interactúa). Desde Dash 3 se arranca con ``app.run(...)``;
``app.run_server`` ya no existe y lanza un error.

La lógica del callback está en :func:`figura_categorias`, una función pura que se testea
sin servidor.
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, dcc, html

from scy1101.integracion import tabla_integrada

COLORES = {
    "lluvia": "#0072B2",
    "abrigo": "#D55E00",
    "verano": "#E69F00",
    "despensa": "#009E73",
    "hogar": "#CC79A7",
}
CIUDADES = {"santiago": "Santiago", "valparaiso": "Valparaíso", "concepcion": "Concepción"}


def figura_categorias(tabla: pd.DataFrame, ciudad: str):
    """Barras: participación de cada categoría en días secos y con lluvia, para una ciudad."""
    vista = tabla[tabla["ciudad"] == ciudad]
    resumen = vista.groupby(["llueve", "categoria"], as_index=False)["unidades"].sum()
    resumen["cuota"] = resumen["unidades"] / resumen.groupby("llueve")["unidades"].transform("sum")
    resumen["dia"] = resumen["llueve"].map({False: "Día seco", True: "Día con lluvia"})
    return px.bar(
        resumen,
        x="dia",
        y="cuota",
        color="categoria",
        color_discrete_map=COLORES,
        labels={"dia": "", "cuota": "Participación en unidades", "categoria": "Categoría"},
        title=f"{CIUDADES[ciudad]}: en días de lluvia cambia la mezcla de lo que se vende",
    )


def crear_app(tabla: pd.DataFrame | None = None) -> Dash:
    datos = tabla_integrada() if tabla is None else tabla
    app = Dash(__name__, title="Tiendas Andes · Dash")
    app.layout = html.Main(
        [
            html.H1("Ventas y clima 2025"),
            html.Label("Ciudad", htmlFor="ciudad"),
            dcc.Dropdown(
                id="ciudad",
                options=[{"label": v, "value": k} for k, v in CIUDADES.items()],
                value="santiago",
                clearable=False,
            ),
            dcc.Graph(id="grafico-categorias"),
        ]
    )

    @app.callback(Output("grafico-categorias", "figure"), Input("ciudad", "value"))
    def actualizar(ciudad: str):
        return figura_categorias(datos, ciudad)

    return app


if __name__ == "__main__":
    crear_app().run(debug=False, host="127.0.0.1", port=8050)
