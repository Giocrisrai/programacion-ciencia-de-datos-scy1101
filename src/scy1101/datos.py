"""Datos del curso: tres conjuntos abiertos y un retail sintético con semilla.

Conjuntos abiertos (copia local en ``datos/abiertos/``, licencias en ``datos/README.md``):

- :func:`cargar_pinguinos`: Palmer Penguins (CC0).
- :func:`cargar_bank`: UCI Bank Marketing, muestra ``bank.csv`` (CC BY 4.0).
- :func:`cargar_bicicletas`: UCI Bike Sharing, archivo diario (CC BY 4.0).

Retail sintético "Tiendas Andes" (ficticio): :func:`generar_retail` crea tiendas,
productos, clientes y ventas reproducibles. La demanda de algunas categorías depende del
clima real 2025 (Open-Meteo, fixtures del repo), para que el cruce con la API del EA3
muestre una señal de verdad y no un adorno. :func:`ensuciar` siembra errores conocidos y
devuelve cuántos sembró: así los notebooks de limpieza pueden autocorregirse.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from scy1101._texto import como_texto
from scy1101.rutas import DATOS_ABIERTOS

SEMILLA = 2027

# ---------------------------------------------------------------------------
# Conjuntos abiertos
# ---------------------------------------------------------------------------


def cargar_pinguinos() -> pd.DataFrame:
    """Palmer Penguins: 344 pingüinos de tres especies (Gorman et al., 2014; CC0)."""
    return pd.read_csv(DATOS_ABIERTOS / "pinguinos.csv")


def cargar_bank() -> pd.DataFrame:
    """UCI Bank Marketing (Moro et al., 2014), muestra de 4.521 llamadas; CC BY 4.0.

    El objetivo ``y`` indica si el cliente contrató un depósito a plazo (≈11,5 % "yes").
    Ojo: ``duration`` (duración de la llamada) solo se conoce *después* de la llamada;
    usarla para predecir es fuga de información (se trabaja en el notebook 08).
    """
    return pd.read_csv(DATOS_ABIERTOS / "bank_marketing.csv", sep=";")


def cargar_bicicletas() -> pd.DataFrame:
    """UCI Bike Sharing (Fanaee-T y Gama, 2013), 731 días de Washington D.C.; CC BY 4.0.

    ``cnt`` = arriendos totales del día (= ``casual`` + ``registered``). Las variables de
    clima vienen normalizadas por los autores (``temp`` = °C / 41).
    """
    tabla = pd.read_csv(DATOS_ABIERTOS / "bicicletas_dia.csv", parse_dates=["dteday"])
    return tabla


# ---------------------------------------------------------------------------
# Retail sintético
# ---------------------------------------------------------------------------

TIENDAS = pd.DataFrame(
    {
        "id_tienda": ["T01", "T02", "T03", "T04", "T05", "T06"],
        "ciudad": ["santiago", "santiago", "valparaiso", "valparaiso", "concepcion", "concepcion"],
        "formato": ["mall", "calle", "mall", "calle", "mall", "calle"],
        "m2": [820, 310, 640, 280, 700, 260],
    }
)

_PRODUCTOS = [
    # (nombre, categoría, precio CLP)
    ("Paraguas compacto", "lluvia", 12990),
    ("Botas de agua", "lluvia", 24990),
    ("Impermeable", "lluvia", 32990),
    ("Cubre mochila", "lluvia", 6990),
    ("Parka", "abrigo", 59990),
    ("Bufanda", "abrigo", 9990),
    ("Guantes", "abrigo", 7990),
    ("Gorro de lana", "abrigo", 8990),
    ("Polerón", "abrigo", 19990),
    ("Bloqueador FPS50", "verano", 11990),
    ("Lentes de sol", "verano", 15990),
    ("Sombrero", "verano", 9990),
    ("Botella térmica", "verano", 13990),
    ("Toalla de playa", "verano", 14990),
    ("Té 100 bolsitas", "despensa", 3490),
    ("Café molido", "despensa", 6990),
    ("Galletas", "despensa", 1290),
    ("Chocolate", "despensa", 1990),
    ("Agua mineral 6x", "despensa", 4990),
    ("Pilas AA", "hogar", 4990),
    ("Ampolleta LED", "hogar", 2990),
    ("Velas", "hogar", 2490),
    ("Estufa eléctrica", "hogar", 39990),
    ("Ventilador", "hogar", 29990),
]

PRODUCTOS = pd.DataFrame(_PRODUCTOS, columns=["nombre", "categoria", "precio_lista"]).assign(
    id_producto=lambda d: [f"P{i:02d}" for i in range(1, len(d) + 1)]
)[["id_producto", "nombre", "categoria", "precio_lista"]]

#: Segmentos latentes de clientes: (probabilidad, visitas por mes, multiplicador de ticket).
_SEGMENTOS = {
    "ocasional": (0.55, 0.4, 0.9),
    "frecuente": (0.35, 2.5, 1.0),
    "premium": (0.10, 1.5, 2.2),
}


def _clima_para_demanda() -> pd.DataFrame:
    from scy1101.clima import clima_2025_sin_red

    return clima_2025_sin_red()


def generar_retail(
    semilla: int = SEMILLA,
    n_clientes: int = 1500,
    boletas_por_dia: float = 18.0,
) -> dict[str, pd.DataFrame]:
    """Genera el retail sintético de 2025 con dependencia real del clima.

    Modelo generativo (por tienda *t* y día *d*):

    .. math::

        N_{t,d} \\sim \\text{Poisson}\\big(\\lambda\\, f_{\\text{formato}}\\, f_{\\text{semana}}(d)\\big)

    Cada boleta tiene 1-4 líneas; la categoría de cada línea se sortea con pesos que
    suben con la lluvia (``lluvia``), con el frío (``abrigo``, estufas) y con el calor
    (``verano``, ventiladores). El 30 % de las boletas es anónima (``id_cliente`` nulo).

    Returns:
        ``{"tiendas", "productos", "clientes", "ventas"}``. ``ventas`` tiene una fila por
        línea de boleta.
    """
    rng = np.random.default_rng(semilla)
    clima = _clima_para_demanda()

    # --- Clientes con segmento latente (sirve para el clustering del EA2) ---
    nombres_seg = list(_SEGMENTOS)
    prob_seg = [_SEGMENTOS[s][0] for s in nombres_seg]
    segmento = rng.choice(nombres_seg, size=n_clientes, p=prob_seg)
    clientes = pd.DataFrame(
        {
            "id_cliente": [f"C{i:05d}" for i in range(1, n_clientes + 1)],
            "ciudad": rng.choice(TIENDAS["ciudad"].unique(), size=n_clientes, p=[0.5, 0.25, 0.25]),
            "edad": rng.integers(18, 80, size=n_clientes),
            "fecha_alta": pd.to_datetime("2022-01-01")
            + pd.to_timedelta(rng.integers(0, 1460, size=n_clientes), unit="D"),
            "segmento_real": segmento,
        }
    )

    # --- Boletas por tienda y día ---
    fechas = pd.date_range("2025-01-01", "2025-12-31", freq="D")
    rejilla = TIENDAS.merge(pd.DataFrame({"fecha": fechas}), how="cross")
    f_formato = np.where(rejilla["formato"] == "mall", 1.3, 0.8)
    f_semana = np.where(rejilla["fecha"].dt.day_of_week >= 5, 1.35, 1.0)
    rejilla["n_boletas"] = rng.poisson(boletas_por_dia * f_formato * f_semana)
    rejilla = rejilla.merge(clima, on=["ciudad", "fecha"], how="left")

    boletas = rejilla.loc[rejilla.index.repeat(rejilla["n_boletas"])].reset_index(drop=True)
    boletas["id_boleta"] = [f"B{i:07d}" for i in range(1, len(boletas) + 1)]

    # Cliente: 30 % anónimo; el resto, cliente de la misma ciudad pesado por segmento.
    peso_visita = clientes["segmento_real"].map({s: v[1] for s, v in _SEGMENTOS.items()})
    ids_cliente = np.empty(len(boletas), dtype=object)
    for ciudad, idx in boletas.groupby("ciudad").indices.items():
        locales = clientes["ciudad"] == ciudad
        pesos = peso_visita[locales].to_numpy(dtype=float)
        ids_cliente[idx] = rng.choice(
            clientes.loc[locales, "id_cliente"].to_numpy(), size=len(idx), p=pesos / pesos.sum()
        )
    anonima = rng.random(len(boletas)) < 0.30
    ids_cliente[anonima] = None
    boletas["id_cliente"] = pd.Series(ids_cliente, dtype="str")
    boletas["medio_pago"] = pd.Series(
        rng.choice(
            ["debito", "credito", "efectivo", "transferencia"],
            size=len(boletas),
            p=[0.5, 0.3, 0.1, 0.1],
        ),
        dtype="str",
    )

    # --- Líneas de boleta ---
    n_lineas = rng.integers(1, 5, size=len(boletas))
    lineas = boletas.loc[boletas.index.repeat(n_lineas)].reset_index(drop=True)
    lineas["linea"] = lineas.groupby("id_boleta").cumcount().add(1).astype("int64")

    lluvia = (lineas["precipitacion_mm"].to_numpy() > 1.0).astype(float)
    frio = np.clip((16 - lineas["temp_max"].to_numpy()) / 8, 0, None)
    calor = np.clip((lineas["temp_max"].to_numpy() - 24) / 6, 0, None)
    pesos_cat = {
        "lluvia": 0.4 + 3.0 * lluvia,
        "abrigo": 0.8 + 1.5 * frio,
        "verano": 0.6 + 1.6 * calor,
        "despensa": np.full(len(lineas), 2.0),
        "hogar": np.full(len(lineas), 1.0),
    }
    matriz = np.column_stack(list(pesos_cat.values()))
    matriz = matriz / matriz.sum(axis=1, keepdims=True)
    acumulada = matriz.cumsum(axis=1)
    sorteo = rng.random(len(lineas))[:, None]
    categoria = np.array(list(pesos_cat))[(sorteo > acumulada).sum(axis=1)]

    id_producto = np.empty(len(lineas), dtype=object)
    for cat in pesos_cat:
        idx = np.flatnonzero(categoria == cat)
        opciones = PRODUCTOS.loc[PRODUCTOS["categoria"] == cat, "id_producto"].to_numpy()
        id_producto[idx] = rng.choice(opciones, size=len(idx))
    lineas["id_producto"] = pd.Series(id_producto, dtype="str")

    precio = lineas["id_producto"].map(PRODUCTOS.set_index("id_producto")["precio_lista"])
    seg_linea = lineas["id_cliente"].map(clientes.set_index("id_cliente")["segmento_real"])
    mult = seg_linea.map({s: v[2] for s, v in _SEGMENTOS.items()}).fillna(1.0).to_numpy()
    lineas["cantidad"] = np.maximum(1, rng.poisson(0.6 * mult)).astype("int64")
    lineas["precio_unitario"] = precio.to_numpy().astype("int64")
    lineas["descuento_pct"] = rng.choice([0, 0, 0, 5, 10, 20], size=len(lineas)).astype("int64")

    ventas = lineas[
        [
            "id_boleta",
            "linea",
            "fecha",
            "id_tienda",
            "id_cliente",
            "id_producto",
            "cantidad",
            "precio_unitario",
            "descuento_pct",
            "medio_pago",
        ]
    ].reset_index(drop=True)

    return {
        "tiendas": TIENDAS.copy(),
        "productos": PRODUCTOS.copy(),
        "clientes": clientes,
        "ventas": ventas,
    }


def ensuciar(ventas: pd.DataFrame, semilla: int = SEMILLA) -> tuple[pd.DataFrame, dict[str, int]]:
    """Siembra errores conocidos en una tabla de ventas limpia.

    Errores sembrados (los conteos se devuelven para autocorregir):

    - ``duplicados``: filas repetidas exactas (doble carga de un archivo).
    - ``cantidad_nula`` / ``precio_nulo``: celdas vacías.
    - ``cantidad_imposible``: cantidades de 999 (error de digitación).
    - ``precio_negativo``: precios unitarios negativos.
    - ``fecha_ddmmyyyy``: fechas escritas ``dd/mm/aaaa`` en vez de ISO.
    - ``medio_pago`` queda con mayúsculas, tildes y espacios inconsistentes.

    Returns:
        ``(ventas_sucias, registro)``; ``ventas_sucias`` tiene ``fecha`` como texto.
    """
    rng = np.random.default_rng(semilla)
    sucia = ventas.copy()
    n = len(sucia)
    registro: dict[str, int] = {}

    def _elegir(fraccion: float, disponibles: np.ndarray) -> np.ndarray:
        k = max(1, int(round(fraccion * n)))
        return rng.choice(disponibles, size=k, replace=False)

    libres = np.arange(n)
    idx_cant_nula = _elegir(0.010, libres)
    libres = np.setdiff1d(libres, idx_cant_nula)
    idx_cant_999 = _elegir(0.001, libres)
    libres = np.setdiff1d(libres, idx_cant_999)
    idx_precio_nulo = _elegir(0.005, libres)
    libres = np.setdiff1d(libres, idx_precio_nulo)
    idx_precio_neg = _elegir(0.0005, libres)

    sucia["cantidad"] = sucia["cantidad"].astype("float64")
    sucia["precio_unitario"] = sucia["precio_unitario"].astype("float64")
    sucia.loc[idx_cant_nula, "cantidad"] = np.nan
    sucia.loc[idx_cant_999, "cantidad"] = 999.0
    sucia.loc[idx_precio_nulo, "precio_unitario"] = np.nan
    sucia.loc[idx_precio_neg, "precio_unitario"] *= -1
    registro["cantidad_nula"] = len(idx_cant_nula)
    registro["cantidad_imposible"] = len(idx_cant_999)
    registro["precio_nulo"] = len(idx_precio_nulo)
    registro["precio_negativo"] = len(idx_precio_neg)

    # Fechas: ISO salvo un 3 % en dd/mm/aaaa.
    # Se arma en un arreglo de objetos: en pandas 2.2 (Colab) asignar por posición sobre
    # una Serie de dtype str con pyarrow falla con "assignment destination is read-only".
    texto_fecha = sucia["fecha"].dt.strftime("%Y-%m-%d").to_numpy(dtype=object, copy=True)
    idx_fecha = _elegir(0.03, np.arange(n))
    texto_fecha[idx_fecha] = (
        sucia["fecha"].iloc[idx_fecha].dt.strftime("%d/%m/%Y").to_numpy(dtype=object)
    )
    sucia["fecha"] = como_texto(pd.Series(texto_fecha, index=sucia.index))
    registro["fecha_ddmmyyyy"] = len(idx_fecha)

    # Texto inconsistente en medio de pago.
    variantes = {
        "debito": ["debito", "Débito", "DEBITO ", " débito"],
        "credito": ["credito", "Crédito", "CREDITO"],
        "efectivo": ["efectivo", "Efectivo "],
        "transferencia": ["transferencia", "Transf."],
    }
    sucia["medio_pago"] = [
        variantes[m][rng.integers(len(variantes[m]))] for m in sucia["medio_pago"].to_numpy()
    ]
    sucia["medio_pago"] = como_texto(sucia["medio_pago"])

    # Duplicados exactos al final (doble carga), luego se barajan.
    idx_dup = _elegir(0.015, np.arange(n))
    sucia = pd.concat([sucia, sucia.iloc[idx_dup]], ignore_index=True)
    registro["duplicados"] = len(idx_dup)
    sucia = sucia.sample(frac=1.0, random_state=semilla).reset_index(drop=True)
    return sucia, registro
