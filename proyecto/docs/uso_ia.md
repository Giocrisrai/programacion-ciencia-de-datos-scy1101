# Registro de uso de asistentes de IA

Política del curso: `docs/uso_ia.md` del repositorio de la asignatura. Resumen: se permite
usar asistentes, **se declara siempre**, y cada integrante debe poder explicar y modificar
en vivo todo el código que entrega, lo haya escrito un asistente o no.

| Fecha | Integrante | Herramienta | Para qué (prompt resumido) | Qué verifiqué y cómo | Qué cambié de la respuesta |
|---|---|---|---|---|---|
| | | | | | |

Ejemplo de una fila bien hecha:

| 2027-04-10 | A. Pérez | asistente en el editor | "función que lea la API de clima con reintentos" | Ejecuté el test con transporte simulado; revisé la documentación de httpx: `retries` solo reintenta errores de conexión, no 500 | Agregué `raise_for_status()` y la caché; quité un parámetro inventado (`backoff=`) que no existe |
