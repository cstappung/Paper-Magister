"""Aplica en MAIN_FINAL.tex los items aprobados de una ronda de revision.

Uso:
    python3 docs/revision/aplicar.py MAIN_FINAL.tex docs/revision/rondaN.json respuestas_rondaN.txt [--saltar ID,ID]

Reglas:
- estado "aplicar": usa la propuesta (u opcion elegida); "editar": usa el
  texto del autor. Los demas estados no tocan el .tex.
- Se aplican tambien los `extras` del item.
- El texto anterior queda en \\old{} al final del parrafo (texto) o como
  comentario (% ANTES ...) cuando tiene ecuaciones o entornos, para no
  duplicar labels si el autor vuelve a mostrar los \\old.
- Los items cuyo original es una palabra corta repetida (renombres globales)
  se aplican al final con reemplazo total; se marcan con "global": true.
"""
import json, re, sys

def cargar_respuestas(path):
    t = open(path, encoding='utf-8').read()
    m = '=== DATOS PARA CLAUDE (no editar debajo de esta linea) ==='
    return json.loads(t[t.index(m) + len(m):])['respuestas']

def texto_elegido(it, r):
    if r['estado'] == 'editar':
        return r.get('texto') or ''
    o = r.get('opcion') or 0
    return it['opciones'][o - 1]['texto'] if o else it['propuesta']

def es_codigo(t):
    # entornos, o matematica suelta (sin $) que no se puede mostrar en texto
    if re.search(r'\\begin\{|\\label\{|\\end\{|\\caption\{|&', t):
        return True
    return '$' not in t and bool(re.search(r'\\(sqrt|sum|frac|big|left|mathbf|int)', t))

def nuevo_es_reescritura(it):
    # una frase corta que solo se extiende (p. ej. un ancla para agregar texto) no necesita \\old
    return not it.get('propuesta', '').startswith(it.get('original', '\x00'))

def insertar_old(s, k, it, viejo):
    """Inserta el texto anterior despues de la posicion k (fin del texto nuevo)."""
    if not viejo.strip() or it.get('sin_old') or len(viejo.split()) < 8 and not nuevo_es_reescritura(it):
        return s
    if es_codigo(viejo):
        com = '\n'.join('% ' + l for l in viejo.strip().split('\n'))
        bloque = '\n%% ANTES (%s, ronda %s):\n%s\n' % (it['id'], it.get('_ronda', '?'), com)
        j = s.find('\n', k)
        return s[:j] + bloque.rstrip('\n') + s[j:]
    j = s.find('\n\n', k)
    if j < 0:
        j = len(s)
    return s[:j] + '\n\\old{[%s] %s}' % (it['id'], viejo.strip()) + s[j:]

def aplicar(tex, ronda, resp, saltar=()):
    s = open(tex, encoding='utf-8').read()
    d = json.load(open(ronda, encoding='utf-8'))
    R = cargar_respuestas(resp)
    hechos, globales, faltan = [], [], []
    for it in d['items']:
        it['_ronda'] = d['ronda']
        r = R.get(it['id'])
        if not r or r.get('estado') not in ('aplicar', 'editar') or it['id'] in saltar:
            continue
        if it['tipo'] not in ('cambio', 'eliminar', 'mover') and not it.get('propuesta'):
            continue
        if it.get('global'):
            globales.append((it, r)); continue
        nuevo = texto_elegido(it, r)
        if s.count(it['original']) != 1:
            faltan.append((it['id'], s.count(it['original']))); continue
        k = s.index(it['original'])
        s = s[:k] + nuevo + s[k + len(it['original']):]
        s = insertar_old(s, k + len(nuevo), it, it['original'])
        for x in it.get('extras', []):
            if not x['original']:
                continue
            if s.count(x['original']) != 1:
                faltan.append((it['id'] + ' extra', s.count(x['original']))); continue
            s = s.replace(x['original'], x['propuesta'])
        hechos.append(it['id'])
    for it, r in globales:
        s = s.replace(it['original'], texto_elegido(it, r))
        hechos.append(it['id'])
    open(tex, 'w', encoding='utf-8').write(s)
    return hechos, faltan

if __name__ == '__main__':
    saltar = ()
    if '--saltar' in sys.argv:
        saltar = tuple(sys.argv[sys.argv.index('--saltar') + 1].split(','))
    h, f = aplicar(sys.argv[1], sys.argv[2], sys.argv[3], saltar)
    print('aplicados:', ' '.join(h))
    print('no encontrados:', f)
