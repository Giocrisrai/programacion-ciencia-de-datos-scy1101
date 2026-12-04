"""Tabla integrada ventas × clima (IL3.1) que consumen los dashboards y la API.

El notebook 12 construye estas mismas funciones paso a paso; aquí quedan en versión de
referencia para que ``apps/`` no dependa de un notebook.
"""

from __future__ import annotations

import pandas as pd


def ventas_diarias_por_categoria(
    ventas: pd.DataFrame, productos: pd.DataFrame, tiendas: pd.DataFrame
) -> pd.DataFrame:
    """Unidades y monto neto (CLP) por ciudad, fecha y categoría.

    .. math::

        \\text{monto} = \\text{cantidad}\\cdot\\text{precio}\\cdot(1 - \\text{descuento}/100)
    """
    lineas = ventas.merge(
        productos[["id_producto", "categoria"]], on="id_producto", how="left", validate="m:1"
    ).merge(tiendas[["id_tienda", "ciudad"]], on="id_tienda", how="left", validate="m:1")
    lineas = lineas.assign(
        monto=lineas["cantidad"] * lineas["precio_unitario"] * (1 - lineas["descuento_pct"] / 100)
    )
    return (
        lineas.groupby(["ciudad", "fecha", "categoria"], as_index=False)
        .agg(unidades=("cantidad", "sum"), monto=("monto", "sum"))
        .sort_values(["ciudad", "fecha", "categoria"], ignore_index=True)
    )


def integrar_clima(diarias: pd.DataFrame, clima: pd.DataFrame, umbral_mm: float = 1.0):
    """Agrega el clima del día y la marca ``llueve`` (precipitación > ``umbral_mm``).

    ``validate="many_to_one"`` hace que pandas falle si el clima tuviera dos filas para la
    misma ciudad y fecha: un *join* que multiplica filas en silencio es el error más común
    al integrar fuentes.
    """
    tabla = diarias.merge(clima, on=["ciudad", "fecha"], how="left", validate="many_to_one")
    return tabla.assign(llueve=tabla["precipitacion_mm"] > umbral_mm)


def cuota_por_clima(tabla: pd.DataFrame, categoria: str = "lluvia") -> pd.Series:
    """Participación (0-1) de ``categoria`` en las unidades vendidas, días secos vs. con lluvia."""
    unidades = tabla.groupby(["llueve", "categoria"])["unidades"].sum().unstack("categoria")
    cuota = unidades[categoria] / unidades.sum(axis=1)
    cuota.index = cuota.index.map({False: "seco", True: "lluvia"})
    return cuota.rename(f"cuota_{categoria}")


def tabla_integrada(semilla: int = 2027) -> pd.DataFrame:
    """Retail sintético + clima 2025 (fixtures, sin red), listo para dashboards."""
    from scy1101.clima import clima_2025_sin_red
    from scy1101.datos import generar_retail

    retail = generar_retail(semilla=semilla)
    diarias = ventas_diarias_por_categoria(retail["ventas"], retail["productos"], retail["tiendas"])
    return integrar_clima(diarias, clima_2025_sin_red())
