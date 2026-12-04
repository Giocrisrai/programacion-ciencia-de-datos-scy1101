"""Contratos de datos con pandera (IL1.5, IL3.1).

Un esquema es una afirmación verificable sobre una tabla: qué columnas existen, de qué
tipo, qué rangos son posibles y qué claves son únicas. Se valida con ``lazy=True`` para
recibir **todos** los errores de una vez, no solo el primero.
"""

from __future__ import annotations

import pandera.pandas as pa

from scy1101.datos import PRODUCTOS, TIENDAS

MEDIOS_DE_PAGO = ["debito", "credito", "efectivo", "transferencia"]

ESQUEMA_VENTAS = pa.DataFrameSchema(
    {
        "id_boleta": pa.Column(str, pa.Check.str_matches(r"^B\d{7}$")),
        "linea": pa.Column(int, pa.Check.in_range(1, 10)),
        "fecha": pa.Column(
            "datetime64[us]",
            pa.Check.in_range(min_value="2025-01-01", max_value="2025-12-31"),
            coerce=True,
        ),
        "id_tienda": pa.Column(str, pa.Check.isin(TIENDAS["id_tienda"].tolist())),
        "id_cliente": pa.Column(str, pa.Check.str_matches(r"^C\d{5}$"), nullable=True),
        "id_producto": pa.Column(str, pa.Check.isin(PRODUCTOS["id_producto"].tolist())),
        "cantidad": pa.Column(int, pa.Check.in_range(1, 50), coerce=True),
        "precio_unitario": pa.Column(int, pa.Check.gt(0), coerce=True),
        "descuento_pct": pa.Column(int, pa.Check.in_range(0, 50)),
        "medio_pago": pa.Column(str, pa.Check.isin(MEDIOS_DE_PAGO)),
    },
    unique=["id_boleta", "linea"],
    strict=True,
    name="ventas",
)

ESQUEMA_CLIMA = pa.DataFrameSchema(
    {
        "ciudad": pa.Column(str),
        "fecha": pa.Column("datetime64[us]", coerce=True),
        "temp_max": pa.Column(float, pa.Check.in_range(-30, 50), nullable=True),
        "temp_min": pa.Column(float, pa.Check.in_range(-40, 45), nullable=True),
        "precipitacion_mm": pa.Column(float, pa.Check.ge(0), nullable=True),
    },
    checks=pa.Check(lambda d: (d["temp_min"] <= d["temp_max"]) | d["temp_max"].isna()),
    unique=["ciudad", "fecha"],
    name="clima_diario",
)

ESQUEMA_PINGUINOS = pa.DataFrameSchema(
    {
        "species": pa.Column(str, pa.Check.isin(["Adelie", "Chinstrap", "Gentoo"])),
        "island": pa.Column(str, pa.Check.isin(["Biscoe", "Dream", "Torgersen"])),
        "bill_length_mm": pa.Column(float, pa.Check.in_range(25, 70), nullable=True),
        "bill_depth_mm": pa.Column(float, pa.Check.in_range(10, 25), nullable=True),
        "flipper_length_mm": pa.Column(float, pa.Check.in_range(150, 250), nullable=True),
        "body_mass_g": pa.Column(float, pa.Check.in_range(2000, 7000), nullable=True),
        "sex": pa.Column(str, pa.Check.isin(["male", "female"]), nullable=True),
        "year": pa.Column(int, pa.Check.isin([2007, 2008, 2009])),
    },
    coerce=True,
    name="pinguinos",
)
