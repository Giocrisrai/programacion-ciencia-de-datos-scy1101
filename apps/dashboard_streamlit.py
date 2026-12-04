"""Dashboard Streamlit "Tiendas Andes: ventas y clima 2025" (IL3.2).

    uv run streamlit run apps/dashboard_streamlit.py

Estructura recomendada para cualquier dashboard del curso:

1. **Datos** en una función con ``@st.cache_data`` (se calcula una vez, no en cada clic).
2. **Filtros** en la barra lateral.
3. **KPIs** arriba, con el hallazgo principal en el título.
4. **Gráficos** según la audiencia: gerencia ve el resumen; analista, el detalle.

La lógica de cálculo vive en funciones puras (:func:`filtrar`, :func:`kpis`) que se
testean sin abrir el navegador (``tests/test_apps.py``).
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from scy1101.integracion import cuota_por_clima, tabla_integrada

#: Paleta apta para daltonismo (Okabe-Ito), una por categoría y siempre la misma.
COLORES = {
    "lluvia": "#0072B2",
    "abrigo": "#D55E00",
    "verano": "#E69F00",
    "despensa": "#009E73",
    "hogar": "#CC79A7",
}
NOMBRES_CIUDAD = {"santiago": "Santiago", "valparaiso": "Valparaíso", "concepcion": "Concepción"}


@st.cache_data
def cargar() -> pd.DataFrame:
    return tabla_integrada()


def filtrar(tabla: pd.DataFrame, ciudades: list[str], categorias: list[str]) -> pd.DataFrame:
    """Filas de las ciudades y categorías elegidas (listas vacías = sin filas)."""
    return tabla[tabla["ciudad"].isin(ciudades) & tabla["categoria"].isin(categorias)]


def kpis(tabla: pd.DataFrame) -> dict[str, float]:
    """Indicadores del encabezado: monto total (MM CLP), días con lluvia y efecto lluvia."""
    dias = tabla.drop_duplicates(["ciudad", "fecha"])
    resultado = {
        "monto_mm": tabla["monto"].sum() / 1e6,
        "dias_lluvia": int(dias["llueve"].sum()),
        "multiplicador_lluvia": float("nan"),
    }
    if "lluvia" in set(tabla["categoria"]) and tabla["llueve"].nunique() == 2:
        cuota = cuota_por_clima(tabla)
        resultado["multiplicador_lluvia"] = float(cuota["lluvia"] / cuota["seco"])
    return resultado


def main() -> None:
    st.set_page_config(page_title="Tiendas Andes · ventas y clima", layout="wide")
    tabla = cargar()

    st.sidebar.header("Filtros")
    ciudades = st.sidebar.multiselect(
        "Ciudad",
        options=list(NOMBRES_CIUDAD),
        default=list(NOMBRES_CIUDAD),
        format_func=NOMBRES_CIUDAD.get,
    )
    categorias = st.sidebar.multiselect("Categoría", options=list(COLORES), default=list(COLORES))
    audiencia = st.sidebar.radio("Audiencia", ["Gerencia", "Analista"])

    vista = filtrar(tabla, ciudades, categorias)
    if vista.empty:
        st.warning("No hay datos para los filtros elegidos.")
        return

    indicadores = kpis(vista)
    st.title("Cuando llueve, la venta de artículos de lluvia se multiplica")
    st.caption("Retail sintético Tiendas Andes 2025 · clima: Open-Meteo (CC BY 4.0)")
    col1, col2, col3 = st.columns(3)
    col1.metric("Venta neta", f"{indicadores['monto_mm']:,.0f} MM CLP")
    col2.metric("Días con lluvia (ciudad-día)", indicadores["dias_lluvia"])
    multiplicador = indicadores["multiplicador_lluvia"]
    col3.metric(
        "Cuota de 'lluvia': días lluviosos vs secos",
        "—" if pd.isna(multiplicador) else f"x{multiplicador:.1f}",
    )

    mensual = (
        vista.assign(mes=vista["fecha"].dt.to_period("M").dt.to_timestamp())
        .groupby(["mes", "categoria"], as_index=False)["monto"]
        .sum()
    )
    figura = px.line(
        mensual,
        x="mes",
        y="monto",
        color="categoria",
        color_discrete_map=COLORES,
        labels={"mes": "", "monto": "Venta neta (CLP)", "categoria": "Categoría"},
        title="Venta mensual por categoría: abrigo sube en invierno, verano en diciembre-febrero",
    )
    st.plotly_chart(figura, width="stretch")

    if audiencia == "Analista":
        dias = vista.groupby(["ciudad", "fecha", "llueve"], as_index=False).agg(
            precipitacion_mm=("precipitacion_mm", "first"),
            unidades=("unidades", "sum"),
        )
        dispersion = px.scatter(
            dias,
            x="precipitacion_mm",
            y="unidades",
            color="ciudad",
            opacity=0.6,
            labels={"precipitacion_mm": "Precipitación (mm)", "unidades": "Unidades del día"},
            title="Unidades diarias vs. precipitación",
        )
        st.plotly_chart(dispersion, width="stretch")
        st.dataframe(vista.head(200), width="stretch")


if __name__ == "__main__":
    main()
