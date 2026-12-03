# Construye docs/revision/ronda1.json y los recortes de las anotaciones.
# Uso: python3 ronda1.py <MAIN_FINAL.tex> <carpeta paginas h-XX.png> <salida docs/revision>
import json, os, sys
from PIL import Image

TEX, PAG, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(TEX).read()

import re
def _rx(m):
    return r'\s+'.join(re.escape(x) for x in m.split())

def seg(a, b=None):
    """Texto del .tex desde el inicio de a hasta el final de b (espacios flexibles, a unico)."""
    ra = _rx(a)
    ms = list(re.finditer(ra, s))
    assert len(ms) == 1, ('no unico', a, len(ms))
    i = ms[0].start()
    if b is None:
        return s[i:ms[0].end()]
    mb = re.compile(_rx(b)).search(s, i)
    assert mb, ('sin fin', b)
    return s[i:mb.end()]

os.makedirs(os.path.join(OUT, 'ronda1', 'img'), exist_ok=True)
def crop(nombre, pag, box):
    im = Image.open(os.path.join(PAG, 'h-%02d.png' % pag)).convert('RGB')
    c = im.crop(box)
    w = c.size[0]
    if w > 1100:
        c = c.resize((1100, int(c.size[1] * 1100 / w)))
    p = os.path.join(OUT, 'ronda1', 'img', nombre + '.jpg')
    c.save(p, quality=72, optimize=True)
    return 'img/' + nombre + '.jpg'

items = []
def item(**k):
    k.setdefault('opciones', [])
    k.setdefault('nota', '')
    k.setdefault('original', '')
    k.setdefault('propuesta', '')
    k.setdefault('imgs', [])
    items.append(k)

# ------------------------------------------------------------- Abstract
img_abs = crop('A', 1, (0, 500, 960, 1480))
item(id='A1', pag=1, seccion='Abstract', tipo='cambio', imgs=[img_abs],
     marca='Amarillo, "Abreviar y dejar solo lo importante".',
     entendi='Acortar la parte que describe la LUT y el SQP.',
     original=seg('The resulting patterns are\nstored in a lookup table', 'estimated by a harmonic observer.'),
     propuesta=r"""The patterns are stored in a lookup table and refined online by a sequential quadratic program that performs one Gauss--Newton iteration per update and enforces the individual harmonic limits, also under grid background distortion.""",
     nota='Ademas corrige un error mio: decia "one Gauss-Newton iteration per 200 us control period", pero en el codigo cada iteracion se reparte en 5 muestras (M_CYC = 5), asi que no es una por periodo de 200 us.')
item(id='A2', pag=1, seccion='Abstract', tipo='cambio', imgs=[img_abs],
     marca='Amarillo, "Solo dar experimental".',
     entendi='Dejar solo las reducciones medidas, sin las del modelo.',
     original=seg('Over the\noperating range, the loss model predicts', 'larger current ripple of the OPP.'),
     propuesta=r"""Measurements on a 10~kW prototype show mean loss reductions of 42\pct{} with respect to SV-GDPWM at 4050~Hz and 11\pct{}, up to 19\pct{}, with respect to PWM at 2850~Hz, at equal harmonic compliance.""",
     nota='Tambien saque la explicacion del rizado: en el abstract resta mas de lo que suma. Si quieres mantenerla, usa la opcion B.',
     opciones=[{'titulo': 'B: con el rizado', 'texto': r"""Measurements on a 10~kW prototype show mean loss reductions of 42\pct{} with respect to SV-GDPWM at 4050~Hz and 11\pct{}, up to 19\pct{}, with respect to PWM at 2850~Hz, where the larger current ripple of the OPP reduces the gain."""}])
item(id='A3', pag=1, seccion='Abstract', tipo='cambio', imgs=[img_abs],
     marca='Rojo, "Mejorar", con una X.',
     entendi='Reescribir la ultima frase. Aprovecho de destacar el 6.3 % de ahorro (lo pediste en Harmonic Compensation).',
     original=seg('With fifth and seventh\nharmonics of 8\\pct{} in the grid voltage', 'one fundamental period.'),
     propuesta=r"""Under grid background harmonics, the real-time stage restores compliance within about one fundamental period, lowering the measured current total demand distortion (TDD) from 29.5 to 3.9\pct{}, and compensating a fifth harmonic of 8\pct{} also reduces the measured losses by 6.3\pct{}.""",
     nota='Ojo: el 29.5 -> 3.9 % y el 6.3 % son dos ensayos distintos (el primero con 5, 7, 11 y 13; el segundo solo con quinto), por eso van como dos datos separados.')

# ------------------------------------------------------------- Introduccion
item(id='I1', pag=1, seccion='Introduction', tipo='cambio', imgs=[crop('I1', 1, (940, 460, 1870, 680))],
     marca='"Raro el conector" (los dos puntos despues de [5]).',
     entendi='Cambiar los dos puntos por una frase aparte.',
     original=seg('\\cite{yang_sic_gan}: the thermal balance tilts\ntowards conduction', 'outperforms the NPC.'),
     propuesta=r"""\cite{yang_sic_gan}. The thermal balance therefore tilts towards conduction, which is where the T-Type outperforms the NPC.""")
item(id='I2', pag=1, seccion='Introduction', tipo='cambio', imgs=[crop('I2', 1, (940, 560, 1870, 1000))],
     marca='"Buscar otra forma de referirse a S1 S4, aun no se definen; mejor algun termino mas general".',
     entendi='Nombrar los interruptores sin S1/S4, que aun no se definen.',
     original=seg('The usual objection, that $S_1$ and $S_4$ must withstand the full'),
     propuesta=r"""The usual objection, that the outer switches must withstand the full""")
item(id='I3', pag=1, seccion='Introduction', tipo='pregunta', imgs=[crop('I3', 1, (940, 1200, 1870, 1420))],
     marca='"Ver si conviene mencionarlo" (el "1 kHz").',
     entendi='Dudas si dejar el umbral de 1 kHz.',
     original=seg('quality; below about 1~kHz, programmed modulation offers a superior harmonic'),
     propuesta=r"""quality; below about 1~kHz, the range of this work, programmed modulation offers a superior harmonic""",
     nota='Yo lo dejaria: 950 Hz por dispositivo queda justo bajo ese umbral y justifica usar OPP. La propuesta lo conecta con el trabajo. Si prefieres dejarlo como esta, marca "No cambiar".')
item(id='I4', pag=1, seccion='Introduction', tipo='info', imgs=[crop('I4', 1, (940, 1370, 1870, 1540))],
     marca='"Verificar citas" en [9]-[11] (SHE, mitigacion, compensacion).',
     entendi='Confirmar que las citas dicen lo que el texto les atribuye.',
     nota='Revisadas por titulo y contenido: [9] Franquelo 2007 es mitigacion selectiva (SHM) para cumplir codigos de red; [10] Zhou 2014 es compensacion selectiva (SHC) en convertidores de red; [11] Wang 2024 es una revision de los metodos algebraicos para resolver las ecuaciones trascendentales de SHE. Calzan. No propongo cambios.')
item(id='I5', pag=1, seccion='Introduction', tipo='cambio', imgs=[crop('I5', 1, (940, 1520, 1870, 1760))],
     marca='"Se menciona de la nada el LCL".',
     entendi='Introducir el filtro LCL antes de usarlo.',
     original=seg('For grid-connected converters, the transfer function of the LCL filter can be\nembedded', 'the grid current \\cite{rahmanpour_lcl}.'),
     propuesta=r"""Grid-connected converters are usually interfaced through an LCL filter, whose transfer function can be embedded in the OPP problem so that the distortion is minimized directly on the grid current \cite{rahmanpour_lcl}.""")
item(id='I6', pag=1, seccion='Introduction', tipo='cambio', imgs=[crop('I6', 1, (940, 1720, 1870, 2220))],
     marca='"Bien, pero podria ser mas breve" (parrafo del OPP generalizado).',
     entendi='Acortar las dos primeras frases del parrafo.',
     original=seg('The generalized OPP proposed in \\cite{birth_genopp} removes', 'the same number of angles.'),
     propuesta=r"""Multipolar modulation \cite{birth_genopp} allows both positive and negative transitions in each half-cycle, which enlarges the feasible space and reduces the TDD by up to one third for the same number of angles.""")
item(id='I7', pag=2, seccion='Introduction', tipo='cambio', imgs=[crop('I7', 2, (0, 180, 940, 360))],
     marca='"Todos usan IGCT?"',
     entendi='Dudas si todas las referencias citadas usan IGCT.',
     original=seg('These formulations, however, target medium-voltage NPC converters with\nintegrated gate-commutated thyristors (IGCTs).'),
     propuesta=r"""These formulations, however, target medium-voltage NPC converters with silicon devices.""",
     nota='No todas lo dicen explicitamente (algunas son con IGBT o genericas). "Silicon devices" es seguro para todas y conecta con la frase siguiente, que contrasta con SiC.')
item(id='I8', pag=2, seccion='Introduction', tipo='info', imgs=[crop('I8', 2, (0, 460, 940, 900))],
     marca='"Bien! Falta revisar citas" (parrafo de OPP con red distorsionada).',
     entendi='Revisar [19]-[21] y [1].',
     nota='[19] es IEEE 519-2022; [20] Rahmanpour ECCE Europe 2024 precalcula OPP para red distorsionada con LCL; [21] David 2022 trata la agregacion de armonicos de varios inversores (fondo armonico variable); [1] Zhang 2025 discute el costo computacional del HPM. Calzan. Falta la version revista de Rahmanpour (TIA 2025), ya anotada para la bibliografia.')
item(id='I9', pag=2, seccion='Introduction', tipo='info', imgs=[crop('I9', 2, (0, 1080, 940, 1190))],
     marca='"Verificar esto" (MP3C modifica un patron precalculado en lazo cerrado).',
     entendi='Confirmar la afirmacion sobre MP3C.',
     nota='Correcto: MP3C (Geyer 2012) toma el OPP precalculado y desplaza sus instantes de conmutacion en linea para seguir la trayectoria optima del flujo, en lazo cerrado; Dorfling 2022 lo generaliza. No propongo cambios.')

# ------------------------------------------------------------- Seccion II
item(id='II1', pag=2, seccion='II. Multipolar Harmonic Formulation', tipo='cambio', imgs=[crop('II1', 2, (940, 160, 1870, 520))],
     marca='"No me convence como esta redactado, y mal eso \':\'".',
     entendi='Reescribir la frase inicial de la seccion.',
     original=seg('This section poses the multipolar pattern as a continuous optimization variable:', 'the harmonics is described.'),
     propuesta=r"""This section formulates the multipolar pattern as a continuous optimization problem. It first selects the symmetry, then writes the Fourier coefficients in terms of the virtual angles, replaces the integer level constraint by linear inequalities and, finally, describes the LCL filter that weights the harmonics.""")
item(id='II2', pag=2, seccion='II-A. Choice of Symmetry', tipo='cambio', imgs=[crop('II2', 2, (940, 560, 1870, 960))],
     marca='"Revisar esto, si es cierto y porque".',
     entendi='Revisar que QWS impide las soluciones de [12].',
     original=seg('QWS\nenforces symmetry between half-cycles and restricts the search space, preventing\nthe lower-distortion multipolar solutions reported in \\cite{birth_genopp} from\nbeing reached;'),
     propuesta=r"""QWS additionally imposes symmetry about the quarter period, which halves the number of free angles and excludes the asymmetric patterns that HWS can reach;""",
     nota='Tienes razon en dudar. (1) Estaba mal: la simetria "entre semiciclos" es la de HWS; QWS agrega simetria respecto de pi/2. (2) No puedo confirmar que [12] reporte soluciones de menor distorsion sin QWS, asi que la propuesta saca esa afirmacion y deja solo lo que es seguro: QWS restringe el espacio. Si tu sabes que [12] lo muestra, dimelo y lo vuelvo a poner.')
item(id='II3', pag=3, seccion='II-C. Linear Level Constraints', tipo='mover', imgs=[crop('II3', 3, (100, 1040, 940, 1360))],
     marca='"Tal vez esto no va aqui, es mas de implementacion".',
     entendi='Sacar de aqui la frase de epsilon_sep y llevarla a la Seccion V-E (restricciones de angulos).',
     original=seg('In the\nreal-time stage, the ordering inequalities are tightened by', 'the levels $+1$ and $-1$.'),
     propuesta='',
     nota='Se borra aqui; la separacion minima queda incluida en la propuesta V12 (Angles), que la reescribe.')
item(id='II4', pag=3, seccion='II-D. LCL Filter', tipo='eliminar', imgs=[crop('II4', 3, (0, 1640, 940, 1900))],
     marca='"Ver si lo quitamos" (19 y 23 cerca de la resonancia).',
     entendi='Evaluar si sobra.',
     original=seg('The 19th and 23rd harmonics,\nhowever, lie close enough', 'restrictive orders of the design.'),
     propuesta='',
     nota='Se puede quitar: lo mismo se dice en V-B ("g_n peaks at n = 19 and n = 23, and these two entries dominate Q"), que es donde importa.')

# ------------------------------------------------------------- Seccion III
item(id='III1', pag=3, seccion='III-A. Conduction Losses', tipo='eliminar', imgs=[crop('III1', 3, (940, 1560, 1870, 1760))],
     marca='Rojo, "Creo que esto sobra".',
     entendi='Borrar la frase sobre por que phi no es cero y como se calcula.',
     original=seg('It does not\nvanish under unity', 'without measurements (Fig.~\\ref{fig:control}).'),
     propuesta='',
     nota='Como se calcula phi ya esta en IV-B.')
item(id='III2', pag=3, seccion='III-A. Conduction Losses', tipo='cambio', imgs=[crop('III2', 3, (940, 1700, 1870, 2020))],
     marca='"En realidad tambien puede ser al reves" y "No tiene que ver con multipolar; es |.| porque no se sabe cual va primero, gamma_i o gamma_i+d".',
     entendi='Corregir la descripcion del pulso y la razon del valor absoluto.',
     original=seg('each pair bounds a pulse that starts at $\\gamma_i$', 'must be taken in absolute value.'),
     propuesta=r"""each pair bounds a pulse between $\gamma_i$ and $\gamma_{i+d}-\pi$ (Fig.~\ref{fig:patron_opp}), during which either $S_1$ or $S_4$ conducts. Since either limit may come first, the integral over the pulse is taken in absolute value.""")
item(id='III3', pag=4, seccion='III-A. Conduction Losses', tipo='cambio', imgs=[crop('III3', 4, (0, 900, 940, 1640))],
     marca='"Revisar formulacion. Dejar mejor sin la primitiva".',
     entendi='Escribir t_i sin la primitiva G. Depende de tu PPT con las formulas (ver P1).',
     original=seg('t_i(\\gv) = \\big|\\,G(\\gamma_{i+d}-\\pi-\\varphi) - G(\\gamma_i-\\varphi)\\,\\big|,'),
     propuesta=r"""t_i(\gv) = \left|\int_{\gamma_i-\varphi}^{\gamma_{i+d}-\pi-\varphi}\sin^2\theta\,d\theta\right|,""",
     nota='Propuesta provisoria: la integral definida, sin G. Si cambia, tambien cambian (14) en V-C y la frase "where G is a primitive...". Lo ajusto con tu PPT.')
item(id='III4', pag=4, seccion='III-B. Switching Losses', tipo='cambio', imgs=[crop('III4', 4, (0, 1840, 940, 2140))],
     marca='"Falta mencionar que es por el dead time, y es mas que un if".',
     entendi='Explicar que el ZVS ocurre por el tiempo muerto.',
     original=seg('ZVS arises from the directionality\nof the current:', 'switches without losses.'),
     propuesta=r"""ZVS arises during the dead time between complementary gate signals: the current, whose direction is set by the load, commutates to the antiparallel diode of the incoming switch, which then turns on at nearly zero voltage and without losses.""")
item(id='III5', pag=4, seccion='III-B. Switching Losses', tipo='cambio', imgs=[crop('III5', 4, (940, 620, 1870, 820))],
     marca='"Revisar si es necesario dar tanto detalle".',
     entendi='Acortar el ajuste de las energias de conmutacion.',
     original=seg('The switching energies are fitted from the datasheet of the', 'is the part independent of $\\gv$.'),
     propuesta=r"""The switching energies are fitted linearly in the current from the datasheet of the SiC module, at the blocking voltage and for the gate resistance used: $E_{on}$ and $E_{off}$ are the slopes, and $P_{sw,0}$ collects the terms that do not depend on $\gv$.""")

# ------------------------------------------------------------- Seccion IV
item(id='IV1', pag=5, seccion='IV-B. Control and Pattern Generation', tipo='cambio', imgs=[crop('IV1', 5, (940, 1340, 1870, 1470))],
     marca='"No es mejor sample rate?"',
     entendi='Cambiar "control rate" por "sampling rate".',
     original=seg('at the control rate of 5~kHz.'),
     propuesta=r"""at the sampling rate of 5~kHz.""")
item(id='IV2', pag=5, seccion='IV-B. Control and Pattern Generation', tipo='eliminar', imgs=[crop('IV2', 5, (940, 1630, 1870, 2000))],
     marca='"Creo que este parrafo sobra" (continuidad de la LUT).',
     entendi='Borrar el parrafo.',
     original=seg('A critical point of the scheme is the continuity of the LUT:', '(Section~\\ref{subsec:rt_con}).'),
     propuesta='',
     nota='La continuidad en M ya se explica junto a la ultima restriccion de (9) y se ve en la Fig. 5(d); el manejo de phi esta en V-E (re-seeding).')

# ------------------------------------------------------------- Seccion V
item(id='V1', pag=6, seccion='V. Real-Time Implementation', tipo='cambio', imgs=[crop('V1', 6, (0, 1500, 940, 1720))],
     marca='"block" tachado y la frase de la LUT tachada.',
     entendi='Sacar "block" y borrar la frase "The LUT, addressed by both M and phi, only provides...".',
     original=seg('The optimizer is implemented as a MATLAB Function block and executed on an', 'the initial pattern and the\nre-seeding points.'),
     propuesta=r"""The optimizer is implemented as a MATLAB function and executed on an OPAL-RT OP4510 with $T_s=200~\mu$s. The harmonic limits are not projected onto the linearized model; they enter the objective function (OF) as weights that adapt to the exact spectrum of the applied pattern.""",
     nota='La nota roja oculta del tiempo de ejecucion pendiente que esta entre medio se mantiene.')
item(id='V2', pag=6, seccion='V-B. TDD Term', tipo='cambio', imgs=[crop('V2', 6, (940, 800, 1870, 1380))],
     marca='w_TDD encerrado, "Mejor sacarlo, es = 1"; "Quiero revisar estas constantes".',
     entendi='Sacar w_TDD de (13) y de la Tabla IV. Las constantes las revisas tu.',
     original=seg('q_n &= \\big(w_{\\mathrm{TDD}}+\\theta_T+\\theta_n\\big)'),
     propuesta=r"""q_n &= \big(1+\theta_T+\theta_n\big)""",
     nota='Tambien se borra la fila "TDD weight" de la Tabla IV. Para tu revision, en el codigo: W_TDD = 1, TH_MIN = 0.05, TH_MAX = 1e3, RHO = 0.9, y la actualizacion de (22) es theta <- theta*r^BETA con BETA = 1 y el factor acotado a [0.9, 4] (F_DN, F_UP).')
item(id='V3', pag=6, seccion='V-B. TDD Term', tipo='pregunta', imgs=[crop('V3', 6, (940, 820, 1870, 1000))],
     marca='Amarillo bajo la suma de (12): "n in N, n >= 5", sin comentario.',
     entendi='No estoy seguro de que querias marcar.',
     nota='Si es que sobra una de las dos condiciones: N incluye la fundamental, asi que "n >= 5" es necesario para excluirla. Una alternativa es definir N_h = N \\ {1} y sumar sobre N_h. Dime que querias.')
item(id='V4', pag=6, seccion='V-B. TDD Term', tipo='cambio', imgs=[crop('V4', 6, (940, 1560, 1870, 1980))],
     marca='"Creo que podria ser mas breve" (armonicos sobre el 49).',
     entendi='Acortar el parrafo del termino de rizado.',
     original=seg('The harmonics above the 49th have no limit in \\eqref{eq:tdd}, so the', 'does not compete with the TDD or IEEE~519 terms.'),
     propuesta=r"""Since the harmonics above the 49th have no limit, the optimizer tends to move energy towards them, which barely affects the grid current but increases the converter-side ripple. Therefore, $\mathbf{x}$ and $\mathbf{J}$ are extended with the odd, non-triplen harmonics 53 to 97, with zero reference and fixed weight $\lambda_r(g_{c,n}/I_{nom})^2$ in $\mathbf{Q}$, where $g_{c,n}$ is the converter-side gain of the filter.""")
item(id='V5', pag=7, seccion='V-C. Loss Terms', tipo='info', imgs=[crop('V5', 7, (0, 160, 940, 1400))],
     marca='"Aqui igual hay que mejorar esta formulacion" (14) y "Tengo un PPT con las formulas que me gustan, para esto pidemelas" (15)-(19).',
     entendi='Rehacer la formulacion de V-C con las formulas de tu PPT.',
     nota='Te lo pido en P1. Con el PPT rehago (14)-(19) y la III-A de forma coherente.')
item(id='V6', pag=7, seccion='V-D. Local Quadratic Problem', tipo='cambio', imgs=[crop('V6', 7, (0, 1380, 940, 1780))],
     marca='"c puede ir dentro de B?" y "Se pueden sacar todos los 1/2?"',
     entendi='Meter c en B_t y t, y quitar los 1/2 de (20).',
     original=seg('  \\min_{\\Delta\\gv}\\ \\\n  \\frac{1}{2}', 'where $c = r_{ds,on}I_{cond}^2$, $\\lambda_{\\ell}$ weights the losses'),
     propuesta=r"""  \min_{\Delta\gv}\ \
  \big\|\mathbf{x}_e - \mathbf{J}\Delta\gv\big\|_{\mathbf{Q}}^2
  - \lambda_{\ell}\big\|\mathbf{t}^0 - \mathbf{B}_t\Delta\gv\big\|^2
  + \lambda_{\ell}\big\|\mathbf{e}^0 - \mathbf{B}_e\Delta\gv\big\|^2
  + \lambda_u\big\|\Delta\gv\big\|^2,
  \label{eq:rt_fo}
\end{equation}
%
where $\mathbf{t}^0$ and $\mathbf{B}_t$ are scaled by $\sqrt{c}$, with $c = r_{ds,on}I_{cond}^2$, $\lambda_{\ell}$ weights the losses""",
     nota='Si: los 1/2 estan en todos los terminos, asi que quitarlos no cambia el minimo. Al escalar t y B_t por raiz de c, c desaparece de (20) y (21). La ecuacion queda en una sola linea (equation en vez de multline) si cabe; lo reviso al compilar. (21) se ajusta igual: W = J\'QJ - l*Bt\'Bt + l*Be\'Be + lu*I.')
item(id='V7', pag=7, seccion='V-D. Local Quadratic Problem', tipo='eliminar', imgs=[crop('V7a', 7, (940, 1100, 1870, 1240)), crop('V7b', 7, (0, 2120, 940, 2260))],
     marca='Rojo, "Considero mejor sacar" (W definida positiva, margen 0.91).',
     entendi='Borrar el parrafo de la definicion de W.',
     original=seg('The negative conduction term could make $\\mathbf{W}$ indefinite.', 'the margin is $0.91$.'),
     propuesta='',
     nota='Al borrarlo, la tercera contribucion de la introduccion promete "whose Hessian is positive definite by construction", que ya no se demostraria. Propongo sacar esa parte tambien: queda "...whose objective combines the current TDD and the losses." (va incluido si aplicas).')
item(id='V8', pag=7, seccion='V-D. Local Quadratic Problem', tipo='info', imgs=[crop('V8', 7, (940, 1240, 1870, 2080))],
     marca='Azul, "Genial esto, solo revisar que estamos bien".',
     entendi='Verificar el parrafo de los residuos cuadraticos contra el codigo.',
     nota='Revisado: en el codigo la conduccion entra con c*t_i y la conmutacion con e_i del orden de E_on, contra 2*f1*I_cond = 2000 del modelo, asi que el peso real de la conmutacion queda varios ordenes de magnitud abajo, como dice el texto. Esta bien. Solo si aplicas V6, "c t_i^0" sigue siendo correcto porque t y B_t quedan escalados por raiz de c.')
item(id='V9', pag=8, seccion='V-E. Constraint Handling', tipo='cambio', imgs=[crop('V9', 8, (0, 1940, 940, 2150))],
     marca='"Ayudame a entender esto, a ver si lo cambiamos un poco o no" (KKT).',
     entendi='Explicar la frase y simplificarla.',
     original=seg('which reproduces the KKT conditions', 'does not affect compliance.'),
     propuesta=r"""as a Lagrange multiplier of an active or inactive constraint would. Since the weights are updated with the exact spectrum, the linearization error does not affect compliance.""",
     nota='Que dice: en un problema con restricciones, en el optimo cada restriccion esta activa (justo en su limite, con multiplicador positivo) o inactiva (con holgura, multiplicador cero); eso son las condiciones KKT. El peso theta_n hace lo mismo: si el armonico pasa el limite, theta sube hasta dejarlo en el limite; si sobra, baja al minimo. O sea, theta actua como el multiplicador. La propuesta dice eso sin nombrar KKT. Si prefieres dejar KKT (a un revisor le suena bien), marca "No cambiar".')
item(id='V10', pag=8, seccion='V-E. Constraint Handling', tipo='cambio', imgs=[crop('V10', 8, (940, 1260, 1870, 1470))],
     marca='"Explicar, a ver si lo cambiamos" (fundamental, Schur, Newton).',
     entendi='Explicar y simplificar el parrafo de la fundamental.',
     original=seg('\\textit{Fundamental:} being an equality,', 'the requested voltage.'),
     propuesta=r"""\textit{Fundamental:} being an equality, it is imposed in the GN step as the linear constraint $\mathbf{J}_1\Delta\gv = \mathbf{x}_1^\star-\mathbf{x}_1$, where $\mathbf{J}_1$ gathers the two rows of $\mathbf{J}$ for $n=1$, which only adds two rows to the solution of \eqref{eq:rt_W}. In addition, at every sample a minimum-norm Newton correction on the exact fundamental keeps the delivered voltage equal to the reference.""",
     nota='Que hace el codigo: (1) el paso GN se resuelve con la igualdad de la fundamental en el modelo lineal; como son solo 2 ecuaciones (a1 y b1), se resuelve con un sistema 2x2 extra (eso es el "complemento de Schur"). (2) Como el modelo es lineal, la fundamental real queda con un error chico; por eso en cada muestra se hacen hasta 4 correcciones de Newton sobre la fundamental exacta, moviendo los angulos lo minimo. La propuesta quita "Schur" y dice lo mismo en simple.')
item(id='V11', pag=8, seccion='V-E. Constraint Handling', tipo='cambio', imgs=[crop('V11', 8, (940, 1460, 1870, 1820))],
     marca='"Expliquemos esto mas simple, como que son bounds y proyecciones euclidianas".',
     entendi='Describir las restricciones de angulos como cotas y proyecciones.',
     original=seg('\\textit{Angles:} the ordering of the angles,', 'to keep\n\\eqref{eq:rt_lin} accurate.'),
     propuesta=r"""\textit{Angles:} each angle is bounded to a box around its LUT seed, and a trust region bounds the norm of $\Delta\gv$ so that \eqref{eq:rt_lin} remains accurate. After each step, the ordering of the angles, the crossing at $\pi$ and the level constraints \eqref{eq:niveles} are enforced by alternating Euclidean projections, with a minimum separation $\epsilon_{sep}=0.2^\circ$ between consecutive switching instants that prevents zero-width pulses, so the pulses never collapse or overlap.""",
     nota='El codigo hace eso (clamp_angles: cada correccion es la proyeccion euclidiana sobre una restriccion), pero ademas tiene una barrera logaritmica muy debil (mu_B = 1e-6) y recorta el paso para no consumir mas de 90 % de la holgura. La opcion A (propuesta) omite la barrera; si la omites, se borran tambien las filas mu_B y tau_B de la Tabla IV. La opcion B la menciona en una frase.',
     opciones=[{'titulo': 'B: con la barrera', 'texto': r"""\textit{Angles:} each angle is bounded to a box around its LUT seed, and a trust region bounds the norm of $\Delta\gv$ so that \eqref{eq:rt_lin} remains accurate. The ordering of the angles, the crossing at $\pi$ and the level constraints \eqref{eq:niveles} enter the OF as a weak logarithmic barrier, the step is shortened so that it consumes at most a fraction $\tau_B$ of their slack, and alternating Euclidean projections enforce them exactly after each step, with a minimum separation $\epsilon_{sep}=0.2^\circ$ between consecutive switching instants that prevents zero-width pulses."""}])

# ------------------------------------------------------------- Seccion VI
item(id='VI1', pag=9, seccion='VI. Results (intro)', tipo='eliminar', imgs=[crop('VI1', 9, (0, 1150, 940, 1290))],
     marca='Rojo, "Sacar".',
     entendi='Borrar la definicion de OPP y RT-OPP.',
     original=seg('In what follows, OPP denotes the off-line pattern\nof the table and RT-OPP', 'optimizer of Section~\\ref{sec:rt}.'),
     propuesta='',
     nota='RT-OPP ya queda definido en el caption de la Fig. 3. El uso OPP/RT-OPP del texto se mantiene.')
item(id='VI2', pag=9, seccion='VI-A. Experimental Setup', tipo='pregunta', imgs=[crop('VI2', 9, (100, 1740, 940, 1960))],
     marca='"Falta el modelo" (flecha entre "phase leg" e "is built").',
     entendi='No estoy seguro de que modelo falta.',
     original=seg('measured with the power analyzer, so they exclude the filter losses.'),
     propuesta=r"""measured with the power analyzer (Hioki PW6001), so they exclude the filter losses.""",
     nota='Supuse que es el modelo del analizador de potencia. Si es otro (por ejemplo del filtro o de los drivers), escribe cual en "Proponer otra cosa".')
item(id='VI3', pag=9, seccion='VI-C. Harmonic Compliance', tipo='cambio', imgs=[crop('VI3', 9, (940, 960, 1870, 1420))],
     marca='"Resumir un poco".',
     entendi='Acortar el primer parrafo.',
     original=seg('Fig.~\\ref{fig:fft_comparacion}(a) shows the simulated current TDD over', 'margin for grid background distortion.'),
     propuesta=r"""Fig.~\ref{fig:fft_comparacion}(a) shows the simulated current TDD over the power sweep. All three strategies remain well below the 5\pct{} limit: the RT-OPP between 1.1 and 2.0\pct{}, PWM at about 1.2\pct{} and SV-GDPWM between 0.6 and 0.9\pct{}. The carriers are bound by the individual limits, which push their TDD far below the limit, whereas the RT-OPP settles at about one third of it, which leaves margin for grid background distortion.""")
item(id='VI4', pag=9, seccion='VI-C. Harmonic Compliance', tipo='eliminar', imgs=[crop('VI4', 9, (940, 1520, 1870, 2000))],
     marca='Rojo, "No se si es necesario esto; el 0.4 % podria estar en otra parte".',
     entendi='Borrar el segundo parrafo y mover el 0.4 % a la Seccion V-D.',
     original=seg('Unlike the off-line problem, where the TDD and the individual limits are\nhard constraints', 'as measured in Section~\\ref{subsec:compensacion}.'),
     propuesta='',
     nota='El 0.4 % pasaria a V-D, al final de "The value lambda_l = 0.01 keeps the TDD at about one third of the limit, which leaves margin for grid background distortion", agregando: ", while the losses estimated by the model stay within 0.4% of those of the table pattern." Va incluido si aplicas.')
item(id='VI5', pag=9, seccion='VI-D. Loss Comparison', tipo='info', imgs=[crop('VI5', 9, (940, 2060, 1870, 2421))],
     marca='"No es space vector, es [suavizada?] con un metodo de inyeccion de 6o armonico. Pideme el paper para la cita".',
     entendi='Corregir la descripcion de la estrategia de comparacion y su cita.',
     nota='Te pido el paper en P2. Ademas hay que decidir el nombre: si no es space vector, "SV-GDPWM" aparece en todo el paper y en las figuras. Mientras, la propuesta provisoria seria "the generalized discontinuous PWM (GDPWM) \\cite{...} at 4050 Hz", ajustando la descripcion con tu paper.')
item(id='VI6', pag=10, seccion='VI-D. Loss Comparison', tipo='eliminar', imgs=[crop('VI6', 10, (100, 2060, 940, 2180))],
     marca='Rojo en "and exceed 10 W at full current", sin comentario.',
     entendi='Borrar el dato (en la Fig. 7 solo SV-GDPWM pasa de 10 W).',
     original=seg(' and\nexceed 10~W at full current'),
     propuesta='',
     nota='Queda: "whereas those of the carriers grow with the current (Fig. 7(f),(g))".')
item(id='VI7', pag=10, seccion='VI-D. Loss Comparison', tipo='cambio', imgs=[crop('VI7', 10, (940, 1320, 1870, 1680))],
     marca='"Necesito esto mas concreto, mas como una victoria".',
     entendi='Reescribir los resultados medidos destacando el logro.',
     original=seg('Figs.~\\ref{fig:comp_gdpwm} and~\\ref{fig:comp_pwm} compare the model with', 'against 3.7~W\npredicted.'),
     propuesta=r"""Figs.~\ref{fig:comp_gdpwm} and~\ref{fig:comp_pwm} compare the model with measurements on the 10~kW prototype at eight operating points. The RT-OPP yields the lowest measured losses at every point. Against SV-GDPWM, it reduces the measured losses by 41.9\pct{} on average and by up to 47.9\pct{}, beyond the 36.0\pct{} predicted by the model at seven of the eight points. Against PWM, it saves 11.4\pct{} on average and up to 18.8\pct{}, or 2.5~W, at $I_d = 15$~A, less than predicted for the reasons discussed next.""")
item(id='VI8', pag=11, seccion='VI-D. Loss Comparison', tipo='cambio', imgs=[crop('VI8', 11, (0, 1640, 940, 1990))],
     marca='Amarillo "Tal vez no poner" (rizado medido); rojo "Juntar esto con lo anterior"; azul "Sacar esto" (el problema off-line no lo restringe).',
     entendi='Sacar el rizado medido y la frase del problema off-line, y unir lo del espectro simulado con el dato del rizado.',
     original=seg('In simulation,\nthe RMS ripple of the converter current', 'so that it does not grow over time.'),
     propuesta=r"""In simulation, the RMS ripple of the converter current at the nominal point is 5.66~A for the OPP and 3.00~A for PWM, 1.9 times larger, with a ratio between 1.6 and 2.3 over the operating range, and the simulated grid spectrum of Fig.~\ref{fig:fft_comparacion}(b) shows the same trend above $n = 50$. This ripple raises the RMS current and the current at the switching instants, and with them both loss terms.""")
item(id='VI9', pag=12, seccion='VI-D. Loss Comparison', tipo='eliminar', imgs=[crop('VI9', 12, (940, 1520, 1870, 1880))],
     marca='"Creo que esta tabla sobra, porque ya se ve en los graficos".',
     entendi='Borrar la Tabla VI y la frase que la cita.',
     original=seg(' Table~\\ref{tab:comparacion} summarizes the nominal point.'),
     propuesta='',
     nota='Se borra tambien el entorno table completo (tab:comparacion) y su \\old.')
item(id='VI10', pag=13, seccion='VI-E. Harmonic Compensation', tipo='cambio', imgs=[crop('VI10', 13, (100, 240, 960, 420))],
     marca='"Tal vez poner como un 6.3 % extra o algo que resalte el 6.3 %".',
     entendi='Destacar el ahorro como beneficio adicional.',
     original=seg('compensation reduced the fifth-harmonic current from 3.90 to 1.43~A and the\nmeasured losses from 13.23 to 12.40~W, a reduction of 6.3\\pct{}.'),
     propuesta=r"""compensation reduced the fifth-harmonic current from 3.90 to 1.43~A and, as an additional benefit, the measured losses by 6.3\pct{}, from 13.23 to 12.40~W.""")

# ------------------------------------------------------------- Conclusiones
img_c = crop('C', 13, (0, 1240, 940, 2140))
item(id='C1', pag=13, seccion='VII. Conclusions', tipo='eliminar', imgs=[img_c],
     marca='Rojo, "Sacar lo rojo".',
     entendi='Borrar "With d = 19 pulses per half-cycle, that is 950 Hz per device,".',
     original=seg('With $d = 19$ pulses per half-cycle, that is 950~Hz per device, the resulting\npattern'),
     propuesta=r"""The resulting pattern""",
     nota='Si apruebas C4 (conclusiones nuevas), C1 a C3 quedan incluidos y no hace falta responderlos.')
item(id='C2', pag=13, seccion='VII. Conclusions', tipo='cambio', imgs=[img_c],
     marca='"Esta mal: conducen igual, pero con menos perdidas".',
     entendi='Corregir: no conduce menos, tiene menos perdidas de conduccion.',
     original=seg('and the OPP also conducts less\nover most of the range.'),
     propuesta=r"""and the conduction losses of the OPP are also lower over most of the range.""")
item(id='C3', pag=13, seccion='VII. Conclusions', tipo='cambio', imgs=[img_c],
     marca='Rojo en "that a carrier-based scheme cannot access" con "Si pueden; OPP clasico no"; azul "Sacar, creo yo".',
     entendi='Las portadoras si pueden aprovechar ese margen; el que no lo aprovecha es el OPP clasico, que minimiza la distorsion. Y sacar la frase del subproducto.',
     original=seg('converting the resulting margin into a loss\nreduction that a carrier-based scheme cannot access, since its harmonic performance is a\nby-product of the carrier frequency rather than a specification.'),
     propuesta=r"""converting the resulting margin into a loss reduction that a conventional OPP, which minimizes the distortion, leaves unused.""",
     nota='Si entendi mal el "Si pueden / OPP clasico no", dime que querias en "Proponer otra cosa".')
item(id='C4', pag=13, seccion='VII. Conclusions', tipo='cambio', imgs=[crop('C4a', 13, (0, 2280, 1870, 2421)), crop('C4b', 14, (0, 0, 1870, 110))],
     marca='"Conclusion: en general le falta enfasis a que realmente se cumplen los aportes; quiero que deje en grande este trabajo".',
     entendi='Reescribir las conclusiones recorriendo cada aporte y su resultado. Incluye C1 a C3.',
     original=seg('This work presented a multipolar OPP formulation with half-wave symmetry for a', 'leaves room for grid\nbackground harmonics.'),
     propuesta=r"""This work presented a loss-minimizing multipolar OPP for a grid-connected three-level SiC T-Type converter, together with a real-time stage that keeps it compliant with IEEE~519, and validated both on a 10~kW prototype. The results confirm each of the contributions.

First, replacing the integer level constraint by two linear inequalities on the virtual angles turns the multipolar OPP into a purely continuous nonlinear program: with Ipopt in Julia, the complete $(M,\varphi)$ table with $d=19$ is obtained in about 45~min, without any mixed-integer or global search.

Second, the analytical conduction and switching loss models of the T-Type, expressed directly in the virtual angles, let the optimizer minimize the losses explicitly while it spends the whole distortion margin allowed by the standard, a margin that a conventional OPP, which minimizes the distortion, leaves unused. The resulting pattern has the lowest modeled losses over the whole operating range, 36\pct{} below SV-GDPWM at 4050~Hz and 34\pct{} below PWM at 2850~Hz on average, mainly through lower switching losses.

Third, the real-time optimizer, with one Gauss--Newton iteration per update, restores compliance with the individual IEEE~519 limits within about one fundamental period under grid background distortion: on the prototype it lowers the current TDD from 29.5 to 3.9\pct{}, and compensating a fifth harmonic of 8\pct{} also reduces the measured losses by 6.3\pct{}.

Fourth, the measurements confirm the loss reduction at every operating point: 42\pct{} on average with respect to SV-GDPWM, beyond the model prediction, and 11\pct{} on average, up to 19\pct{}, with respect to PWM. The smaller gain against PWM comes mainly from the larger current ripple of the OPP, which the simplified loss model neglects. Including the ripple and the switching energies measured on the prototype in the loss model, and constraining the ripple in the off-line problem, is left for future work.""",
     nota='Estructura: un parrafo por aporte, cada uno con su resultado. Si lo apruebas, C1-C3 ya van incluidos. El texto anterior queda en \\old.')

# ------------------------------------------------------------- Preguntas
item(id='P1', pag=7, seccion='Pedido de informacion', tipo='pregunta',
     marca='Tu nota: "Tengo un PPT con las formulas que me gustan, para esto pidemelas".',
     entendi='Lo necesito para III3 y V5.',
     nota='Pasame el PPT por el chat (o capturas de las formulas). Con eso rehago III-A y V-C.')
item(id='P2', pag=9, seccion='Pedido de informacion', tipo='pregunta',
     marca='Tu nota: "Pideme el paper para la cita".',
     entendi='Lo necesito para VI5.',
     nota='Pasame el paper de la estrategia de comparacion (PDF o la referencia). Y dime si renombramos "SV-GDPWM" en todo el paper (texto y figuras).')
item(id='P3', pag=0, seccion='Pedido de informacion', tipo='pregunta',
     marca='Puntos verdes al inicio de varios parrafos, sin comentario.',
     entendi='Los tome como "revisado, esta bien".',
     nota='Confirmame que significan, por si me falta aplicar algo.')

# ---- cambios asociados (se muestran con su antes y despues) y contexto
def por_id(i):
    return [x for x in items if x['id'] == i][0]
def extra(i, donde, a, b):
    por_id(i).setdefault('extras', []).append({'donde': donde, 'original': a, 'propuesta': b})
extra('V2', 'Tabla IV, fila del peso del TDD (se borra)',
      seg('TDD weight                 & $w_{\\mathrm{TDD}}$    & 1 \\\\'), '')
extra('V7', 'Introduccion, tercera contribucion',
      seg('whose objective combines the current TDD and the losses and whose Hessian is positive definite by construction.'),
      'whose objective combines the current TDD and the losses.')
extra('VI4', 'Seccion V-D, final del parrafo de los residuos (recibe el 0.4 %)',
      seg('keeps the TDD at about one third of the limit, which', 'leaves margin for grid background distortion.'),
      'keeps the TDD at about one third of the limit, which leaves margin for grid background distortion, while the losses estimated by the model stay within 0.4\\pct{} of those of the table pattern.')
extra('II3', 'Seccion V-E, Angles (la frase llega aqui)', '', 'Va dentro de la propuesta V11: "...with a minimum separation $\\epsilon_{sep}=0.2^\\circ$ between consecutive switching instants that prevents zero-width pulses..."')
extra('V11', 'Tabla IV, solo con la opcion A (sin barrera): se borran estas filas',
      seg('Barrier weight             & $\\mu_B$', 'Fraction to the boundary   & $\\tau_B$              & 0.9 \\\\'), '')
# contexto para los items informativos (texto al que apunta tu marca)
por_id('I4')['original'] = seg('Selective harmonic elimination', 'transcendental equations \\cite{wang_review}.')
por_id('I8')['original'] = seg('OPPs are computed off-line under nominal conditions', 'online use\n\\cite{zhang_hpm}.')
por_id('I9')['original'] = seg('The third modifies a precomputed pattern in', 'dorfling_gp3c}.')
por_id('V5')['original'] = seg('\\textit{Conduction:} the integral over each pulse is taken with its sign,', 'sgn}\\big(\\sin(\\gamma_i-\\varphi)\\big)$.')
por_id('V8')['original'] = seg('The quadratic residuals of \\eqref{eq:rt_fo} do not preserve the relative', 'remain close to those of the table.')
por_id('V3')['original'] = seg('\\sum_{\\substack{n\\in\\mathcal{N}\\\\ n\\geq5}}')
por_id('VI5')['original'] = seg('pulse-width modulation (PWM) at 2850~Hz and the space-vector generalized discontinuous PWM', 'around the peak of its current.')

por_id('V6')['ver_antes'] = r"\min_{\Delta\gv}\ \frac{1}{2}\big\|\mathbf{x}_e-\mathbf{J}\Delta\gv\big\|_{\mathbf{Q}}^2-\frac{\lambda_\ell c}{2}\big\|\mathbf{t}^0-\mathbf{B}_t\Delta\gv\big\|^2+\frac{\lambda_\ell}{2}\big\|\mathbf{e}^0-\mathbf{B}_e\Delta\gv\big\|^2+\frac{\lambda_u}{2}\big\|\Delta\gv\big\|^2"
por_id('V6')['ver_despues'] = r"\min_{\Delta\gv}\ \big\|\mathbf{x}_e-\mathbf{J}\Delta\gv\big\|_{\mathbf{Q}}^2-\lambda_\ell\big\|\mathbf{t}^0-\mathbf{B}_t\Delta\gv\big\|^2+\lambda_\ell\big\|\mathbf{e}^0-\mathbf{B}_e\Delta\gv\big\|^2+\lambda_u\big\|\Delta\gv\big\|^2"
por_id('III3')['ver_antes'] = r"t_i(\gv)=\big|\,G(\gamma_{i+d}-\pi-\varphi)-G(\gamma_i-\varphi)\,\big|,\quad G(\theta)=\frac{\theta}{2}-\frac{\sin 2\theta}{4}"
por_id('III3')['ver_despues'] = r"t_i(\gv)=\left|\int_{\gamma_i-\varphi}^{\gamma_{i+d}-\pi-\varphi}\sin^2\theta\,d\theta\right|"
por_id('V2')['ver_antes'] = r"q_n=\big(w_{\mathrm{TDD}}+\theta_T+\theta_n\big)\left(\frac{V_{dc}\,g_n}{2\,I_{nom}}\right)^{2}"
por_id('V2')['ver_despues'] = r"q_n=\big(1+\theta_T+\theta_n\big)\left(\frac{V_{dc}\,g_n}{2\,I_{nom}}\right)^{2}"

# ======================================================================
# v2 (2026-12-03): con el PPT del autor, el paper de la DPWM y su respuesta
# sobre los puntos verdes. Se reescriben III3, V5, V6 y VI5, se agrega VI11
# y se quitan P1-P3 (ya respondidas).
# ======================================================================
items[:] = [x for x in items if x['id'] not in ('P1', 'P2', 'P3')]
TI_NUEVA = r"""    t_i(\gv) = \left|\frac{\Delta_i}{2}-\frac{\sin 2(\gamma_{i+d}-\varphi)-\sin 2(\gamma_i-\varphi)}{4}\right|,"""
x = por_id('III3')
x.update(
    marca='"Revisar formulacion. Dejar mejor sin la primitiva".',
    entendi='Escribir t_i con su forma cerrada directa, como en tu PPT (lamina 7), sin definir G.',
    original=seg('t_i(\\gv) = \\big|\\,G(\\gamma_{i+d}-\\pi-\\varphi) - G(\\gamma_i-\\varphi)\\,\\big|,', '\\frac{\\sin 2\\theta}{4},'),
    propuesta=TI_NUEVA,
    nota='Sigue tu PPT: J_i = |Delta_i/2 - (sin 2gamma_{i+d} - sin 2gamma_i)/4|, con Delta_i = gamma_{i+d} - pi - gamma_i, agregando phi. Es exactamente lo mismo que antes (lo verifique: G(gamma_{i+d}-pi-phi) - G(gamma_i-phi) da esa expresion), solo que sin la funcion G. Abajo van los dos cambios de texto que arrastra.',
    ver_antes=r"t_i(\gv)=\big|\,G(\gamma_{i+d}-\pi-\varphi)-G(\gamma_i-\varphi)\,\big|,\quad G(\theta)=\frac{\theta}{2}-\frac{\sin 2\theta}{4}",
    ver_despues=r"t_i(\gv)=\left|\frac{\Delta_i}{2}-\frac{\sin 2(\gamma_{i+d}-\varphi)-\sin 2(\gamma_i-\varphi)}{4}\right|,\qquad \Delta_i=\gamma_{i+d}-\pi-\gamma_i")
x['extras'] = []
extra('III3', 'Frase despues de la ecuacion (define Delta_i en vez de G)',
      seg('where $G$ is a primitive of $\\sin^2\\theta$.'),
      'where $\\Delta_i = \\gamma_{i+d}-\\pi-\\gamma_i$ is the signed width of the pulse.')
extra('III3', 'Final del parrafo de P_cond',
      seg('Since $G$ is monotonically increasing, $t_i$ is continuous in $\\gv$ and'),
      'Since the integrand is nonnegative, $t_i$ grows with the pulse width; it is continuous in $\\gv$ and')

V5_NUEVO = r"""\textit{Conduction:} the closed form \eqref{eq:t_i} is taken with its sign,
%
\begin{equation}
  t_i(\gv) = \frac{\Delta_i}{2}-\frac{\sin 2(\gamma_{i+d}-\varphi)-\sin 2(\gamma_i-\varphi)}{4}.
  \label{eq:rt_T}
\end{equation}
%
Since \eqref{eq:pcond_final} decreases as the $|t_i|$ grow, the online stage
uses the conduction term
%
\begin{equation}
  \tilde{P}_{cond}(\gv) = c\sum_{i=1}^{d} t_i^2(\gv) = c\,\|\mathbf{t}(\gv)\|^2,
  \qquad c = r_{ds,on}I_{cond}^2,
  \label{eq:rt_pcond}
\end{equation}
%
which grows with the pulse widths and needs no absolute value. With
$\partial t_i/\partial\gamma_i = -\sin^2(\gamma_i-\varphi)$ and
$\partial t_i/\partial\gamma_{i+d} = \sin^2(\gamma_{i+d}-\varphi)$, the
vector $\mathbf{t} = [t_1,\dots,t_d]^T$ is linearized as
$\mathbf{t}(\gv+\Delta\gv) \approx \mathbf{t}^0 - \mathbf{B}_t\Delta\gv$,
with
%
\begin{align}
  \mathbf{B}_t &= \big[\,\mathrm{diag}(\mathbf{p}),\
                  -\mathrm{diag}(\mathbf{p}')\,\big], \nonumber\\
  p_i &= \sin^2(\gamma_i-\varphi), \quad
  p'_i = \sin^2(\gamma_{i+d}-\varphi).
  \label{eq:rt_BP}
\end{align}

\textit{Switching:} the energy per ampere of the $i$-th pulse in
\eqref{eq:p_sw} is
%
\begin{equation}
  e_i(\gv) = E_{on}\big|\sin(\gamma_i-\varphi)\big|
           + E_{off}\big|\sin(\gamma_{i+d}-\varphi)\big|,
  \label{eq:rt_S}
\end{equation}
%
and the online stage uses the switching term
%
\begin{equation}
  \tilde{E}_{sw}(\gv) = \sum_{i=1}^{d} e_i^2(\gv) = \|\mathbf{e}(\gv)\|^2.
  \label{eq:rt_psw}
\end{equation}
%
The vector $\mathbf{e} = [e_1,\dots,e_d]^T$ is linearized as
$\mathbf{e}(\gv+\Delta\gv) \approx \mathbf{e}^0 - \mathbf{B}_e\Delta\gv$,
with
%
\begin{align}
  \mathbf{B}_e &= \big[\,\mathrm{diag}(\mathbf{s}),\
                  \mathrm{diag}(\mathbf{s}')\,\big], \nonumber\\
  s_i  &= -E_{on}\cos(\gamma_i-\varphi)\,\sigma_i, \nonumber\\
  s'_i &= -E_{off}\cos(\gamma_{i+d}-\varphi)\,\sigma_{i+d},
  \label{eq:rt_BS}
\end{align}
%
where $\sigma_i = \mathrm{sgn}\big(\sin(\gamma_i-\varphi)\big)$."""
x = por_id('V5')
x.update(tipo='cambio',
    marca='"Aqui igual hay que mejorar esta formulacion" en (14) y "Tengo un PPT con las formulas que me gustan, para esto pidemelas" en (15)-(19).',
    entendi='Rehacer V-C con la estructura de tu PPT (laminas 7-11): t_i en forma cerrada, y las perdidas como normas al cuadrado c||t||^2 y ||e||^2, que es justo lo que usa el problema local.',
    original=seg('\\textit{Conduction:} the integral over each pulse is taken with its sign,', 'sgn}\\big(\\sin(\\gamma_i-\\varphi)\\big)$.'),
    propuesta=V5_NUEVO,
    nota='Cambios respecto de hoy: (14) sin G, igual que III3; (15) deja de repetir P_cond de la Seccion III y pasa a ser tu P_con = c||J||^2 del PPT; (18) pasa a ser tu E_sw = ||S||^2. Mantengo los nombres t, e, B_t, B_e del paper (en tu PPT son T, S, B_P, B_S; en el paper se evito S para no confundir con los interruptores S1-S4) y mantengo el valor absoluto en e_i, que en el PPT no esta: sin el, si el encendido y el apagado de un pulso ocurren con corrientes de distinto signo, sus energias se restarian dentro de e_i. Como (15) y (18) cambian de significado, en V-D hay que apuntar a (7) y (8) donde se habla de los factores del modelo (abajo).')
x['imgs'] = [crop('V5', 7, (0, 160, 940, 1400))]
x['ver_antes'] = r"t_i(\gv)=G(\gamma_{i+d}-\pi-\varphi)-G(\gamma_i-\varphi),\qquad P_{cond}(\gv)=r_{ds,on}I_{cond}^2\Big(1-\frac{1}{\pi}\sum_{i=1}^{d}|t_i(\gv)|\Big)"
x['ver_despues'] = r"t_i(\gv)=\frac{\Delta_i}{2}-\frac{\sin 2(\gamma_{i+d}-\varphi)-\sin 2(\gamma_i-\varphi)}{4},\qquad \tilde{P}_{cond}=c\,\|\mathbf{t}(\gv)\|^2,\qquad \tilde{E}_{sw}=\|\mathbf{e}(\gv)\|^2"
x['extras'] = []
extra('V5', 'Inicio de V-C', seg('same current $I_{cond}$, with one change that makes them suitable for a GN', 'removed from the conduction term.'),
      'same current $I_{cond}$, and written as squared norms, which suit a GN step and remove the absolute values from the conduction term.')
extra('V5', 'V-D: el factor del modelo de conduccion ahora es el de (7)',
      seg('the factor $c/\\pi$ of \\eqref{eq:rt_pcond}'), 'the factor $c/\\pi$ of \\eqref{eq:pcond_final}')
extra('V5', 'V-D: el factor del modelo de conmutacion ahora es el de (8)',
      seg('$2f_1I_{cond}$ of \\eqref{eq:rt_psw}.'), '$2f_1I_{cond}$ of \\eqref{eq:p_sw}.')
extra('V5', 'V-D: la tabla minimiza el modelo de (7) y (8)',
      seg('the table already minimizes \\eqref{eq:rt_pcond} and \\eqref{eq:rt_psw} at'),
      'the table already minimizes \\eqref{eq:pcond_final} and \\eqref{eq:p_sw} at')

V6_A = r"""  \min_{\Delta\gv}\ \
  \big\|\mathbf{x}_e - \mathbf{J}\Delta\gv\big\|_{\mathbf{Q}}^2
  - \lambda_{\ell}\,c\,\big\|\mathbf{t}^0 - \mathbf{B}_t\Delta\gv\big\|^2
  \\
  + \lambda_{\ell}\big\|\mathbf{e}^0 - \mathbf{B}_e\Delta\gv\big\|^2
  + \lambda_u\big\|\Delta\gv\big\|^2,
  \label{eq:rt_fo}
\end{multline}
%
where $\lambda_{\ell}$ weights the losses"""
V6_B = V6_A.replace(r"- \lambda_{\ell}\,c\,\big\|", r"- \lambda_{\ell}\big\|").replace(
    r"where $\lambda_{\ell}$ weights the losses",
    r"where $\mathbf{t}^0$ and $\mathbf{B}_t$ are scaled by $\sqrt{c}$, $\lambda_{\ell}$ weights the losses")
x = por_id('V6')
x.update(propuesta=V6_A,
    entendi='Quitar los 1/2 de (20). Sobre meter c en B: tu PPT (lamina 10) la deja afuera, asi que la propuesta principal la deja afuera y la opcion B la mete.',
    nota='Los 1/2 estan en todos los terminos: quitarlos no cambia el minimo ni las ecuaciones normales (21). c puede ir dentro (opcion B, escalando t y B_t por raiz de c, y entonces desaparece de (21)), pero con V5 c ya queda definida en (15) como en tu PPT, asi que dejarla afuera (opcion A) se lee mas directo. Lo compile: sigue en dos lineas y cabe en la columna.',
    opciones=[{'titulo': 'B: c dentro de B_t', 'texto': V6_B}],
    ver_despues=r"\min_{\Delta\gv}\ \big\|\mathbf{x}_e-\mathbf{J}\Delta\gv\big\|_{\mathbf{Q}}^2-\lambda_\ell\,c\,\big\|\mathbf{t}^0-\mathbf{B}_t\Delta\gv\big\|^2+\lambda_\ell\big\|\mathbf{e}^0-\mathbf{B}_e\Delta\gv\big\|^2+\lambda_u\big\|\Delta\gv\big\|^2")

x = por_id('VI5')
x.update(tipo='cambio',
    entendi='La estrategia de comparacion es la DPWM de Park y Lee (Energies 2018): basada en portadora, inyecta sexto armonico al offset para que el enclavamiento sea suave. Corregir la descripcion y la cita.',
    propuesta=r"""pulse-width modulation (PWM) at 2850~Hz and the discontinuous PWM (DPWM) of \cite{park_dpwm} at 4050~Hz, a carrier-based scheme that adds a sixth-harmonic offset so that each phase is softly clamped to P or N around the peak of its current.""",
    nota='Lo que dice el paper (Park y Lee, Energies 11(1):113, 2018): parte de la DPWM de 60 grados (offset a partir del maximo y minimo de las referencias), le suma un sexto armonico para que el offset cambie suave ("softly clamped to the DC-bus"), reduce el enclavamiento de 60 a 30 grados y asi baja la resonancia del LCL. Es para NPC de 3 niveles con LCL.\n\nPREGUNTA: en tu implementacion, ¿el enclavamiento esta centrado en el peak de la CORRIENTE (como dice hoy el paper y usan las explicaciones de perdidas) o en el peak de la TENSION (como la DPWM de Park)? Si es la tension, hay que cambiar "of its current" por "of its voltage" y revisar dos explicaciones de perdidas. Respondelo en el comentario.\n\nEl nombre "SV-GDPWM" lo cambio en VI11.')
x['extras'] = []
extra('VI5', 'Bibliografia: la cita de Hava (GDPWM) se reemplaza por la de Park y Lee',
      seg('\\bibitem{hava_gdpwm}', 'pp. 1059--1071, Sep. 1998.'),
      '\\bibitem{park_dpwm}\nJ.-H. Park and K.-B. Lee, ``Performance improvement for reduction of resonance in a grid-connected inverter system using an improved DPWM method,\'\' \\emph{Energies}, vol. 11, no. 1, p. 113, Jan. 2018, doi: 10.3390/en11010113.')

item(id='VI11', pag=9, seccion='VI-D. Loss Comparison', tipo='cambio', imgs=[crop('VI5', 9, (940, 2060, 1870, 2421))],
     marca='"No es space vector..." (mismo comentario de VI5).',
     entendi='Cambiar el nombre "SV-GDPWM" por "DPWM" en todo el paper.',
     original='SV-GDPWM', propuesta='DPWM',
     nota='Son %d apariciones en texto, captions, tabla, abstract y conclusiones; se cambian todas. Las figuras 6, 7 y 8 tambien dicen SV-GDPWM en sus rotulos: esas las cambias tu en las figuras.' % s.count('SV-GDPWM'))

# cambios de palabras: sin \old
for _i in ('I1', 'I2', 'I3', 'IV1', 'V1', 'V2', 'VI6', 'C1', 'C2'):
    por_id(_i)['sin_old'] = True
por_id('VI11')['global'] = True

# VI11 va justo despues de VI5
_v = por_id('VI11'); items.remove(_v); items.insert(items.index(por_id('VI5')) + 1, _v)

json.dump({'ronda': 1, 'fecha': '2026-12-03', 'titulo': 'Revision del PDF anotado a mano (v2: con tu PPT y el paper de la DPWM)',
           'items': items}, open(os.path.join(OUT, 'ronda1.json'), 'w'), ensure_ascii=False, indent=1)
print(len(items), 'items')
