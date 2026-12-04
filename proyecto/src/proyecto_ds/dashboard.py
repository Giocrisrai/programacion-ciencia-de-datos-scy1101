"""Dashboard del proyecto con Streamlit (IL3.2).

    uv run streamlit run src/proyecto_ds/dashboard.py

Regla de diseño: cada gráfico responde una pregunta de la audiencia y su título dice la
respuesta, no el nombre de las variables.
"""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from proyecto_ds.config import DATOS_CRUDOS
from proyecto_ds.ingesta import leer_csv
from proyecto_ds.limpieza import limpiar


@st.cache_data
def cargar_datos():
    return limpiar(leer_csv(DATOS_CRUDOS / "ejemplo_pinguinos.csv"))


st.set_page_config(page_title="Proyecto SCY1101", layout="wide")
st.title("Proyecto SCY1101 · ejemplo con pingüinos")

datos = cargar_datos()
islas = st.sidebar.multiselect("Isla", sorted(datos["island"].unique()), default=None)
filtrados = datos[datos["island"].isin(islas)] if islas else datos

col1, col2, col3 = st.columns(3)
col1.metric("Individuos", f"{len(filtrados):,}".replace(",", "."))
col2.metric("Especies", filtrados["species"].nunique())
col3.metric("Masa mediana (g)", f"{filtrados['body_mass_g'].median():,.0f}".replace(",", "."))

figura = px.scatter(
    filtrados,
    x="flipper_length_mm",
    y="body_mass_g",
    color="species",
    title="Las especies se separan por tamaño: Gentoo es la más grande",
    labels={"flipper_length_mm": "Aleta (mm)", "body_mass_g": "Masa (g)", "species": "Especie"},
    color_discrete_sequence=px.colors.qualitative.Safe,
)
st.plotly_chart(figura, use_container_width=True)
