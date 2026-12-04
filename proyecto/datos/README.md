# Datos del proyecto

| Archivo | Fuente | Licencia | Fecha de obtención | Notas |
|---|---|---|---|---|
| `crudos/ejemplo_pinguinos.csv` | Palmer Penguins (Gorman et al., 2014) | CC0 1.0 | 2026-12 | Ejemplo de la plantilla: reemplazar |

Reglas: solo datos pequeños y con licencia que permita redistribuir. Si un archivo es
grande o restringido, no se versiona: se documenta cómo descargarlo y su SHA-256 en
`MANIFEST.json`. Tras cambiar un archivo a propósito, recalculen la huella:

```bash
uv run python -c "import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest())" datos/crudos/ARCHIVO.csv
```
