# Revision interactiva del paper

Flujo pedido por el autor (2026-12-03) para revisar sus comentarios en rondas:

1. El autor anota el PDF a mano (colores y texto) y lo pasa por el chat.
2. Claude transcribe cada marca y arma una ronda: `rondaN.json` (items) y
   `rondaN/img/` (recortes de la anotacion). El generador de la ronda 1 es
   `ronda1_generar.py` (recibe `MAIN_FINAL.tex`, la carpeta con las paginas
   renderizadas `h-XX.png` a 220 dpi y esta carpeta).
3. `python3 tools/revision_app/empaquetar.py docs/revision/rondaN.json salida.zip`
   genera el .zip con la app (abrir `index.html`, sin internet).
4. El autor responde en la app y genera `respuestas_rondaN.txt`; lo pasa
   por el chat. El bloque final del .txt es JSON con, por item:
   `estado` (aplicar, editar, otra, no, pendiente, explica, ok, desacuerdo,
   responder), `opcion` (0 = propuesta principal, 1 = opcion B...),
   `comentario` y `texto` (solo con `editar`: el LaTeX final a usar).
5. Claude aplica lo aprobado en `MAIN_FINAL.tex` (con `original` y
   `propuesta` de cada item, y sus `extras`), deja el texto anterior en
   `\old{}` cuando corresponde, y arma la ronda siguiente con lo que quedo
   (otra, explica, pendiente, desacuerdo, respuestas a preguntas).

## Formato de un item (`rondaN.json`)

- `id`, `pag` (pagina del PDF anotado), `seccion`, `tipo` (cambio,
  eliminar, mover, pregunta, info).
- `marca`: lo que escribio el autor; `entendi`: interpretacion de Claude.
- `original`: texto exacto del `.tex` (para buscar y reemplazar);
  `propuesta`: texto nuevo (vacio = borrar); `opciones`: alternativas
  `{titulo, texto}`; `extras`: otros cambios que van con el item
  `{donde, original, propuesta}`; `ver_antes`/`ver_despues`: ecuacion en
  KaTeX para mostrarla renderizada; `nota`: explicacion; `imgs`: recortes.

Campos opcionales de la ronda (no del item): `titulo_marca` y
`titulo_entendi` cambian los rotulos "Tu comentario en el PDF" y "Como lo
entendi" cuando la ronda no viene de anotaciones del autor (ronda 3: recortes).
