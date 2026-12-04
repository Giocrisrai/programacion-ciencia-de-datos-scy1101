from proyecto_ds.config import CATEGORICAS, NUMERICAS
from proyecto_ds.limpieza import limpiar
from proyecto_ds.modelo import cargar, guardar


def test_el_modelo_supera_un_umbral_razonable(entrenado):
    _, metricas = entrenado
    assert metricas["f1_macro_cv"] > 0.95
    assert metricas["f1_macro_prueba"] > 0.95


def test_guardar_y_cargar_da_las_mismas_predicciones(entrenado, crudo, tmp_path):
    modelo, metricas = entrenado
    ruta = tmp_path / "modelo.joblib"
    guardar(modelo, metricas, ruta)
    X = limpiar(crudo)[NUMERICAS + CATEGORICAS]
    assert (cargar(ruta).predict(X) == modelo.predict(X)).all()
    assert ruta.with_suffix(".json").exists()
