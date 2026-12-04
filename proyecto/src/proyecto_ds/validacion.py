"""Contratos de datos con pandera (IL1.5). Uno para la entrada cruda y otro para la limpia."""

from __future__ import annotations

import pandera.pandas as pa

ESPECIES = ["Adelie", "Chinstrap", "Gentoo"]

#: Lo mínimo que exigimos al dato crudo: columnas presentes y tipos convertibles.
ESQUEMA_CRUDO = pa.DataFrameSchema(
    {
        "species": pa.Column(str),
        "island": pa.Column(str),
        "bill_length_mm": pa.Column(float, nullable=True),
        "bill_depth_mm": pa.Column(float, nullable=True),
        "flipper_length_mm": pa.Column(float, nullable=True),
        "body_mass_g": pa.Column(float, nullable=True),
        "sex": pa.Column(str, nullable=True),
        "year": pa.Column(int),
    },
    coerce=True,
    name="crudo",
)

#: Lo que garantiza la limpieza: sin nulos en lo que usa el modelo y rangos plausibles.
ESQUEMA_LIMPIO = pa.DataFrameSchema(
    {
        "species": pa.Column(str, pa.Check.isin(ESPECIES)),
        "island": pa.Column(str, pa.Check.isin(["Biscoe", "Dream", "Torgersen"])),
        "bill_length_mm": pa.Column(float, pa.Check.in_range(25, 70)),
        "bill_depth_mm": pa.Column(float, pa.Check.in_range(10, 25)),
        "flipper_length_mm": pa.Column(float, pa.Check.in_range(150, 250)),
        "body_mass_g": pa.Column(float, pa.Check.in_range(2000, 7000)),
        "sex": pa.Column(str, pa.Check.isin(["male", "female", "desconocido"])),
        "year": pa.Column(int),
    },
    strict=True,
    name="limpio",
)
