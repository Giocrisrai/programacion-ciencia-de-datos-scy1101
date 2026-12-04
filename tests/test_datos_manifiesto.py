import json

from scy1101.integridad import verificar_manifiesto
from scy1101.rutas import RAIZ


def test_datos_versionados_coinciden_con_el_manifiesto():
    base = RAIZ / "datos"
    manifiesto = json.loads((base / "MANIFEST.json").read_text(encoding="utf-8"))
    assert len(manifiesto) == 6
    assert verificar_manifiesto(manifiesto, base) == []
