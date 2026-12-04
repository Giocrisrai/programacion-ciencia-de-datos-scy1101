# Uso de asistentes de IA en SCY1101

Los asistentes de código (en el editor, en el navegador o en la terminal) son parte del
trabajo profesional en 2027. En este curso **se pueden usar**, con tres condiciones que no
se negocian.

## Las tres condiciones

1. **Se declara siempre.** Cada uso que aporte código, texto o análisis entregado queda en
   `docs/uso_ia.md` del proyecto: fecha, quién, herramienta, para qué, qué se verificó y qué
   se cambió. No declarar es lo mismo que presentar trabajo ajeno como propio.
2. **Quien entrega, responde.** En cada defensa se pide explicar y modificar en vivo un
   fragmento elegido por el docente. "Lo generó el asistente" no es una respuesta.
3. **Nada sensible sale del equipo.** No se pegan en un asistente datos personales, datos de
   una organización con convenio de confidencialidad, claves ni tokens.

## Cómo usarlos bien

- **Primero la especificación, después el código.** Escribe el test (`pytest`) que describe
  lo que quieres y pídele al asistente que lo haga pasar. El test es tu criterio de
  aceptación; sin él, no sabes si la respuesta sirve.
- **Desconfía de las APIs.** Los asistentes mezclan versiones. Errores reales que verás en
  este curso: `app.run_server` (eliminado en Dash 3), `df["col"].fillna(..., inplace=True)`
  (no tiene efecto con Copy-on-Write en pandas 3), `engine.execute(...)` (no existe en
  SQLAlchemy 2), `KMeans` sin `n_init` explícito en ejemplos viejos, `LabelEncoder` para
  variables de entrada. Contrasta con la documentación oficial de la versión instalada
  (`uv run python -c "import pandas; print(pandas.__version__)"`).
- **Ejecuta antes de creer.** Un notebook que no corre de principio a fin en un kernel
  limpio no está terminado. Una cifra que no sale del código no va al informe.
- **Pide explicaciones, no solo código.** "¿Por qué `stratify=y`?" enseña más que
  "arregla esta celda".
- **Revisa licencias.** Si el asistente reproduce un bloque largo y reconocible de un
  repositorio, busca el original y respeta su licencia.

## Qué se considera falta

- Entregar código que el integrante no puede explicar en la defensa.
- Omitir el registro de uso de IA o falsearlo.
- Usar un asistente durante una evaluación individual donde se indicó que no se permite.
- Inventar cifras, referencias o resultados (con o sin asistente).

## Plantilla del registro

Está en `proyecto/docs/uso_ia.md`. Una fila bien hecha:

| Fecha | Integrante | Herramienta | Para qué | Qué verifiqué y cómo | Qué cambié |
|---|---|---|---|---|---|
| 2027-04-10 | A. Pérez | asistente en el editor | función que lea la API de clima con reintentos | test con transporte simulado; documentación de httpx: `retries` solo reintenta errores de conexión | agregué `raise_for_status()` y la caché; quité un parámetro inventado (`backoff=`) |
