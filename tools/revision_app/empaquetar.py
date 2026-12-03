"""Empaqueta una ronda de revision en un .zip listo para abrir (index.html).

Uso:
    python3 tools/revision_app/empaquetar.py docs/revision/ronda1.json salida.zip

Toma la app (index.html, app.js, app.css, vendor/) de esta carpeta, escribe
datos.js con los items de la ronda y agrega los recortes de img/ que estan
junto al .json (docs/revision/rondaN/img).
"""
import json, os, sys, zipfile

AQUI = os.path.dirname(os.path.abspath(__file__))
LEEME = """Revision del paper - Ronda {r}

1. Descomprime esta carpeta y abre index.html con doble clic (Chrome, Edge,
   Firefox o Safari). No necesita internet.
2. Para cada punto veras tu comentario del PDF, como lo entendi, el texto de
   antes y el de despues, con los cambios marcados. Responde con los botones:
   Aplicar, Aplicar con cambios (puedes editar el texto), Proponer otra cosa,
   No cambiar, Explicame mas o Dejar pendiente. El comentario es opcional.
3. Tus respuestas se guardan solas en el navegador, asi que puedes cerrar y
   seguir despues (en el mismo navegador).
4. Al terminar, pulsa "Generar archivo para Claude": se descarga
   respuestas_ronda{r}.txt. Pasamelo en el chat y aplico los cambios.
"""

def main(ronda_json, salida):
    datos = json.load(open(ronda_json))
    base = os.path.join(os.path.dirname(os.path.abspath(ronda_json)), 'ronda%d' % datos['ronda'])
    raiz = 'revision_ronda%d/' % datos['ronda']
    with zipfile.ZipFile(salida, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in ('index.html', 'app.js', 'app.css'):
            z.write(os.path.join(AQUI, f), raiz + f)
        for d, _, fs in os.walk(os.path.join(AQUI, 'vendor')):
            for f in fs:
                p = os.path.join(d, f)
                z.write(p, raiz + os.path.relpath(p, AQUI))
        img = os.path.join(base, 'img')
        for f in sorted(os.listdir(img)) if os.path.isdir(img) else []:
            z.write(os.path.join(base, 'img', f), raiz + 'img/' + f)
        z.writestr(raiz + 'datos.js', 'window.RONDA = ' + json.dumps(datos, ensure_ascii=False) + ';\n')
        z.writestr(raiz + 'LEEME.txt', LEEME.format(r=datos['ronda']))
    print('zip:', salida, '(%d items)' % len(datos['items']))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
