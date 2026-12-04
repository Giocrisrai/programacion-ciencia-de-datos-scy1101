# Datos del curso

Todo lo que está en esta carpeta es abierto, pequeño y se puede redistribuir. Las huellas
SHA-256 de cada archivo están en [`MANIFEST.json`](MANIFEST.json) y un test
(`tests/test_datos_manifiesto.py`) verifica que coincidan: si un archivo cambia, CI falla.

| Archivo | Origen | Licencia | Filas | Uso en el curso |
|---|---|---|---|---|
| `abiertos/pinguinos.csv` | Palmer Penguins (Gorman, Williams y Fraser, 2014), vía el paquete `palmerpenguins` de Horst, Hill y Gorman | **CC0 1.0** | 344 | EA1 (primeros pasos, esquemas), EA2 (no supervisado) |
| `abiertos/bank_marketing.csv` | UCI Machine Learning Repository, *Bank Marketing* (Moro, Rita y Cortez, 2014), archivo `bank.csv` (muestra del 10 %), [doi:10.24432/C5K306](https://doi.org/10.24432/C5K306) | **CC BY 4.0** | 4.521 | EA2: clasificación desbalanceada y fuga (`duration`) |
| `abiertos/bicicletas_dia.csv` | UCI Machine Learning Repository, *Bike Sharing* (Fanaee-T y Gama, 2013), archivo `day.csv`, [doi:10.24432/C5W894](https://doi.org/10.24432/C5W894) | **CC BY 4.0** | 731 | EA1 (series, ventanas), EA2 (regresión) |
| `fixtures/open_meteo/*_2025.json` | [Open-Meteo](https://open-meteo.com/) Historical Weather API, respuesta diaria 2025 de Santiago, Valparaíso y Concepción (descargada el 2026-12-03; se quitó solo el campo `generationtime_ms`) | **CC BY 4.0** (datos meteorológicos; atribución: "Weather data by Open-Meteo.com") | 365 × 3 | EA3: API REST sin red en CI y en salas sin internet |

Ningún archivo es copia de material institucional: son fuentes públicas citadas arriba.

## Retail sintético "Tiendas Andes"

No es un archivo: lo genera `scy1101.datos.generar_retail(semilla=2027)` (≈114.000 líneas de
boleta de 2025, 6 tiendas ficticias en 3 ciudades, 24 productos, 1.500 clientes). La demanda
de las categorías *lluvia*, *abrigo* y *verano* depende del clima real de los fixtures de
Open-Meteo, así que al cruzar ventas con la API (notebook 12) aparece una relación real.
`scy1101.datos.ensuciar` siembra errores conocidos (duplicados, nulos, cantidades
imposibles, fechas en dos formatos, texto inconsistente) y devuelve cuántos sembró.

Licencia del retail sintético: la misma del código (MIT) y del material (CC BY-NC-SA 4.0).

## Regenerar los fixtures de clima (con red)

```bash
uv run python -c "from scy1101.clima import ClienteOpenMeteo; print(ClienteOpenMeteo(offline=False).diario('santiago', '2025-01-01', '2025-12-31').head())"
```

Si se reemplazan los JSON, recalcular `MANIFEST.json` con las funciones de
`scy1101.integridad` (las mismas del notebook 06):

```bash
uv run python -c "from scy1101.integridad import crear_manifiesto, guardar_manifiesto; from scy1101.rutas import RAIZ; d = RAIZ / 'datos'; guardar_manifiesto(crear_manifiesto(sorted((d / 'abiertos').glob('*.csv')) + sorted((d / 'fixtures').rglob('*.json')), d), d / 'MANIFEST.json')"
```
