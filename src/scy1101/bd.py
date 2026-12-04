"""Base de datos relacional del retail con SQLAlchemy 2.x (IL3.1).

Se define el esquema con ``MetaData``/``Table`` (claves primarias y foráneas reales) y se
carga con ``Connection.execute(insert(...), filas)``. El estilo es el de SQLAlchemy 2.x:
``engine.begin()`` para transacciones, ``text()`` o ``select()`` para consultar; no existe
``engine.execute`` desde la 2.0.
"""

from __future__ import annotations

import pandas as pd
from sqlalchemy import (
    Column,
    Date,
    Engine,
    ForeignKey,
    Integer,
    MetaData,
    String,
    Table,
    create_engine,
    insert,
    text,
)

metadata = MetaData()

tiendas = Table(
    "tiendas",
    metadata,
    Column("id_tienda", String(3), primary_key=True),
    Column("ciudad", String(20), nullable=False),
    Column("formato", String(10), nullable=False),
    Column("m2", Integer, nullable=False),
)

productos = Table(
    "productos",
    metadata,
    Column("id_producto", String(3), primary_key=True),
    Column("nombre", String(60), nullable=False),
    Column("categoria", String(20), nullable=False),
    Column("precio_lista", Integer, nullable=False),
)

ventas = Table(
    "ventas",
    metadata,
    Column("id_boleta", String(8), primary_key=True),
    Column("linea", Integer, primary_key=True),
    Column("fecha", Date, nullable=False),
    Column("id_tienda", ForeignKey("tiendas.id_tienda"), nullable=False),
    Column("id_cliente", String(6), nullable=True),
    Column("id_producto", ForeignKey("productos.id_producto"), nullable=False),
    Column("cantidad", Integer, nullable=False),
    Column("precio_unitario", Integer, nullable=False),
    Column("descuento_pct", Integer, nullable=False),
    Column("medio_pago", String(15), nullable=False),
)


def _filas(tabla: pd.DataFrame) -> list[dict]:
    """Filas como dicts de tipos nativos de Python (SQLite no entiende numpy ni NaN)."""
    limpia = tabla.astype(object).where(tabla.notna(), None)
    filas = limpia.to_dict(orient="records")
    for fila in filas:
        for clave, valor in fila.items():
            if isinstance(valor, pd.Timestamp):
                fila[clave] = valor.date()
            elif hasattr(valor, "item"):
                fila[clave] = valor.item()
    return filas


def crear_bd_retail(url: str, datos: dict[str, pd.DataFrame]) -> Engine:
    """Crea (o recrea) las tablas y carga tiendas, productos y ventas. Es idempotente.

    Args:
        url: URL de SQLAlchemy, p. ej. ``"sqlite:///retail.db"``.
        datos: salida de :func:`scy1101.datos.generar_retail`.
    """
    motor = create_engine(url)
    metadata.drop_all(motor)
    metadata.create_all(motor)
    with motor.begin() as conexion:  # una transacción: o entra todo o no entra nada
        conexion.execute(insert(tiendas), _filas(datos["tiendas"]))
        conexion.execute(insert(productos), _filas(datos["productos"]))
        conexion.execute(insert(ventas), _filas(datos["ventas"]))
    return motor


def consultar(motor: Engine, sql: str, **parametros) -> pd.DataFrame:
    """Ejecuta SQL **parametrizado** (``:nombre``) y devuelve un DataFrame.

    Nunca armes el SQL concatenando texto del usuario: los parámetros evitan inyección SQL.
    """
    with motor.connect() as conexion:
        return pd.read_sql(text(sql), conexion, params=parametros)
