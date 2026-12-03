# Construye docs/revision/ronda3.json: ronda de recortes para llevar el paper
# de 12 a unas 11 paginas (pedido del autor, 2026-12-03).
# Uso: python3 ronda3_generar.py <MAIN_FINAL.tex> <docs/revision>
import json, os, re, sys

TEX, OUT = sys.argv[1], sys.argv[2]
# floats y ecuaciones: medido compilando cada cambio solo (lineas de columna,
# una figura a dos columnas cuenta en las dos); el texto corrido se estima por caracteres
AHORRO = {'R1': 10, 'R5': 55, 'R4': 5, 'R2': 9, 'R3': 17, 'R6': 10, 'R6b': 5,
          'R9': 3, 'R13': 5, 'R19': 3}
s = open(TEX).read()

def _rx(m):
    return r'\s+'.join(re.escape(x) for x in m.split())
def seg(a, b=None, primero=False):
    # primero=True: hay una copia comentada (% ANTES) mas abajo; se toma la primera
    ms = list(re.finditer(_rx(a), s))
    assert ms and (primero or len(ms) == 1), ('no unico', a, len(ms))
    i = ms[0].start()
    if b is None:
        return s[i:ms[0].end()]
    mb = re.compile(_rx(b)).search(s, i)
    assert mb, ('sin fin', b)
    return s[i:mb.end()]

items = []
RESUMEN = """Medido compilando MAIN_FINAL.tex con cada combinacion (hoy: 12 paginas, la ultima casi llena de referencias):

- Todos los recortes chicos (todo menos R2 y R5): 12 paginas. Se ganan ~65 lineas de columna, faltan ~40 para bajar a 11. Queda margen para lo que falta agregar (tiempo de ejecucion, referencias).
- Recortes chicos + sacar el Algoritmo 1 (R5): 11 paginas justas, sobran ~13 lineas.
- Recortes chicos + sacar la Fig. 7 (R2): 11 paginas, sobran ~48 lineas.
- Todo: 11 paginas, sobran ~68 lineas.

Mi recomendacion: aprobar los chicos que te parezcan y decidir la pagina 11 con R5 (Algoritmo 1). R2 (Fig. 7) solo si necesitas mas margen.

Junto al .zip te mando el PDF de prueba con todo menos R2 (11 paginas), para que revises si las figuras achicadas (R3, R6, R7) se leen bien.

Los ahorros de cada item son aproximados: en la ultima pagina las referencias no se cortan entre columnas, asi que el largo final se mueve en saltos."""
def _chars(t):
    t = re.sub(r'\\(cite|ref|eqref)\{[^}]*\}', 'XX', t)
    t = re.sub(r'\\[a-zA-Z]+', '', t)
    return len(re.sub(r'[{}$~\\]|\s+', ' ', t))
def estimar(k):
    # texto corrido: ~58 caracteres por linea de columna
    o = _chars(k['original']) + sum(_chars(x['original']) for x in k.get('extras', []))
    n = _chars(k['propuesta']) + sum(_chars(x['propuesta']) for x in k.get('extras', []))
    return max(1, round((o - n) / 58))
def item(**k):
    for c, v in (('opciones', []), ('nota', ''), ('original', ''), ('propuesta', ''), ('imgs', []), ('extras', [])):
        k.setdefault(c, v)
    a = AHORRO.get(k['id']) or estimar(k)
    k['marca'] = k.pop('que')
    k['entendi'] = 'Ahorro aproximado: %s lineas de columna. ' % a + k.pop('por')
    items.append(k)

items.append({'id': 'R0', 'pag': 0, 'seccion': 'Resumen', 'tipo': 'info', 'marca': 'Pedido: bajar el paper a 11-12 paginas.',
              'entendi': 'Que combinacion de recortes da cuantas paginas.', 'original': '', 'propuesta': '',
              'opciones': [], 'extras': [], 'imgs': [], 'nota': RESUMEN})

# ================================================================ floats
item(id='R1', pag=8, seccion='VI-A. Experimental Setup', tipo='cambio',
     que='Sacar la Tabla V (equipos) y nombrar los modelos en el texto.',
     por='La tabla repite lo que ya dice el parrafo (OPAL-RT, Hioki, modulo CHB011M12GM4T); solo agrega las fuentes DC y el emulador de red, que caben entre parentesis.',
     original=seg('The experimental setup is shown in Fig.~\\ref{fig:setup} and the equipment is', 'CHB011M12GM4T T-Type module.'),
     propuesta=r"""The experimental setup is shown in Fig.~\ref{fig:setup}. The 10~kW prototype, built with one CHB011M12GM4T SiC T-Type module per phase leg, is supplied by two 6~kW DC sources in parallel (ITECH IT6006C-800-25) and connected through the LCL filter of Table~\ref{tab:parametros} to a grid emulator (NHR~9410). The modulation and the real-time optimizer run on the OPAL-RT OP4510. The losses are obtained as the difference between the DC input power and the AC output power at the converter terminals, before the LCL filter, both measured with a Hioki PW6001 power analyzer, so they exclude the filter losses.""",
     extras=[{'donde': 'Tabla V completa (se borra)',
              'original': seg('\\begin{table}[!t]\n    \\centering\n    \\caption{Equipment of the experimental setup.}', '\\label{tab:equipos}\n\\end{table}'),
              'propuesta': ''}])

item(id='R5', pag=10, seccion='VI-D. Loss Comparison', tipo='cambio',
     que='Sacar la Fig. 7 (perdidas del modelo en el plano Id-Iq) y dejar sus numeros en el texto (opcional, el recorte mas grande).',
     por='Las Figs. 8 y 9 ya muestran las perdidas totales del modelo en el mismo plano (paneles a-d). Lo que solo esta en la Fig. 7 es la separacion conduccion/conmutacion, que el texto ya cuenta con numeros.',
     original=seg('Fig.~\\ref{fig:perdidas} shows the losses given by the model over that', 'never the lowest-loss strategy.'),
     propuesta=r"""Over that range, the model gives the RT-OPP the lowest total losses at every operating point, with a mean value of 6.8~W against 10.1~W for PWM and 10.3~W for SV-GDPWM. The gain comes mainly from switching: the switching losses of the RT-OPP remain around 3~W over the whole range, whereas those of the carriers grow with the current. In conduction the three strategies are closer, and the RT-OPP is the lowest over most of the range, except in four narrow bands of current angle where SV-GDPWM, clamped to P or N around the current peak, conducts through a single device for longer.""",
     extras=[{'donde': 'Fig. 7 completa (se borra)',
              'original': seg('\\begin{figure*}[t]\n    \\centering\n    \\includegraphics[width=0.8\\linewidth]{figuras/resumen_3x4_gdpwm', '\\end{figure*}'),
              'propuesta': ''}],
     nota='Ahorra casi media pagina, pero se pierde la figura que explica DE DONDE sale la ganancia (conmutacion) y donde SV-GDPWM gana en conduccion. Con este recorte y todos los chicos el paper queda en 11 paginas con holgura (sobran unas 48 lineas), aun con el Algoritmo 1. Mi recomendacion es dejarla (o achicarla, R4) y sacar primero el Algoritmo 1 (R3); esta opcion la usaria si necesitas margen para agregar cosas. Si apruebas R5, R4 no aplica.')

item(id='R4', pag=10, seccion='VI. Figuras de perdidas', tipo='cambio',
     que='Achicar la Fig. 7 (perdidas del modelo) de 0.8 a 0.7 del ancho.',
     por='Es una figura a dos columnas: cada centimetro de alto se gana en las dos columnas.',
     original=seg('\\includegraphics[width=0.8\\linewidth]{figuras/resumen_3x4_gdpwm/resumen_3x4_gdpwm.png}'),
     propuesta=r"""\includegraphics[width=0.7\linewidth]{figuras/resumen_3x4_gdpwm/resumen_3x4_gdpwm.png}""",
     nota='Revisa en el PDF de prueba que los numeros de los ejes y las barras de color se sigan leyendo. Si quedan chicos, al rehacer la figura (ya hay que cambiar OPP -> RT-OPP) conviene subir la letra.')

item(id='R2', pag=3, seccion='III-A. Conduction Losses', tipo='cambio',
     que='Sacar la Tabla I (estados de conduccion) y decirlo en una frase.',
     por='La tabla tiene tres filas que la Fig. 1 ya muestra (P: S1, O: S2+S3, N: S4).',
     original=seg('The three-level T-Type has three possible conduction states, summarized in', 'illustrated in Fig.~\\ref{fig:ttype}.'),
     propuesta=r"""The three-level T-Type has three conduction states (Fig.~\ref{fig:ttype}): in P the current flows through $S_1$, in N through $S_4$, and in O through $S_2$ and $S_3$ in series.""",
     extras=[{'donde': 'Tabla I completa (se borra)',
              'original': seg('\\begin{table}[!t]\n    \\centering\n    \\caption{Per-leg conduction states of the three-level T-Type.}', '\\label{tab:estados_cond}\n\\end{table}'),
              'propuesta': ''},
             {'donde': 'VI-D, cita a la Tabla I en la comparacion de perdidas',
              'original': '(Table~\\ref{tab:estados_cond}, ', 'propuesta': '('}],
     nota='Si tambien apruebas R5 (sacar la Fig. 7), esa cita a la Tabla I desaparece con el parrafo; no hay conflicto.')

item(id='R3', pag=5, seccion='V. Real-Time Implementation', tipo='eliminar',
     que='Sacar el Algoritmo 1 (opcional).',
     por='Es el float mas grande que no es figura. Resume el lazo de la Seccion V, pero todo lo que dice esta en el texto (semilla, pesos, paso GN, region de confianza, ajuste del fundamental).',
     original=seg('The procedure is summarized in Algorithm~\\ref{alg:rtopp}.'),
     propuesta='',
     extras=[{'donde': 'Algoritmo 1 completo (se borra)',
              'original': seg('% Pseudocodigo: IEEEtran recomienda algorithmic dentro de un float', '\\smallskip\\hrule\n\\end{figure}'),
              'propuesta': ''}],
     nota='Con todos los recortes chicos el paper queda en 12 paginas; sacando ademas el Algoritmo 1 llega justo a 11 (sobran unas 13 lineas). Es la forma mas barata de ganar la pagina: lo que se pierde es el resumen del lazo, que a un revisor le sirve para verlo de un vistazo, pero todo su contenido esta en el texto. Ojo que con 13 lineas de holgura, lo que falta agregar (tiempo de ejecucion, referencias nuevas) puede devolverlo a 12.')

item(id='R6', pag=9, seccion='VI. Figs. 5, 8 y 9 (tamano)', tipo='cambio',
     que='Achicar las Figs. 8 y 9 (perdidas modelo/medicion) al 85 % del ancho.',
     por='Las dos van juntas en un flotante que ocupa dos tercios de la pagina 11; al 85 % se gana casi un centimetro y medio de alto en las dos columnas.',
     original=seg('\\includegraphics[width=\\linewidth]{figuras/comparacion_opp_gdpwm_sinplecs/comparacion_opp_gdpwm_sinplecs.png}'),
     propuesta=r"""\includegraphics[width=0.85\linewidth]{figuras/comparacion_opp_gdpwm_sinplecs/comparacion_opp_gdpwm_sinplecs.png}""",
     extras=[{'donde': 'Fig. 9, mismo cambio',
              'original': seg('\\includegraphics[width=\\linewidth]{figuras/comparacion_opp_pwm_sinplecs/comparacion_opp_pwm_sinplecs.png}'),
              'propuesta': r"""\includegraphics[width=0.85\linewidth]{figuras/comparacion_opp_pwm_sinplecs/comparacion_opp_pwm_sinplecs.png}"""}],
     nota='Revisa en el PDF de prueba que los numeros dentro de los circulos se lean.')

item(id='R6b', pag=8, seccion='VI. Figs. 5, 8 y 9 (tamano)', tipo='cambio',
     que='Achicar la Fig. 5 (patrones de pulsos) al 90 % del ancho.',
     por='Mismo argumento que R6, para la otra figura grande a dos columnas.',
     original=seg('\\includegraphics[width=\\textwidth]{figuras/Vis_lut/G_raster_sw.png}'),
     propuesta=r"""\includegraphics[width=0.9\textwidth]{figuras/Vis_lut/G_raster_sw.png}""",
     nota='Revisa en el PDF de prueba que se distingan los pulsos del panel (a) y los rotulos.')

# ================================================================ texto
item(id='R7', pag=1, seccion='I. Introduction', tipo='cambio',
     que='Acortar el parrafo del T-Type (segundo de la introduccion).',
     por='Mismo argumento con menos vueltas: se juntan las frases del balance termico y de la "objecion usual".',
     original=seg('On the first front, the three-level T-Type with SiC devices is adopted.', 'extends the argument to higher\nvoltages.'),
     propuesta=r"""On the first front, the three-level T-Type with SiC devices is adopted. The neutral-point-clamped (NPC) converter is the reference topology for improving the output waveform and limiting the filter size \cite{lee_npc_ttype}, but the T-Type achieves the same number of levels with fewer semiconductors in the conduction path, which lowers the total losses at low switching frequency. With silicon devices the break-even point between the two lies between 10 and 15~kHz \cite{alemi_ttype}, and it shifts upwards with SiC, whose switching energies are much lower than those of an equivalent IGBT \cite{yang_sic_gan}. Restricting the modulation to single-level transitions makes every transistor switch while blocking half of the DC link, so the switching losses match those of the NPC and the conduction advantage is preserved. The outer switches must still block the full DC link, which a single 1.2~kV SiC MOSFET does with margin at 750~V, and higher-voltage SiC devices \cite{narasimhan_sic,nielsen_10kv} extend the argument further.""")

item(id='R8', pag=2, seccion='II. Multipolar Harmonic Formulation', tipo='eliminar',
     que='Sacar el parrafo de entrada de la Seccion II ("This section formulates...").',
     por='Solo enumera las subsecciones que vienen justo debajo, con sus titulos.',
     original=seg('This section formulates the multipolar pattern as a continuous optimization problem.', 'describes the LCL filter that weights the harmonics.'),
     propuesta='')

item(id='R9', pag=3, seccion='II-D. LCL Filter', tipo='cambio',
     que='Poner la frecuencia de resonancia en linea, sin ecuacion aparte.',
     por='La ecuacion (5) es la formula de libro del LCL; en linea ocupa una linea en vez de cuatro.',
     original=seg('The LCL filter acts as the interface between the converter and the grid.', 'The resonance was placed at $f_{res}=1050$~Hz (21st harmonic):'),
     propuesta=r"""The resonance frequency of the LCL filter, $f_{res} = \frac{1}{2\pi}\sqrt{(L_1+L_2)/(L_1L_2C)}$, was placed at 1050~Hz (21st harmonic):""",
     extras=[{'donde': 'V-B, cita a la ecuacion de la resonancia',
              'original': 'lies at the 21st harmonic \\eqref{eq:fres}',
              'propuesta': 'lies at the 21st harmonic (Section~\\ref{sec:filtro})'}])

item(id='R10', pag=4, seccion='IV. OPP Implementation Scheme', tipo='eliminar',
     que='Sacar el parrafo de entrada de la Seccion IV ("The pattern is designed off-line...").',
     por='Repite el esquema que la Fig. 3 y la subseccion IV-B ya explican.',
     original=seg('The pattern is designed off-line by solving a nonlinear program', 'The first two stages are\ndescribed next.'),
     propuesta='')

item(id='R11', pag=4, seccion='IV-A. Off-Line Optimization Problem', tipo='cambio',
     que='Acortar el cierre del parrafo de las restricciones de (6) y una frase del de Ipopt.',
     por='"The problem is solved for each pair..." ya se dice en IV-B, y el rol del RT se puede decir en una frase.',
     original=seg('The\nparameters are summarized in Table~\\ref{tab:parametros}. The problem is', 'while it keeps minimizing the losses.'),
     propuesta=r"""The parameters are summarized in Table~\ref{tab:parametros}. The solution of \eqref{eq:opp_propuesto} is a low-loss starting point for the real-time stage of Section~\ref{sec:rt}, which enforces the harmonic limits through adaptive weights instead of hard constraints.""",
     extras=[{'donde': 'Parrafo de Ipopt, frase del rango de M',
              'original': seg('Only the modulation indices around\nthe operating point are stored;', 'needed in this application. '),
              'propuesta': ''}])

item(id='R12', pag=5, seccion='V. Real-Time Implementation', tipo='cambio',
     que='Acortar el final del parrafo de entrada de la Seccion V.',
     por='"This section first presents..." enumera las subsecciones.',
     original=seg('This section first presents the OF of the local', 'listed in Table~\\ref{tab:rt_param}.'),
     propuesta=r"""Its parameters are listed in Table~\ref{tab:rt_param}.""")

item(id='R13', pag=6, seccion='V-C. Loss Terms', tipo='cambio',
     que='Pasar las matrices B_t y B_e a texto en linea.',
     por='Las dos ecuaciones (17) y (19) son matrices diagonales por bloques que se leen bien en una linea; se ganan dos ecuaciones de tres renglones.',
     original=seg('vector $\\mathbf{t} = [t_1,\\dots,t_d]^T$ is linearized as', '\\label{eq:rt_BP}\n\\end{align}', primero=True),
     propuesta=r"""vector $\mathbf{t} = [t_1,\dots,t_d]^T$ is linearized as $\mathbf{t}(\gv+\Delta\gv) \approx \mathbf{t}^0 - \mathbf{B}_t\Delta\gv$, with $\mathbf{B}_t = [\mathrm{diag}(\mathbf{p}),\,-\mathrm{diag}(\mathbf{p}')]$, $p_i = \sin^2(\gamma_i-\varphi)$ and $p'_i = \sin^2(\gamma_{i+d}-\varphi)$.""",
     extras=[{'donde': 'Misma subseccion, matriz B_e',
              'original': seg('The vector $\\mathbf{e} = [e_1,\\dots,e_d]^T$ is linearized as', 'where $\\sigma_i = \\mathrm{sgn}\\big(\\sin(\\gamma_i-\\varphi)\\big)$.', primero=True),
              'propuesta': r"""The vector $\mathbf{e} = [e_1,\dots,e_d]^T$ is linearized as $\mathbf{e}(\gv+\Delta\gv) \approx \mathbf{e}^0 - \mathbf{B}_e\Delta\gv$, with $\mathbf{B}_e = [\mathrm{diag}(\mathbf{s}),\,\mathrm{diag}(\mathbf{s}')]$, $s_i = -E_{on}\cos(\gamma_i-\varphi)\,\sigma_i$, $s'_i = -E_{off}\cos(\gamma_{i+d}-\varphi)\,\sigma_{i+d}$ and $\sigma_i = \mathrm{sgn}(\sin(\gamma_i-\varphi))$."""},
             {'donde': 'Algoritmo 1, cita a la ecuacion de B_e',
              'original': '\\eqref{eq:rt_jac}--\\eqref{eq:rt_BS}',
              'propuesta': '\\eqref{eq:rt_jac}--\\eqref{eq:rt_psw}'}],
     nota='Si sacas el Algoritmo 1 (R3), el tercer cambio no hace falta.')

item(id='R14', pag=7, seccion='V-D. Local Quadratic Problem', tipo='cambio',
     que='Acortar el parrafo del costo computacional.',
     por='Mismo contenido en una frase.',
     original=seg('As for the computational cost, $\\mathbf{Q}$ is diagonal and $\\mathbf{B}_t$,', 'with $\\mathcal{O}(N_h d^2)$\noperations.'),
     propuesta=r"""As for the computational cost, $\mathbf{Q}$ is diagonal and $\mathbf{B}_t$, $\mathbf{B}_e$ consist of diagonal blocks, so the loss terms require $\mathcal{O}(d)$ operations and the dominant cost is that of $\mathbf{J}^T\mathbf{Q}\mathbf{J}$, $\mathcal{O}(N_h d^2)$.""")

item(id='R15', pag=7, seccion='V-E. Constraint Handling', tipo='cambio',
     que='Acortar el parrafo de re-siembra.',
     por='Se junta el reinicio de los pesos con las condiciones y se saca la ultima frase (el transitorio), que no agrega un dato.',
     original=seg('\\textit{Re-seeding:} problem \\eqref{eq:opp_propuesto} is non-convex, and', 'affect the current control loop.'),
     propuesta=r"""\textit{Re-seeding:} since \eqref{eq:opp_propuesto} is non-convex, the iteration may settle in a local minimum. The pattern is therefore re-seeded from the LUT, with the weights reset to $\theta_{\min}$, when $\varphi$ moves to another cell of the table (with hysteresis), when the fundamental error persists for several samples, and when the pattern remains out of compliance for many iterations without improving; in the last case the seed alternates between the own cell and its two neighbors in $\varphi$.""")

item(id='R16', pag=8, seccion='VI. Simulation and Experimental Results', tipo='eliminar',
     que='Sacar el parrafo de entrada de la Seccion VI.',
     por='Enumera las subsecciones; lo de los ocho puntos de medicion ya lo dice VI-D al presentar las Figs. 8 y 9.',
     original=seg('This section first describes the experimental setup and then presents the', 'at eight operating\npoints.'),
     propuesta='',
     opciones=[{'titulo': 'B: dejar solo la frase del modelo y la medicion',
                'texto': r"""The modeled losses are computed with the models of Section~\ref{sec:perdidas} and the parameters of Table~\ref{tab:parametros}, and the measured losses are obtained on the prototype at eight operating points."""}])

item(id='R17', pag=11, seccion='VI-D. Loss Comparison', tipo='cambio',
     que='Reescribir mas corto el parrafo del offset entre modelo y medicion.',
     por='Mismos numeros y la misma explicacion (rizado, offset comun a carga baja, SV-GDPWM), sin repetir. La ultima frase (DPT como trabajo futuro) se saca porque las conclusiones ya lo dicen.',
     original=seg('The measured losses exceed the model by an offset due to effects that', 'together with the inclusion of the current ripple in the loss model.'),
     propuesta=r"""The measured losses exceed the model by an offset, 1.5~W on average for PWM, 3.4~W for the RT-OPP and 7.0~W for SV-GDPWM, due mainly to the current ripple and to the switching energies, taken from the datasheet instead of double-pulse tests on the prototype. The model assumes a sinusoidal current, whereas the OPP, with a lower equivalent carrier frequency than PWM, carries a larger ripple: in simulation, the RMS ripple of the converter current at the nominal point is 5.66~A for the OPP and 3.00~A for PWM, with a ratio between 1.6 and 2.3 over the operating range, as also seen above $n = 50$ in Fig.~\ref{fig:fft_comparacion}(b). This ripple raises the RMS current and the current at the switching instants, so the offset of the RT-OPP exceeds that of PWM by 1.9~W on average and reduces the mean difference from the 3.3~W of the model to the 1.4~W measured. The common part of the offset also lowers the relative reduction, most at light load: at $I_q = -10$~A, PWM dissipates 3.9~W in the model and 6.2~W in the measurement, and the reduction falls from 40.0 to 8.0\pct{}, with a difference of only 0.5~W. SV-GDPWM, like the OPP, concentrates its switching events away from the current peak, at low currents, where the datasheet energies are least representative, and its higher carrier frequency magnifies this error; since its offset exceeds that of the RT-OPP, the measured reduction is even larger than predicted.""")

item(id='R18', pag=11, seccion='VI-D. Loss Comparison', tipo='eliminar',
     que='Sacar el cierre "Even so, the improvement is consistent...".',
     por='Repite las cifras del primer parrafo de las mediciones (18.8 y 47.9 %), que ya dice "the lowest measured losses at every point".',
     original=seg('Even so, the improvement is consistent: at the same harmonic compliance,', 'SV-GDPWM.'),
     propuesta='',
     nota='Si te gusta cerrar la subseccion con la "victoria", rechazalo: son 4 lineas.')

item(id='R19', pag=5, seccion='Captions de las Figs. 3, 5 y 10', tipo='cambio',
     que='Acortar tres captions.',
     por='Las captions de figuras a dos columnas ocupan el ancho completo: cada linea menos se gana en las dos columnas.',
     original=seg('\\caption{Implementation scheme: $dq$ current control, polar conversion of the', 'angle $\\theta$ of the PLL.}'),
     propuesta=r"""\caption{Implementation scheme: $dq$ current control, OPP lookup table addressed by $(M,\varphi)$ that seeds the real-time optimizer (RT-OPP), harmonic observer of the grid voltage, and pattern generation synchronized with the PLL angle $\theta$.}""",
     extras=[{'donde': 'Fig. 5 (patrones)',
              'original': seg('\\caption{(a) Pulse pattern over the grid angle for each $\\varphi$ of the', 'peaks and the zero crossings of the current.}'),
              'propuesta': r"""\caption{(a) Pulse pattern over the grid angle for each $\varphi$ of the table; (b) pattern at $M = 0.87$ and $\varphi = 0^\circ$; (c) switching events per $15^\circ$ of grid angle; (d) switching angles versus $M$ at $\varphi = 0^\circ$. Solid and dotted lines: current peaks and zero crossings.}"""},
             {'donde': 'Fig. 10 (compensacion)',
              'original': seg('\\caption{Measured harmonic compensation with the RT-OPP at 5~kW, with', 'spectrum without and with compensation.}'),
              'propuesta': r"""\caption{Measured harmonic compensation with the RT-OPP at 5~kW, with 8\pct{} fifth and seventh and 4\pct{} eleventh and thirteenth harmonics in the grid voltage. Top: grid voltage, grid current and converter voltage; compensation enabled at $t = 0.3$~s. Bottom: grid current spectrum.}"""}],
     nota='La caption de la Fig. 3 pierde "polar conversion... into M and phase delta" y "current displacement angle computed from the power references": ambas cosas las dice IV-B con todas sus letras.')

item(id='R20', pag=12, seccion='VII. Conclusions', tipo='cambio',
     que='Acortar el primer parrafo de las conclusiones.',
     por='Se juntan las dos ideas (restricciones lineales y modelo de perdidas) en una frase; mismas cifras.',
     original=seg('This work presented a loss-minimizing multipolar OPP for a grid-connected three-level SiC T-Type converter,', 'without any mixed-integer or global search.'),
     propuesta=r"""This work presented a loss-minimizing multipolar OPP for a grid-connected three-level SiC T-Type converter, together with a real-time stage that keeps it compliant with IEEE~519, and validated both on a 10~kW prototype. Replacing the integer level constraint by two linear inequalities on the virtual angles, and expressing the conduction and switching losses of the T-Type directly in those angles, turns the design into a continuous nonlinear program that minimizes the losses explicitly: with Ipopt in Julia, the complete $(M,\varphi)$ table with $d=19$ is obtained in about 45~min, without any mixed-integer or global search.""")

# Renumeracion para que la app muestre R1..R21 en orden de lectura
NUEVO = {'R1': 'R1', 'R5': 'R2', 'R4': 'R3', 'R2': 'R4', 'R3': 'R5', 'R6': 'R6', 'R6b': 'R7'}
for k in range(7, 21):
    NUEVO['R%d' % k] = 'R%d' % (k + 1)
def ren(t):
    return re.sub(r'\bR(\d+b?)\b', lambda m: NUEVO.get(m.group(0), m.group(0)), t)
for it in items[1:]:   # R0 ya usa la numeracion nueva
    for c in ('id', 'nota', 'marca', 'entendi'):
        it[c] = ren(it[c])

json.dump({'ronda': 3, 'fecha': '2026-12-03', 'titulo': 'Recortes para bajar a 11-12 paginas',
           'titulo_marca': 'Recorte propuesto', 'titulo_entendi': 'Por que:',
           'items': items}, open(os.path.join(OUT, 'ronda3.json'), 'w'), ensure_ascii=False, indent=1)
print(len(items), 'items')
