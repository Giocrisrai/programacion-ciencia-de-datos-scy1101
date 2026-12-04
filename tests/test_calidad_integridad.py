import numpy as np
import pandas as pd
import pandera.pandas as pa
import pytest

from scy1101 import calidad, datos, esquemas, integridad


def test_informe_calidad_cuenta_nulos():
    tabla = pd.DataFrame({"a": [1.0, np.nan, 3.0, np.nan], "b": list("xyzx")})
    informe = calidad.informe_calidad(tabla)
    assert informe.loc["a", "nulos"] == 2
    assert informe.loc["a", "pct_nulos"] == 50.0
    assert informe.loc["b", "distintos"] == 3
    assert informe.index[0] == "a"


def test_outliers_iqr_y_mad_marcan_el_extremo():
    serie = pd.Series([10, 11, 9, 10, 12, 10, 11, 500.0])
    assert calidad.outliers_iqr(serie).tolist() == [False] * 7 + [True]
    assert calidad.outliers_mad(serie).tolist() == [False] * 7 + [True]


def test_outliers_mad_con_mad_cero_no_marca():
    assert not calidad.outliers_mad(pd.Series([5.0] * 10)).any()


def test_normalizar_texto():
    serie = pd.Series([" Débito ", "DEBITO", "debito", None])
    resultado = calidad.normalizar_texto(serie)
    assert resultado.iloc[:3].tolist() == ["debito"] * 3
    assert pd.isna(resultado.iloc[3])


def test_parsear_fechas_mixtas_no_adivina():
    serie = pd.Series(["2025-04-03", "03/04/2025", "2025/13/40"])
    resultado = calidad.parsear_fechas_mixtas(serie)
    assert resultado.iloc[0] == pd.Timestamp("2025-04-03")
    assert resultado.iloc[1] == pd.Timestamp("2025-04-03")  # 3 de abril, formato chileno
    assert pd.isna(resultado.iloc[2])


def test_sha256_y_manifiesto_detectan_cambios(tmp_path):
    archivo = tmp_path / "a.csv"
    archivo.write_text("x,y\n1,2\n")
    manifiesto = integridad.crear_manifiesto([archivo], tmp_path)
    assert integridad.verificar_manifiesto(manifiesto, tmp_path) == []
    archivo.write_text("x,y\n1,3\n")
    assert integridad.verificar_manifiesto(manifiesto, tmp_path) == ["modificado: a.csv"]
    archivo.unlink()
    assert integridad.verificar_manifiesto(manifiesto, tmp_path) == ["falta: a.csv"]


def test_sha256_conocido(tmp_path):
    archivo = tmp_path / "vacio.txt"
    archivo.write_bytes(b"")
    assert integridad.sha256_archivo(archivo).startswith("e3b0c44298fc1c14")


def test_huella_dataframe_es_sensible_al_contenido():
    a = pd.DataFrame({"x": [1, 2, 3]})
    assert integridad.huella_dataframe(a) == integridad.huella_dataframe(a.copy())
    assert integridad.huella_dataframe(a) != integridad.huella_dataframe(a.assign(x=[1, 2, 4]))


def test_registro_procedencia():
    registro = integridad.RegistroProcedencia(fuente="prueba", licencia="CC0")
    tabla = pd.DataFrame({"x": [1, 1, 2]})
    registro.registrar("dedup", "drop_duplicates", tabla, tabla.drop_duplicates())
    fila = registro.como_tabla().iloc[0]
    assert (fila["filas_antes"], fila["filas_despues"]) == (3, 2)
    assert '"fuente": "prueba"' in registro.a_json()


def test_esquema_ventas_acepta_limpio_y_rechaza_sucio():
    retail = datos.generar_retail(n_clientes=200, boletas_por_dia=2)
    esquemas.ESQUEMA_VENTAS.validate(retail["ventas"], lazy=True)
    sucia, _ = datos.ensuciar(retail["ventas"])
    with pytest.raises(pa.errors.SchemaErrors) as error:
        esquemas.ESQUEMA_VENTAS.validate(sucia, lazy=True)
    columnas = set(error.value.failure_cases["column"].dropna())
    assert {"cantidad", "precio_unitario", "medio_pago"} <= columnas


def test_esquemas_pinguinos_y_clima():
    from scy1101.clima import clima_2025_sin_red

    esquemas.ESQUEMA_PINGUINOS.validate(datos.cargar_pinguinos())
    esquemas.ESQUEMA_CLIMA.validate(clima_2025_sin_red())


def test_como_texto_conserva_faltantes():
    from scy1101._texto import como_texto

    resultado = como_texto(pd.Series(["a", None, float("nan")], dtype=object))
    assert resultado.iloc[0] == "a"
    assert resultado.iloc[1:].isna().all()
