# Registro de decisiones

Cada decisión que cambia los datos o el modelo queda aquí, con su porqué. Es la base para
defender el trabajo: "¿por qué eliminaron esas filas?" se responde con esta tabla.

| # | Fecha | Decisión | Alternativas consideradas | Por qué | Filas/columnas afectadas | Quién |
|---|---|---|---|---|---|---|
| 1 | 2027-03 | Eliminar duplicados exactos | Conservarlos | Son doble carga, no observaciones nuevas | 0 en el ejemplo | |
| 2 | 2027-03 | `sex` faltante → `"desconocido"` | Imputar la moda; eliminar la fila | Imputar inventa un dato; eliminar pierde 9 filas con medidas válidas | 9 | |
| 3 | 2027-03 | Imputar medidas **dentro** del Pipeline | Imputar antes de partir | Imputar antes filtra información del conjunto de prueba | — | |
