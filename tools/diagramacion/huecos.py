# Reporta el espacio libre al pie de cada columna de un PDF (lineas de 12 pt).
# Uso: python3 tools/diagramacion/huecos.py paper.pdf   (sirve para detectar columnas cortas)
import re, subprocess, sys
pdf = sys.argv[1]
x = subprocess.run(['pdftotext', '-bbox', pdf, '-'], capture_output=True, text=True).stdout
pags = x.split('<page ')[1:]
for n, p in enumerate(pags, 1):
    izq = der = 0
    for m in re.finditer(r'xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)"', p):
        x0, y0, x1, y1 = map(float, m.groups())
        if y0 < 50: continue          # encabezado
        if x1 < 310: izq = max(izq, y1)
        elif x0 > 300: der = max(der, y1)
    fondo = 740
    print('p%-2d  izq libre %4.1f lineas   der libre %4.1f lineas' % (n, (fondo-izq)/12, (fondo-der)/12))
