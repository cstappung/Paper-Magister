# Construye docs/revision/ronda2.json: lo que quedo abierto de la ronda 1
# (explicar, proponer otra cosa, respuestas) y el dato del tamano de la LUT.
# Uso: python3 ronda2_generar.py <MAIN_FINAL.tex> <captura_tabla_LUT.png> <docs/revision>
import json, os, re, shutil, sys
from PIL import Image

TEX, CAP, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(TEX).read()

def _rx(m):
    return r'\s+'.join(re.escape(x) for x in m.split())
def seg(a, b=None):
    ms = list(re.finditer(_rx(a), s))
    assert len(ms) == 1, ('no unico', a, len(ms))
    i = ms[0].start()
    if b is None:
        return s[i:ms[0].end()]
    mb = re.compile(_rx(b)).search(s, i)
    assert mb, ('sin fin', b)
    return s[i:mb.end()]

IMG = os.path.join(OUT, 'ronda2', 'img')
os.makedirs(IMG, exist_ok=True)
def de_r1(nombre):
    shutil.copy(os.path.join(OUT, 'ronda1', 'img', nombre + '.jpg'), os.path.join(IMG, nombre + '.jpg'))
    return 'img/' + nombre + '.jpg'
Image.open(CAP).convert('RGB').save(os.path.join(IMG, 'LUT.jpg'), quality=85)

items = []
def item(**k):
    for c, v in (('opciones', []), ('nota', ''), ('original', ''), ('propuesta', ''), ('imgs', [])):
        k.setdefault(c, v)
    items.append(k)

# ------------------------------------------------------------------ I9
item(id='I9', pag=2, seccion='Introduction', tipo='cambio', imgs=[de_r1('I9')],
     marca='Ronda 1: "Verificar esto" (MP3C). Tu respuesta: "Como funciona este loop y todo por favor, a ver si vale ponerlo".',
     entendi='Explicar MP3C y decidir si se deja la cita.',
     original=seg('The third modifies a precomputed pattern in closed loop, as in model predictive pulse pattern control', '\\cite{geyer_mp3c,dorfling_gp3c}.'),
     propuesta=r"""The third modifies a precomputed pattern online, as in model predictive pulse pattern control, which shifts the switching instants of the OPP to track its optimal flux trajectory \cite{geyer_mp3c,dorfling_gp3c}.""",
     nota='Como funciona MP3C (Geyer 2012): el OPP de la tabla define una trayectoria optima del flujo del convertidor (la integral de la tension). En cada muestra el controlador mide el error entre el flujo real y esa trayectoria, y para corregirlo desplaza un poco los instantes de conmutacion que vienen dentro de un horizonte corto. El desplazamiento sale de un QP chico, y solo se aplica lo que cae en la muestra actual (horizonte deslizante). Asi se tiene control en lazo cerrado rapido sin perder el espectro del OPP. Dorfling 2022 (GP3C) lo generaliza con un modelo de pequena senal.\n\nPor que conviene dejarlo: es la referencia clasica de "modificar en linea un OPP precalculado", la misma familia que tu RT-OPP. Un revisor que conozca OPP la va a esperar. La diferencia con tu trabajo es que MP3C corrige el seguimiento (control de corriente o flujo), no recupera el cumplimiento armonico ni considera perdidas, y eso ya lo dice la frase final del parrafo ("None of these online schemes accounts for the converter losses...").\n\nLa propuesta solo agrega que hace (desplaza instantes para seguir la trayectoria). Si prefieres dejarla como estaba, marca "No cambiar".')

# ------------------------------------------------------------------ V3
item(id='V3', pag=6, seccion='II-B y V-B. Conjunto de armonicos', tipo='cambio', imgs=[de_r1('V3')],
     marca='Ronda 1: "n in N, n >= 5" marcado. Tu respuesta: "Eso, decir N_h con n distinto de 1, algo un poco mas formal".',
     entendi='Definir el conjunto de los armonicos sin la fundamental y sumar sobre el.',
     original=seg('\\sqrt{\\sum_{n\\in\\mathcal{N},\\,n\\geq5} \\left(\\hat{v}_n\\,g_n\\right)^2}'),
     propuesta=r"""\sqrt{\sum_{n\in\mathcal{H}} \left(\hat{v}_n\,g_n\right)^2}""",
     nota='Uso H y no N_h porque N_h ya es el numero de armonicos controlados (17) en la Seccion V y la Tabla IV. Abajo: la definicion y la misma suma en (12).',
     ver_antes=r"I_{TDD}=\frac{100\%}{I_{nom}}\sqrt{\sum_{n\in\mathcal{N},\,n\geq5}\left(\hat{v}_n\,g_n\right)^2}",
     ver_despues=r"I_{TDD}=\frac{100\%}{I_{nom}}\sqrt{\sum_{n\in\mathcal{H}}\left(\hat{v}_n\,g_n\right)^2},\qquad \mathcal{H}=\mathcal{N}\setminus\{1\}",
     extras=[
        {'donde': 'Definicion, despues de (2)',
         'original': seg('$\\mathcal{N}=\\{1,5,7,11,\\dots,49\\}$ is the set of odd, non-triplen orders', 'up to the 50th order.'),
         'propuesta': r"""$\mathcal{N}=\{1,5,7,11,\dots,49\}$ is the set of odd, non-triplen orders below the 50th, and $\mathcal{H}=\mathcal{N}\setminus\{1\}$ the set of its harmonic orders: triplen harmonics do not flow in the line currents of the three-wire connection, and IEEE~519 bounds the distortion up to the 50th order."""},
        {'donde': 'Ecuacion (12)',
         'original': seg('\\sqrt{\\sum_{\\substack{n\\in\\mathcal{N}\\\\ n\\geq5}}'),
         'propuesta': r"""\sqrt{\sum_{n\in\mathcal{H}}"""}])

# ------------------------------------------------------------------ V8
item(id='V8', pag=7, seccion='V-D. Local Quadratic Problem', tipo='eliminar', imgs=[de_r1('V8')],
     marca='Ronda 1: azul "Genial esto, solo revisar que estamos bien". Tu respuesta: "Lo que esta en azul arriba de eso quiero sacarlo, ve si hay que cambiar algo al sacarlo".',
     entendi='Sacar el parrafo marcado en azul (por que el paso minimiza sobre todo la conduccion). Si te referias a otra cosa, dimelo en "Proponer otra cosa".',
     original=seg('The quadratic residuals of \\eqref{eq:rt_fo} do not preserve the relative', 'remain close to those of the table.'),
     propuesta='',
     nota='Que cambia al sacarlo: el parrafo queda empezando en "Since the table already minimizes (7) and (8) at its nodes, the losses change little around them, and lambda_l mainly sets the trade-off...", que se sostiene solo. Nada mas en el paper cita esa explicacion. Lo unico que se pierde es la razon de que el paso en linea casi no mueva las perdidas de conmutacion; si un revisor pregunta, se puede recuperar. No hace falta otro cambio.')

# ------------------------------------------------------------------ VI5 (confirmar)
item(id='VI5', pag=9, seccion='VI-D. Loss Comparison', tipo='info', imgs=[de_r1('VI5')],
     marca='Ronda 1, tu respuesta: "Me gustaria que lo llames SV-GDPWM y expliques que en el fondo es una adaptacion del que propone el paper, pero generalizado por mi, por eso el SV que le agregue yo".',
     entendi='Ya aplicado asi. Confirma el texto, en especial lo de la corriente.',
     original=seg('a space-vector generalized\ndiscontinuous PWM (SV-GDPWM) at 4050~Hz.', 'centered on the peak of the phase\ncurrent.'),
     nota='Quedo con la cita a Park y Lee (Energies 2018) y se saco la de Hava (GDPWM 1998). Lo que no se de tu implementacion: escribi que tu generalizacion centra el enclavamiento en el peak de la CORRIENTE (asi lo decia el paper antes y lo usan las explicaciones de perdidas). Si en realidad lo centras en otra cosa (tension, o un angulo que depende del factor de potencia), dime en que consiste tu generalizacion y lo corrijo. Si esta bien, "Entendido, ok".')

# ------------------------------------------------------------------ VI7
item(id='VI7', pag=10, seccion='VI-D. Loss Comparison', tipo='cambio', imgs=[de_r1('VI7')],
     marca='Ronda 1: "Necesito esto mas concreto, mas como una victoria". Tu respuesta: "Esta bien pero mejor no poner eso de los 2.5 W a Id 15, y en vez de menos del predicho, di algo con un offset de perdidas que se explicara mas adelante".',
     entendi='Sin los 2.5 W, y la diferencia con el modelo atribuida a un offset que se explica en el parrafo siguiente.',
     original=seg('Figs.~\\ref{fig:comp_gdpwm} and~\\ref{fig:comp_pwm} compare the model with', 'against 3.7~W\npredicted.'),
     propuesta=r"""Figs.~\ref{fig:comp_gdpwm} and~\ref{fig:comp_pwm} compare the model with measurements on the 10~kW prototype at eight operating points. The RT-OPP yields the lowest measured losses at every point. Against SV-GDPWM, it reduces the measured losses by 41.9\pct{} on average and by up to 47.9\pct{}, beyond the 36.0\pct{} predicted by the model at seven of the eight points. Against PWM, it saves 11.4\pct{} on average and up to 18.8\pct{} at $I_d = 15$~A; the gap with the model comes from a loss offset between measurement and model, discussed next.""")

# ------------------------------------------------------------------ Conclusiones
CONC = r"""This work presented a loss-minimizing multipolar OPP for a grid-connected three-level SiC T-Type converter, together with a real-time stage that keeps it compliant with IEEE~519, and validated both on a 10~kW prototype. Replacing the integer level constraint by two linear inequalities on the virtual angles turns the multipolar OPP into a purely continuous nonlinear program, and the conduction and switching loss models of the T-Type, expressed directly in the virtual angles, let the optimizer minimize the losses explicitly: with Ipopt in Julia, the complete $(M,\varphi)$ table with $d=19$ is obtained in about 45~min, without any mixed-integer or global search.

The measurements confirm the benefit of this formulation. At equal harmonic compliance, the RT-OPP yields the lowest losses at every measured operating point, 42\pct{} below SV-GDPWM on average and up to 48\pct{}, and 11\pct{} below PWM on average and up to 19\pct{}. The off-line optimizer spends the whole distortion margin allowed by the standard on reducing the losses, a margin that a classical OPP, which minimizes the distortion, cannot access. The real-time optimizer, with one Gauss--Newton iteration per update, then restores compliance with the individual IEEE~519 limits within about one fundamental period under grid background distortion: it lowers the measured current TDD from 29.5 to 3.9\pct{}, and compensating a fifth harmonic of 8\pct{} also reduces the measured losses by 6.3\pct{}.

The gain against PWM is smaller than the model predicts, mainly because the OPP, switching at a lower frequency, carries a larger current ripple, which the simplified loss model neglects. Including the ripple and the switching energies measured on the prototype in the loss model, and constraining the ripple in the off-line problem, is left for future work."""
item(id='C4', pag=13, seccion='VII. Conclusions', tipo='cambio', imgs=[de_r1('C'), de_r1('C4a')],
     marca='Ronda 1, tus respuestas. C3: "Creo que deberias decir que OPP clasico no puede acceder, mas que no lo usa". C4: "Esta bien la propuesta, pero dices 34 % menos que PWM, supongo que es lo simulado; los datos que importan para la conclusion son los experimentales. Y no me convence del todo esta conclusion tipo listado primero, segundo, tercero, cuarto".',
     entendi='Conclusiones nuevas en prosa (sin "primero, segundo..."), con las cifras experimentales y "a classical OPP ... cannot access". Incluye C3.',
     original=seg('This work presented a multipolar OPP formulation with half-wave symmetry for a', 'leaves room for grid\nbackground harmonics.'),
     propuesta=CONC,
     nota='Tres parrafos: (1) que se hizo y por que la formulacion es buena (continua, modelo de perdidas, 45 min); (2) los resultados experimentales como la prueba de los aportes, incluido el margen que el OPP clasico no puede aprovechar y la compensacion con su 6.3 %; (3) la limitacion (rizado) y el trabajo futuro. Las reducciones del modelo (36 y 34 %) ya no aparecen. C1 y C2 (aplicados en la ronda 1) quedan absorbidos.')

# ------------------------------------------------------------------ LUT
LUT_A = r"""and may even violate the harmonic limits. Storing patterns that also cover the grid background distortion is not viable: a table of 200 modulation indices takes 44.5~kB, but adding the amplitudes of the 5th, 7th, 11th and 13th harmonics with a resolution of 0.01 multiplies its size by $10^8$, to about 4~TB, whereas the RT-OPP only needs a coarse table of 2.2~kB."""
LUT_B = r"""and may even violate the harmonic limits. Storing patterns that also cover the grid background distortion is not viable: with the 38 angles of each pattern in single precision, a table of 25 current displacement angles and 200 modulation indices takes 760~kB, but adding the amplitudes of the 5th, 7th, 11th and 13th harmonics with a resolution of 0.01 multiplies its size by $10^8$, to about 76~TB, whereas the RT-OPP only needs the coarse table of Section~\ref{sec:implementacion}, of 34~kB."""
item(id='L1', pag=6, seccion='V. Real-Time Implementation (nuevo)', tipo='cambio', imgs=['img/LUT.jpg'],
     marca='Tu pedido: "proponer donde incorporar un dato importante sobre los tamanos de LUT que se ahorra un RT-OPP" (captura con la tabla).',
     entendi='Agregar el dato al inicio de la Seccion V, justo donde se dice que la tabla no cubre la distorsion de la red: es el argumento de por que hace falta el RT-OPP.',
     original=seg('and may even violate the harmonic limits.'),
     propuesta=LUT_A,
     opciones=[{'titulo': 'B: numeros recalculados con la tabla del paper', 'texto': LUT_B}],
     nota='Ubicacion: inicio de la Seccion V (alternativa: en la introduccion, tras la frase de [20] "Precomputing the patterns for a known distortion is of limited use..."; si la prefieres ahi, dimelo).\n\nOjo con los numeros de tu captura, no calzan con el paper:\n- El paper dice que la LUT tiene 25 angulos phi (no 12) y M de 0.83 a 0.9; en el archivo son 9 valores de M (no 10).\n- Cada patron tiene 2d = 38 angulos por la simetria de media onda, no 19.\n- 12 x 19 x 200 = 45,600 "bytes" supone 1 byte por angulo; con precision simple son 4 bytes.\n- Solo cuenta las amplitudes de los armonicos; con sus fases el factor seria aun mayor (10^16).\n\nLa opcion A usa tus numeros tal cual; la B los recalcula con la tabla real: 25 x 200 x 38 x 4 B = 760 kB, por 10^8 = 76 TB, y la LUT del RT-OPP es 25 x 9 x 38 x 4 B = 34 kB. La conclusion es la misma (kB contra TB). Si quieres otros supuestos, dimelos.')

json.dump({'ronda': 2, 'fecha': '2026-12-03', 'titulo': 'Lo que quedo abierto de la ronda 1 y el dato de la LUT',
           'items': items}, open(os.path.join(OUT, 'ronda2.json'), 'w'), ensure_ascii=False, indent=1)
print(len(items), 'items')
