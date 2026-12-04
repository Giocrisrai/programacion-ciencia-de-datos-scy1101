from streamlit.testing.v1 import AppTest

from proyecto_ds.config import RAIZ


def test_dashboard_carga_sin_errores():
    app = AppTest.from_file(str(RAIZ / "src" / "proyecto_ds" / "dashboard.py"), default_timeout=60)
    app.run()
    assert not app.exception
    assert app.metric[0].value == "342"
