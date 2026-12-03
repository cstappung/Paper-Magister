/* App de revision del paper: muestra cada propuesta (comentario del autor,
   antes, despues, diferencias) y junta las respuestas en un .txt para Claude. */
(function () {
  'use strict';
  var R = window.RONDA;
  var ITEMS = R.items;
  var CLAVE = 'revision_paper_ronda' + R.ronda;
  var MARCA_DATOS = '=== DATOS PARA CLAUDE (no editar debajo de esta linea) ===';
  var MACROS = { '\\gv': '\\boldsymbol{\\gamma}', '\\av': '\\boldsymbol{\\alpha}', '\\pct': '\\%' };

  var ESTADOS = {
    aplicar:   { txt: 'Aplicar', k: 'A' },
    editar:    { txt: 'Aplicar con cambios', k: 'E' },
    otra:      { txt: 'Proponer otra cosa', k: 'O' },
    no:        { txt: 'No cambiar', k: 'N' },
    pendiente: { txt: 'Dejar pendiente', k: 'P' },
    explica:   { txt: 'Explicame mas', k: 'X' },
    ok:        { txt: 'Entendido, ok', k: 'A' },
    desacuerdo:{ txt: 'No estoy de acuerdo', k: 'O' },
    responder: { txt: 'Responder', k: 'R' }
  };

  // ---------------------------------------------------------------- estado
  var st = { resp: {}, actual: 0, tab: 'diff' };
  var hayStorage = true;
  function cargar() {
    try {
      var g = localStorage.getItem(CLAVE);
      if (g) { var o = JSON.parse(g); st.resp = o.resp || {}; st.actual = o.actual || 0; }
    } catch (e) { hayStorage = false; }
  }
  function guardar() {
    try { localStorage.setItem(CLAVE, JSON.stringify({ resp: st.resp, actual: st.actual })); }
    catch (e) { hayStorage = false; }
  }
  function resp(id) { return st.resp[id] || (st.resp[id] = {}); }
  function respondida(it) { var r = st.resp[it.id]; return !!(r && r.estado); }

  // ---------------------------------------------------------------- tipos
  function tieneCambio(it) {
    if (it.tipo === 'info') return false;
    if (it.tipo === 'eliminar' || it.tipo === 'mover') return true;
    return !!it.propuesta;
  }
  function botonesDe(it) {
    if (it.tipo === 'info') return ['ok', 'desacuerdo', 'explica', 'pendiente'];
    if (tieneCambio(it)) return ['aplicar', 'editar', 'otra', 'no', 'explica', 'pendiente'];
    return ['responder', 'pendiente'];
  }
  function propuestaElegida(it) {
    var r = st.resp[it.id] || {};
    var o = r.opcion || 0;
    if (o > 0 && it.opciones[o - 1]) return it.opciones[o - 1].texto;
    return it.propuesta;
  }

  // ---------------------------------------------------------------- LaTeX -> HTML
  function esc(s) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
  function quitarBloques(t, cmds) {
    cmds.forEach(function (c) {
      var pat = '\\' + c + '{', i;
      while ((i = t.indexOf(pat)) >= 0) {
        var j = i + pat.length, d = 1;
        while (j < t.length && d > 0) { if (t[j] === '{') d++; else if (t[j] === '}') d--; j++; }
        t = t.slice(0, i) + t.slice(j);
      }
    });
    return t;
  }
  function limpiar(t) {
    t = (t || '').replace(/(^|[^\\])%.*$/gm, '$1');
    return quitarBloques(t, ['upd', 'old', 'sug', 'com']);
  }
  function esCodigo(it, t) {
    return /\\begin\{|\\label\{|&|\\\\\s*$/m.test(t) || (/\\(frac|sum|int|big|mathbf|left)/.test(t) && t.indexOf('$') < 0);
  }
  function textoAHtml(s) {
    s = esc(s);
    s = s.replace(/\\pct\{\}/g, '%').replace(/~/g, ' ')
      .replace(/``/g, '“').replace(/''/g, '”')
      .replace(/---/g, '—').replace(/--/g, '–')
      .replace(/\\dots/g, '…').replace(/\\%/g, '%')
      .replace(/\\cite\{([^}]*)\}/g, function (m, a) { return '<c-ite>[' + a.replace(/,/g, ', ') + ']</c-ite>'; })
      .replace(/\\eqref\{([^}]*)\}/g, '<c-ref>($1)</c-ref>')
      .replace(/\\ref\{([^}]*)\}/g, '<c-ref>[$1]</c-ref>')
      .replace(/\\textit\{([^}]*)\}/g, '<i>$1</i>').replace(/\\emph\{([^}]*)\}/g, '<i>$1</i>')
      .replace(/\\textbf\{([^}]*)\}/g, '<b>$1</b>')
      .replace(/\\\\/g, ' ');
    return s;
  }
  function mate(m) {
    try { return katex.renderToString(m, { throwOnError: false, macros: MACROS }); }
    catch (e) { return '<code>' + esc(m) + '</code>'; }
  }
  // Tokens: matematica $...$ como un solo token; el resto por palabras.
  function tokens(t) {
    var out = [], re = /\$[^$]*\$|\S+/g, m;
    t = t.replace(/\$([^$]*)\$/g, function (x) { return x.replace(/\s+/g, '\u0001'); });
    while ((m = re.exec(t))) out.push(m[0].replace(/\u0001/g, ' '));
    // une tokens de una misma formula que quedaron partidos
    var r = [], buf = null;
    out.forEach(function (w) {
      if (buf !== null) { buf += ' ' + w; if ((buf.match(/\$/g) || []).length % 2 === 0) { r.push(buf); buf = null; } return; }
      if ((w.match(/\$/g) || []).length % 2 === 1) { buf = w; return; }
      r.push(w);
    });
    if (buf !== null) r.push(buf);
    return r;
  }
  function tokHtml(w, codigo) {
    if (codigo) return esc(w);
    return w.split(/(\$[^$]*\$)/).map(function (p) {
      return /^\$[^$]*\$$/.test(p) ? mate(p.slice(1, -1)) : textoAHtml(p);
    }).join('');
  }
  function lcs(a, b) {
    var n = a.length, m = b.length, i, j;
    var T = []; for (i = 0; i <= n; i++) { T.push(new Uint16Array(m + 1)); }
    for (i = n - 1; i >= 0; i--) for (j = m - 1; j >= 0; j--)
      T[i][j] = a[i] === b[j] ? T[i + 1][j + 1] + 1 : Math.max(T[i + 1][j], T[i][j + 1]);
    var ops = []; i = 0; j = 0;
    while (i < n && j < m) {
      if (a[i] === b[j]) { ops.push(['=', a[i]]); i++; j++; }
      else if (T[i + 1][j] >= T[i][j + 1]) { ops.push(['-', a[i]]); i++; }
      else { ops.push(['+', b[j]]); j++; }
    }
    while (i < n) ops.push(['-', a[i++]]);
    while (j < m) ops.push(['+', b[j++]]);
    return ops;
  }
  function render(t, codigo) {
    t = limpiar(t);
    if (!t.trim()) return '';
    if (codigo) return '<pre class="tex">' + esc(t.trim()) + '</pre>';
    return t.trim().split(/\n\s*\n/).map(function (par) {
      return '<p>' + tokens(par).map(function (w) { return tokHtml(w, false); }).join(' ') + '</p>';
    }).join('');
  }
  function renderDiff(a, b, codigo) {
    a = limpiar(a); b = limpiar(b);
    var ops = lcs(tokens(a), tokens(b)), html = [], i;
    for (i = 0; i < ops.length; i++) {
      var o = ops[i], h = tokHtml(o[1], codigo);
      html.push(o[0] === '=' ? h : o[0] === '-' ? '<del>' + h + '</del>' : '<ins>' + h + '</ins>');
    }
    var s = html.join(' ').replace(/<\/del> <del>/g, ' ').replace(/<\/ins> <ins>/g, ' ');
    return codigo ? '<pre class="tex">' + s + '</pre>' : '<p>' + s + '</p>';
  }

  // ---------------------------------------------------------------- lista
  var $ = function (id) { return document.getElementById(id); };
  function colorEstado(e) { return e ? 'e-' + e : ''; }
  function pintarLista() {
    var f = $('fEstado').value, q = $('fBuscar').value.toLowerCase(), ul = $('items');
    var html = [], ultima = null;
    ITEMS.forEach(function (it, i) {
      var r = st.resp[it.id] || {};
      if (f === 'pendientes' && r.estado) return;
      if (f === 'respondidas' && !r.estado) return;
      var hay = (it.id + ' ' + it.seccion + ' ' + it.marca + ' ' + it.entendi).toLowerCase();
      if (q && hay.indexOf(q) < 0) return;
      var grupo = it.seccion;
      if (grupo !== ultima) { html.push('<li class="grupo">' + esc(grupo) + '</li>'); ultima = grupo; }
      html.push('<li class="it' + (i === st.actual ? ' activo' : '') + '" data-i="' + i + '">' +
        '<span class="pt ' + colorEstado(r.estado) + '"></span><span class="id">' + it.id + '</span>' +
        '<span class="res">' + esc(it.marca) + '</span></li>');
    });
    ul.innerHTML = html.join('') || '<li class="grupo">Nada con ese filtro</li>';
    var n = ITEMS.filter(respondida).length;
    $('pfill').style.width = (100 * n / ITEMS.length) + '%';
    $('ptexto').textContent = n + ' de ' + ITEMS.length + ' respondidas';
    var act = ul.querySelector('.activo'); if (act) act.scrollIntoView({ block: 'nearest' });
  }

  // ---------------------------------------------------------------- tarjeta
  function bloqueAntesDespues(a, b, codigo, borra) {
    var dA = render(a, codigo) || '<span class="vacio">(no habia texto: se agrega)</span>';
    var dB = borra ? '<span class="vacio">(se borra)</span>' : (render(b, codigo) || '<span class="vacio">(se borra)</span>');
    if (st.tab === 'diff') {
      var d = (!limpiar(a).trim()) ? render(b, codigo) : renderDiff(a, borra ? '' : b, codigo);
      return '<div class="texto">' + d + '</div><div class="leyenda"><del>tachado rojo</del> = se saca &nbsp; <ins>verde</ins> = se agrega</div>';
    }
    if (st.tab === 'tex') {
      return '<div class="dos"><div class="antes"><h3>Antes (LaTeX)</h3><pre class="tex">' + esc(a || '') +
        '</pre></div><div class="despues"><h3>Despues (LaTeX)</h3><pre class="tex">' + esc(borra ? '' : (b || '')) + '</pre></div></div>';
    }
    return '<div class="dos texto"><div class="antes"><h3>Antes</h3>' + dA + '</div><div class="despues"><h3>Despues</h3>' + dB + '</div></div>';
  }

  function pintarTarjeta() {
    var it = ITEMS[st.actual], r = resp(it.id), cambio = tieneCambio(it);
    var codigo = esCodigo(it, (it.original || '') + (it.propuesta || ''));
    var h = [];
    h.push('<div class="tarjeta"><div class="cab"><h1>' + it.id + '</h1><span class="sec2">' + esc(it.seccion) +
      (it.pag ? ' &middot; pagina ' + it.pag + ' del PDF' : '') + '</span><span class="chip t-' + it.tipo + '">' +
      ({ cambio: 'Cambio de texto', eliminar: 'Borrar texto', mover: 'Mover texto', pregunta: 'Pregunta', info: 'Revision (sin cambio)' })[it.tipo] +
      '</span><span class="chip estado ' + colorEstado(r.estado) + '">' + (r.estado ? ESTADOS[r.estado].txt : 'Sin responder') + '</span></div>');

    // Comentario del autor
    h.push('<section class="bloque"><h2>' + esc(R.titulo_marca || 'Tu comentario en el PDF') + '</h2><div class="marca"><div><div class="cita">' + esc(it.marca) +
      '</div><div class="entendi"><b>' + esc(R.titulo_entendi || 'Como lo entendi:') + '</b> ' + esc(it.entendi) + '</div></div><div class="recortes">' +
      (it.imgs || []).map(function (s) { return '<img src="' + s + '" alt="Recorte de tu anotacion">'; }).join('') + '</div></div></section>');

    // Antes / despues
    if (it.original || it.propuesta) {
      var titulo = cambio ? 'Antes y despues' : 'Texto al que apunta tu comentario';
      h.push('<section class="bloque"><h2>' + titulo + '</h2>');
      if (cambio) {
        h.push('<div class="tabs"><button data-tab="diff" class="' + (st.tab === 'diff' ? 'on' : '') + '">Cambios marcados</button>' +
          '<button data-tab="lado" class="' + (st.tab === 'lado' ? 'on' : '') + '">Antes / Despues</button>' +
          '<button data-tab="tex" class="' + (st.tab === 'tex' ? 'on' : '') + '">LaTeX</button></div>');
        if (it.opciones.length) {
          h.push('<div class="opciones" style="margin-bottom:12px">');
          [{ titulo: 'A: propuesta principal', texto: it.propuesta }].concat(it.opciones).forEach(function (o, k) {
            var on = (r.opcion || 0) === k;
            h.push('<label class="opcion' + (on ? ' on' : '') + '"><input type="radio" name="op" value="' + k + '"' + (on ? ' checked' : '') +
              '><div><b>' + esc(o.titulo) + '</b></div></label>');
          });
          h.push('</div>');
        }
        h.push(bloqueAntesDespues(it.original, propuestaElegida(it), codigo, it.tipo === 'eliminar' || (it.tipo === 'mover' && !it.propuesta)));
        if (it.ver_antes || it.ver_despues) {
          var dm = function (x) { try { return katex.renderToString(x, { displayMode: true, throwOnError: false, macros: MACROS }); } catch (e) { return esc(x); } };
          h.push('<div class="dos" style="margin-top:12px"><div class="antes"><h3>Asi se ve antes</h3>' + dm(it.ver_antes || '') +
            '</div><div class="despues"><h3>Asi se ve despues</h3>' + dm(it.ver_despues || '') + '</div></div>');
        }
      } else {
        h.push('<div class="texto">' + (codigo ? '<pre class="tex">' + esc(limpiar(it.original)) + '</pre>' : render(it.original)) + '</div>');
      }
      h.push('</section>');
    }

    // Cambios asociados
    if (it.extras && it.extras.length) {
      h.push('<section class="bloque"><h2>Si aplicas, tambien cambia</h2>');
      it.extras.forEach(function (x) {
        var cx = esCodigo(it, x.original + x.propuesta);
        h.push('<div class="extra"><div class="donde">' + esc(x.donde) + '</div>' +
          bloqueAntesDespues(x.original, x.propuesta, cx, !x.propuesta) + '</div>');
      });
      h.push('</section>');
    }

    if (it.nota) h.push('<section class="bloque nota"><h2>Nota de Claude</h2><div class="txt">' + esc(it.nota) + '</div></section>');

    // Decision
    h.push('<section class="bloque decision"><h2>Tu respuesta</h2><div class="botones">');
    botonesDe(it).forEach(function (e) {
      h.push('<button data-e="' + e + '" class="' + (r.estado === e ? 'on ' + colorEstado(e) : '') + '">' + ESTADOS[e].txt +
        ' <span class="k">' + ESTADOS[e].k + '</span></button>');
    });
    h.push('</div>');
    if (r.estado === 'editar') {
      h.push('<label>Texto final (LaTeX). Editalo como quieras; esto es lo que se aplicara:</label>' +
        '<textarea id="tEdit">' + esc(r.texto != null ? r.texto : (propuestaElegida(it) || '')) + '</textarea>');
    }
    var ph = {
      otra: 'Describe el cambio que prefieres (o pega el texto que quieres).',
      explica: 'Que parte no queda clara.',
      desacuerdo: 'Que no te convence.',
      responder: 'Tu respuesta.',
      pendiente: 'Opcional: por que queda pendiente.'
    }[r.estado] || 'Comentario opcional para Claude.';
    h.push('<label>Comentario</label><textarea id="tCom" class="coment" placeholder="' + ph + '">' + esc(r.comentario || '') + '</textarea>');
    h.push('<div class="ayuda">Atajos: flechas izquierda/derecha para moverte; las letras de cada boton para responder (fuera de los cuadros de texto). Todo se guarda solo en este navegador' +
      (hayStorage ? '.' : ' <b>(no disponible aqui: genera el archivo antes de cerrar)</b>.') + '</div></section>');

    h.push('<div class="nav"><button id="bAnt"' + (st.actual === 0 ? ' disabled' : '') + '>&larr; Anterior</button>' +
      '<button id="bSig" class="prim">' + (st.actual === ITEMS.length - 1 ? 'Ver resumen' : 'Siguiente &rarr;') + '</button></div></div>');
    $('panel').innerHTML = h.join('');
    $('panel').scrollTop = 0;
    enlazarTarjeta(it);
  }

  function enlazarTarjeta(it) {
    var p = $('panel');
    p.querySelectorAll('.tabs button').forEach(function (b) {
      b.onclick = function () { st.tab = b.getAttribute('data-tab'); pintarTarjeta(); };
    });
    p.querySelectorAll('.opcion input').forEach(function (inp) {
      inp.onchange = function () { var r = resp(it.id); r.opcion = +inp.value; if (r.estado === 'editar') r.texto = null; guardar(); pintarTarjeta(); };
    });
    p.querySelectorAll('.botones button').forEach(function (b) {
      b.onclick = function () { decidir(it, b.getAttribute('data-e')); };
    });
    var te = $('tEdit'); if (te) te.oninput = function () { resp(it.id).texto = te.value; guardar(); };
    var tc = $('tCom'); tc.oninput = function () { resp(it.id).comentario = tc.value; guardar(); };
    p.querySelectorAll('.recortes img').forEach(function (im) {
      im.onclick = function () { $('modalImg').src = im.src; $('modal').classList.remove('oculto'); };
    });
    $('bAnt').onclick = function () { ir(st.actual - 1); };
    $('bSig').onclick = function () { if (st.actual === ITEMS.length - 1) resumen(); else ir(st.actual + 1); };
  }

  function decidir(it, e) {
    var r = resp(it.id);
    r.estado = (r.estado === e) ? null : e;
    if (r.estado === 'editar' && r.texto == null) r.texto = propuestaElegida(it) || '';
    r.ts = new Date().toISOString();
    guardar(); pintarLista(); pintarTarjeta();
    if (['otra', 'explica', 'desacuerdo', 'responder', 'editar'].indexOf(r.estado) >= 0) {
      var t = $(r.estado === 'editar' ? 'tEdit' : 'tCom'); if (t) t.focus();
    }
  }
  function ir(i) {
    if (i < 0 || i >= ITEMS.length) return;
    st.actual = i; guardar(); pintarLista(); pintarTarjeta();
  }

  // ---------------------------------------------------------------- resumen
  function resumen() {
    var h = ['<div class="tarjeta resumen"><div class="cab"><h1>Resumen</h1><span class="sec2">' +
      ITEMS.filter(respondida).length + ' de ' + ITEMS.length + ' respondidas</span></div><section class="bloque"><table><tr><th>Item</th><th>Tu comentario</th><th>Respuesta</th><th>Comentario</th></tr>'];
    ITEMS.forEach(function (it, i) {
      var r = st.resp[it.id] || {};
      h.push('<tr><td class="id" data-i="' + i + '">' + it.id + '</td><td>' + esc(it.marca) + '</td><td>' +
        (r.estado ? ESTADOS[r.estado].txt + (r.opcion ? ' (opcion ' + String.fromCharCode(65 + r.opcion) + ')' : '') : '<span class="vacio">sin responder</span>') +
        '</td><td>' + esc(r.comentario || '') + '</td></tr>');
    });
    h.push('</table></section><p><button class="prim" id="bExp2">Generar archivo para Claude</button></p></div>');
    $('panel').innerHTML = h.join('');
    $('panel').querySelectorAll('td.id').forEach(function (td) { td.onclick = function () { ir(+td.getAttribute('data-i')); }; });
    $('bExp2').onclick = exportar;
  }

  // ---------------------------------------------------------------- exportar / importar
  function exportar() {
    var L = [], n = ITEMS.filter(respondida).length;
    L.push('RESPUESTAS - Ronda ' + R.ronda + ' - ' + R.titulo);
    L.push('Generado: ' + new Date().toLocaleString());
    L.push('Respondidas: ' + n + ' de ' + ITEMS.length);
    L.push('');
    ITEMS.forEach(function (it) {
      var r = st.resp[it.id] || {};
      L.push('[' + it.id + '] ' + it.seccion + ' -- ' + (r.estado ? ESTADOS[r.estado].txt.toUpperCase() : 'SIN RESPONDER') +
        (r.opcion ? ' (opcion ' + String.fromCharCode(65 + r.opcion) + ')' : ''));
      L.push('  Tu comentario: ' + it.marca);
      if (r.comentario) L.push('  Comentario: ' + r.comentario.replace(/\n/g, '\n    '));
      if (r.estado === 'editar' && r.texto) L.push('  Texto final:\n    ' + r.texto.replace(/\n/g, '\n    '));
      L.push('');
    });
    var datos = { ronda: R.ronda, generado: new Date().toISOString(), respuestas: {} };
    ITEMS.forEach(function (it) {
      var r = st.resp[it.id];
      if (r && (r.estado || r.comentario)) datos.respuestas[it.id] = {
        estado: r.estado || null, opcion: r.opcion || 0, comentario: r.comentario || '',
        texto: r.estado === 'editar' ? (r.texto || '') : undefined
      };
    });
    L.push(MARCA_DATOS);
    L.push(JSON.stringify(datos, null, 1));
    var contenido = L.join('\n'), nombre = 'respuestas_ronda' + R.ronda + '.txt';
    try {
      var blob = new Blob([contenido], { type: 'text/plain;charset=utf-8' });
      var a = document.createElement('a');
      a.href = URL.createObjectURL(blob); a.download = nombre;
      document.body.appendChild(a); a.click(); a.remove();
      aviso('Listo: se descargo ' + nombre + '. Pasaselo a Claude en el chat.');
    } catch (e) {
      $('panel').innerHTML = '<div class="tarjeta"><section class="bloque"><h2>Copia este texto y pegalo en el chat</h2><textarea style="width:100%;min-height:60vh">' +
        esc(contenido) + '</textarea></section></div>';
    }
  }
  function importar(file) {
    var fr = new FileReader();
    fr.onload = function () {
      try {
        var t = String(fr.result), i = t.indexOf(MARCA_DATOS);
        var d = JSON.parse(i >= 0 ? t.slice(i + MARCA_DATOS.length) : t);
        if (d.ronda !== R.ronda && !confirm('El archivo es de la ronda ' + d.ronda + ' y esta app es de la ronda ' + R.ronda + '. Importar igual?')) return;
        Object.keys(d.respuestas || {}).forEach(function (id) {
          var x = d.respuestas[id];
          st.resp[id] = { estado: x.estado, opcion: x.opcion || 0, comentario: x.comentario || '', texto: x.texto != null ? x.texto : null };
        });
        guardar(); pintarLista(); pintarTarjeta(); aviso('Respuestas importadas.');
      } catch (e) { aviso('No pude leer ese archivo.'); }
    };
    fr.readAsText(file);
  }
  var tAviso;
  function aviso(m) { var a = $('aviso'); a.textContent = m; a.classList.remove('oculto'); clearTimeout(tAviso); tAviso = setTimeout(function () { a.classList.add('oculto'); }, 4000); }

  // ---------------------------------------------------------------- inicio
  cargar();
  if (st.actual >= ITEMS.length) st.actual = 0;
  $('tituloRonda').textContent = 'Revision del paper - Ronda ' + R.ronda;
  $('subtitulo').textContent = R.titulo + ' (' + R.fecha + ')';
  document.title = 'Revision ronda ' + R.ronda;
  $('items').onclick = function (ev) { var li = ev.target.closest('li.it'); if (li) ir(+li.getAttribute('data-i')); };
  $('fEstado').onchange = pintarLista; $('fBuscar').oninput = pintarLista;
  $('btnExport').onclick = exportar; $('btnResumen').onclick = resumen;
  $('fImport').onchange = function () { if (this.files[0]) importar(this.files[0]); this.value = ''; };
  $('modal').onclick = function () { $('modal').classList.add('oculto'); };
  document.addEventListener('keydown', function (ev) {
    if (/TEXTAREA|INPUT|SELECT/.test(ev.target.tagName) || ev.ctrlKey || ev.metaKey || ev.altKey) return;
    if (ev.key === 'ArrowRight') { ir(st.actual + 1); ev.preventDefault(); return; }
    if (ev.key === 'ArrowLeft') { ir(st.actual - 1); ev.preventDefault(); return; }
    if (ev.key === 'Escape') { $('modal').classList.add('oculto'); return; }
    var it = ITEMS[st.actual], k = ev.key.toUpperCase();
    var e = botonesDe(it).filter(function (x) { return ESTADOS[x].k === k; })[0];
    if (e) { decidir(it, e); ev.preventDefault(); }
  });
  pintarLista(); pintarTarjeta();
})();
