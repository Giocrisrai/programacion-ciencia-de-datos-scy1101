import json

from proyecto_ds.config import RAIZ
from proyecto_ds.ingesta import sha256


def test_datos_crudos_coinciden_con_el_manifiesto():
    base = RAIZ / "datos"
    manifiesto = json.loads((base / "MANIFEST.json").read_text(encoding="utf-8"))
    assert manifiesto, "El manifiesto no puede estar vacío."
    for relativa, esperado in manifiesto.items():
        assert sha256(base / relativa) == esperado["sha256"], f"{relativa} cambió"
