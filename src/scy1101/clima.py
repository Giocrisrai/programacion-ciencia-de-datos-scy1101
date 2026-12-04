"""Cliente de la API histórica de Open-Meteo con caché en disco y modo sin red.

Open-Meteo (https://open-meteo.com) entrega datos meteorológicos bajo **CC BY 4.0** y no
pide llave. El cliente enseña tres prácticas de integración (IL3.1):

1. **Caché**: la misma consulta no se repite contra el servidor; se guarda el JSON crudo
   con un nombre derivado de los parámetros (``sha256`` de la consulta).
2. **Reintentos y tiempo límite**: ``httpx.HTTPTransport(retries=...)`` reintenta errores de
   conexión; ``timeout`` evita que un notebook quede colgado.
3. **Fixture sin red**: con ``SCY1101_SIN_RED=1`` (CI, sala sin internet) se leen las
   respuestas reales guardadas en ``datos/fixtures/open_meteo/``. Mismo formato, mismo código.
"""

from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

from scy1101.rutas import FIXTURES

URL_ARCHIVO = "https://archive-api.open-meteo.com/v1/archive"
VARIABLES_DIARIAS = ("temperature_2m_max", "temperature_2m_min", "precipitation_sum")

#: Coordenadas de las ciudades que usa el curso (centro aproximado).
CIUDADES: dict[str, tuple[float, float]] = {
    "santiago": (-33.45, -70.66),
    "valparaiso": (-33.05, -71.62),
    "concepcion": (-36.83, -73.05),
}

#: Renombre de columnas de la API (inglés) a nombres del curso.
RENOMBRE = {
    "time": "fecha",
    "temperature_2m_max": "temp_max",
    "temperature_2m_min": "temp_min",
    "precipitation_sum": "precipitacion_mm",
}


def sin_red() -> bool:
    """``True`` si la variable de entorno ``SCY1101_SIN_RED`` pide trabajar sin red."""
    return os.environ.get("SCY1101_SIN_RED", "").strip().lower() in {"1", "true", "si", "sí"}


@dataclass
class ClienteOpenMeteo:
    """Cliente mínimo y honesto para la API histórica de Open-Meteo.

    Args:
        carpeta_cache: dónde guardar las respuestas JSON. ``None`` desactiva la caché.
        offline: si es ``True`` nunca se usa la red y se leen fixtures. Por defecto se
            decide con :func:`sin_red`.
        reintentos: reintentos de conexión del transporte ``httpx``.
        timeout: segundos máximos por solicitud.
    """

    carpeta_cache: Path | None = None
    offline: bool = field(default_factory=sin_red)
    reintentos: int = 3
    timeout: float = 20.0
    solicitudes_a_red: int = field(default=0, init=False)

    def _parametros(self, ciudad: str, inicio: str, fin: str) -> dict[str, str | float]:
        if ciudad not in CIUDADES:
            raise KeyError(f"Ciudad desconocida: {ciudad!r}. Opciones: {sorted(CIUDADES)}")
        latitud, longitud = CIUDADES[ciudad]
        return {
            "latitude": latitud,
            "longitude": longitud,
            "start_date": inicio,
            "end_date": fin,
            "daily": ",".join(VARIABLES_DIARIAS),
            "timezone": "America/Santiago",
        }

    @staticmethod
    def _clave(parametros: dict) -> str:
        texto = json.dumps(parametros, sort_keys=True)
        return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:16]

    def _desde_fixture(self, ciudad: str, inicio: str, fin: str) -> dict:
        ruta = FIXTURES / "open_meteo" / f"{ciudad}_2025.json"
        if not ruta.exists():
            raise FileNotFoundError(f"No hay fixture para {ciudad!r} en {ruta}")
        datos = json.loads(ruta.read_text(encoding="utf-8"))
        fechas = datos["daily"]["time"]
        if inicio < fechas[0] or fin > fechas[-1]:
            raise ValueError(
                f"Sin red solo hay datos entre {fechas[0]} y {fechas[-1]}; pediste {inicio}..{fin}."
            )
        indices = [i for i, f in enumerate(fechas) if inicio <= f <= fin]
        datos["daily"] = {k: [v[i] for i in indices] for k, v in datos["daily"].items()}
        return datos

    def _desde_red(self, parametros: dict) -> dict:
        import httpx  # importación tardía: sin red no hace falta

        transporte = httpx.HTTPTransport(retries=self.reintentos)
        with httpx.Client(transport=transporte, timeout=self.timeout) as cliente:
            respuesta = cliente.get(URL_ARCHIVO, params=parametros)
            respuesta.raise_for_status()
            self.solicitudes_a_red += 1
            return respuesta.json()

    def diario_json(self, ciudad: str, inicio: str, fin: str) -> dict:
        """Respuesta JSON cruda (formato Open-Meteo) para una ciudad y un rango de fechas."""
        if self.offline:
            return self._desde_fixture(ciudad, inicio, fin)
        parametros = self._parametros(ciudad, inicio, fin)
        ruta_cache = None
        if self.carpeta_cache is not None:
            ruta_cache = Path(self.carpeta_cache) / f"{ciudad}_{self._clave(parametros)}.json"
            if ruta_cache.exists():
                return json.loads(ruta_cache.read_text(encoding="utf-8"))
        datos = self._desde_red(parametros)
        if ruta_cache is not None:
            ruta_cache.parent.mkdir(parents=True, exist_ok=True)
            ruta_cache.write_text(json.dumps(datos), encoding="utf-8")
        return datos

    def diario(self, ciudad: str, inicio: str, fin: str) -> pd.DataFrame:
        """Clima diario como DataFrame ordenado (una fila por fecha)."""
        return json_a_dataframe(self.diario_json(ciudad, inicio, fin), ciudad)


def json_a_dataframe(datos: dict, ciudad: str) -> pd.DataFrame:
    """Convierte la respuesta de Open-Meteo en una tabla ordenada (tidy).

    Columnas: ``ciudad, fecha, temp_max, temp_min, precipitacion_mm``.
    """
    tabla = pd.DataFrame(datos["daily"]).rename(columns=RENOMBRE)
    tabla["fecha"] = pd.to_datetime(tabla["fecha"])
    tabla.insert(0, "ciudad", ciudad)
    return tabla[["ciudad", "fecha", "temp_max", "temp_min", "precipitacion_mm"]]


def clima_2025_sin_red() -> pd.DataFrame:
    """Clima diario 2025 de las tres ciudades del curso, leído solo de los fixtures."""
    cliente = ClienteOpenMeteo(offline=True)
    partes = [cliente.diario(c, "2025-01-01", "2025-12-31") for c in CIUDADES]
    return pd.concat(partes, ignore_index=True)
