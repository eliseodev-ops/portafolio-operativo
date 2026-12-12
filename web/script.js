/* Portafolio operativo: JS vanilla, sin modulos ni fetch (funciona abriendo index.html con file://). */
(function () {
  'use strict';

  // Marca que hay JS: sin JS se muestran ambos casos y no aparecen las pestanas.
  document.documentElement.classList.add('js');

  /* 0. Idioma ES / EN. El HTML esta en espanol (texto base, lo que se ve sin JS).
        La traduccion al ingles vive aca: cada elemento con data-i18n="clave" (o
        data-i18n-aria="clave") se reemplaza por EN[clave]. Texto nuevo = clave nueva en ambos lados. */
  var EN = {
    'cab-1': `Skip to content`,
    'cab-2': `Home`,
    'cab-3': `Capabilities`,
    'cab-4': `Services`,
    'cab-5': `Cases`,
    'cab-6': `Process`,
    'cab-7': `Contact`,
    'inicio-1': `Custom development · Behind the scenes`,
    'inicio-2': `Management tools and operations automation, with a closed scope.`,
    'inicio-3': `I build internal management applications, stock, cash and operations control systems, and data pipelines. I work with concrete deliverables, clear acceptance criteria and behind-the-scenes execution.`,
    'inicio-4': `View cases`,
    'inicio-5': `Get in touch`,
    'inicio-6': `<strong>Closed scope.</strong> What goes in, what comes out and what is left out, in writing.`,
    'inicio-7': `<strong>Acceptance criteria.</strong> Concrete checks defined before starting.`,
    'inicio-8': `<strong>Behind-the-scenes execution.</strong> You deal with your client; I deliver the work.`,
    'capacidades-1': `Capabilities and technical stack`,
    'capacidades-2': `Python`,
    'capacidades-3': `Applications with Flet and PyQt6, scripts and process automation.`,
    'capacidades-4': `Databases`,
    'capacidades-5': `Supabase, SQL and structured Google Sheets.`,
    'capacidades-6': `Data validation`,
    'capacidades-7': `Input normalization and business rules that warn without stopping the process.`,
    'capacidades-8': `Multiplatform packaging`,
    'capacidades-9': `Delivery ready to install and use.`,
    'modalidades-1': `Service models`,
    'modalidades-2': `Model 1`,
    'modalidades-3': `Data pipeline and operations automation`,
    'modalidades-4': `For teams that load and cross-check data by hand (spreadsheets, CSV, exports). I deliver a utility that reads, validates and transforms the data, and produces a report with warnings.`,
    'modalidades-5': `Rate: quote based on scope.`,
    'modalidades-6': `Model 2`,
    'modalidades-7': `Custom internal management application`,
    'modalidades-8': `Desktop application or lightweight web app with a database, for stock, cash, sales and operations, with user roles when needed.`,
    'modalidades-9': `Rate: quote based on scope.`,
    'modalidades-10': `Model 3`,
    'modalidades-11': `Technical backend arm / white-label`,
    'modalidades-12': `For partners and agencies: I carry out the development without exposing my brand. You deal with the end client; I deliver code and documentation.`,
    'modalidades-13': `Rate: quote based on scope.`,
    'casos-1': `Architecture and demonstration cases`,
    'casos-2': `Case A · Full system`,
    'casos-3': `Case B · Reproducible demo`,
    'casos-4': `Case A: integrated food service management system`,
    'casos-5': `<span class="insignia">Case study</span> System built and running. Architecture in Python/Flet with a Supabase database. Client names and data are omitted.`,
    'casos-6': `Inventory`,
    'casos-7': `Stock control with minimum-stock alerts.`,
    'casos-8': `Production batches`,
    'casos-9': `Production batch records.`,
    'casos-10': `Sales with auditing`,
    'casos-11': `Sales records with auditing of operations.`,
    'casos-12': `Roles`,
    'casos-13': `Users with differentiated permissions.`,
    'casos-14': `Cash and treasury`,
    'casos-15': `Cash and treasury breakdown.`,
    'casos-16': `Case B: daily batch control`,
    'casos-17': `<span class="insignia insignia-simulado">Simulated data</span> Python utility (<code>procesar_lote.py</code>, standard library only). It takes the catalog and the day's movements, calculates final stock and minimum replenishment, and generates a CSV and a report. File and field names are kept as in the original (Spanish) data.`,
    'casos-18': `Input`,
    'casos-19': `Business rules`,
    'casos-20': `<code>COMPRA</code> (purchase) adds; <code>VENTA</code> (sale) and <code>MERMA</code> (waste) subtract.`,
    'casos-21': `Status <code>REPONER</code> (restock) if final stock falls below the minimum stock.`,
    'casos-22': `Minimum replenishment: what is missing up to the minimum stock, times unit cost, with no extra buffer.`,
    'casos-23': `An invalid row or an unknown SKU is discarded with a warning; processing continues.`,
    'casos-24': `Verified output`,
    'casos-25': `Product`,
    'casos-26': `Final stock`,
    'casos-27': `Minimum stock`,
    'casos-28': `Status`,
    'casos-29': `Replenishment cost`,
    'casos-30': `8.5`, 'casos-31': `10.0`, 'casos-32': `1425.00`,
    'casos-33': `3.5`, 'casos-34': `5.0`, 'casos-35': `3150.00`,
    'casos-36': `25.0`, 'casos-37': `30.0`, 'casos-38': `1600.00`,
    'casos-39': `Minimum replenishment total`,
    'casos-40': `6175.00`,
    'casos-41': `Values exactly as written in the output CSV (decimal point). The report prints the total as $6.175,00 (Argentine format: dot for thousands, comma for decimals).`,
    'casos-42': `<strong>Warning detected:</strong> movimientos_dia.csv, fila 5: el SKU 'INS-99' no existe en el catálogo. Movimiento descartado. (English: SKU 'INS-99' is not in the catalog. Movement discarded.)`,
    'casos-43': `The script is covered by 11 automated tests: decimal comma, <code>;</code> separator, lowercase or space-padded SKUs, duplicates, invalid quantities, negative stock and missing file.`,
    'proceso-1': `Work process`,
    'proceso-2': `<h3>Discovery and spec sheet</h3><p>We define the goal, inputs, outputs with real examples and acceptance criteria in writing.</p>`,
    'proceso-3': `<h3>Architecture and audit</h3><p>I review the spec, flag doubtful assumptions and propose the architecture before coding.</p>`,
    'proceso-4': `<h3>Development and testing</h3><p>I develop in short stages, with tests on edge cases.</p>`,
    'proceso-5': `<h3>Delivery and documentation</h3><p>I deliver with usage instructions and verification against the agreed criteria.</p>`,
    'contacto-1': `Contact`,
    'contacto-2': `Tell me what you want to organize or automate. The template below makes the first conversation faster.`,
    'contacto-3': `Copy email`,
    'contacto-4': `Inquiry template`,
    'contacto-5': `Hi Eliseo, I would like to ask about model [1 / 2 / 3].\n\n1. Process or operation I want to organize:\n2. What is used today (spreadsheets, CSV, a system, paper):\n3. Concrete result I need (report, application, automation):\n4. Desired timeline:`,
    'contacto-6': `Copy template`,
    'pie-1': `Eliseo Saucedo · Custom management tool development. Case B uses simulated data.`,
    'aria-1': `Sections`,
    'aria-2': `Choose case`,
    'aria-3': `Table catalogo_stock.csv`,
    'aria-4': `Table movimientos_dia.csv`,
    'aria-5': `Generated stock summary`
  };
  var META_EN = {
    title: 'Eliseo Saucedo | Custom management tools and automation',
    desc: 'Internal management applications, stock and operations control, and data pipelines built to order, with closed scope and documented delivery.'
  };
  var MSG = {
    es: { pendiente: 'Este dato todavía no está completado.', ok: 'Copiado al portapapeles.', fallo: 'No se pudo copiar. Seleccioná el texto y copialo a mano.' },
    en: { pendiente: 'This detail has not been filled in yet.', ok: 'Copied to the clipboard.', fallo: 'Could not copy. Select the text and copy it manually.' }
  };

  // Orden: ?lang= en la URL, preferencia guardada con el boton, idioma del navegador (es* = espanol; otro = ingles).
  function elegirIdioma(search, guardado, idiomas) {
    var q = /[?&]lang=(es|en)(?:&|$)/i.exec(search || '');
    if (q) { return q[1].toLowerCase(); }
    if (guardado === 'es' || guardado === 'en') { return guardado; }
    var primero = (idiomas && idiomas[0]) || 'es';
    return /^es(?:[-_]|$)/i.test(primero) ? 'es' : 'en';
  }

  var idioma = 'es';
  var nodosTexto = Array.prototype.slice.call(document.querySelectorAll('[data-i18n]'));
  var nodosAria = Array.prototype.slice.call(document.querySelectorAll('[data-i18n-aria]'));
  var botonesIdioma = document.querySelectorAll('[data-lang]');
  var metaDescripcion = document.querySelector('meta[name="description"]');
  var ES_META = { title: document.title, desc: metaDescripcion ? metaDescripcion.content : '' };
  nodosTexto.forEach(function (el) { el._es = el.innerHTML; });
  nodosAria.forEach(function (el) { el._es = el.getAttribute('aria-label'); });

  function msg(clave) { return MSG[idioma][clave]; }

  function aplicarIdioma(lang) {
    idioma = lang;
    nodosTexto.forEach(function (el) {
      var k = el.getAttribute('data-i18n');
      el.innerHTML = (lang === 'en' && EN[k] !== undefined) ? EN[k] : el._es;
    });
    nodosAria.forEach(function (el) {
      var k = el.getAttribute('data-i18n-aria');
      el.setAttribute('aria-label', (lang === 'en' && EN[k] !== undefined) ? EN[k] : el._es);
    });
    document.documentElement.lang = lang;
    document.title = lang === 'en' ? META_EN.title : ES_META.title;
    if (metaDescripcion) { metaDescripcion.content = lang === 'en' ? META_EN.desc : ES_META.desc; }
    botonesIdioma.forEach(function (b) {
      b.setAttribute('aria-pressed', b.getAttribute('data-lang') === lang ? 'true' : 'false');
    });
  }

  botonesIdioma.forEach(function (b) {
    b.addEventListener('click', function () {
      var lang = b.getAttribute('data-lang');
      aplicarIdioma(lang);
      try { localStorage.setItem('idioma', lang); } catch (e) { /* sin almacenamiento: no se recuerda */ }
    });
  });

  var guardado = null;
  try { guardado = localStorage.getItem('idioma'); } catch (e) { guardado = null; }
  var inicial = elegirIdioma(location.search, guardado, navigator.languages || [navigator.language]);
  if (inicial !== 'es') { aplicarIdioma(inicial); }

  /* 1. Enlace activo de la navegacion segun la seccion visible */
  var enlaces = document.querySelectorAll('.nav a[href^="#"]');
  var porId = {};
  enlaces.forEach(function (a) { porId[a.getAttribute('href').slice(1)] = a; });

  if ('IntersectionObserver' in window) {
    var observador = new IntersectionObserver(function (entradas) {
      entradas.forEach(function (e) {
        if (!e.isIntersecting) { return; }
        enlaces.forEach(function (a) { a.classList.remove('activo'); a.removeAttribute('aria-current'); });
        var activo = porId[e.target.id];
        if (activo) { activo.classList.add('activo'); activo.setAttribute('aria-current', 'true'); }
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    document.querySelectorAll('main section[id]').forEach(function (s) { observador.observe(s); });
  }

  /* 2. Selector de caso (Caso A / Caso B) */
  var pestanas = Array.prototype.slice.call(document.querySelectorAll('[role="tab"]'));

  function mostrarCaso(idPanel) {
    pestanas.forEach(function (p) {
      var esta = p.getAttribute('aria-controls') === idPanel;
      p.setAttribute('aria-selected', esta ? 'true' : 'false');
      p.tabIndex = esta ? 0 : -1;
      document.getElementById(p.getAttribute('aria-controls')).hidden = !esta;
    });
  }

  pestanas.forEach(function (p, i) {
    p.addEventListener('click', function () { mostrarCaso(p.getAttribute('aria-controls')); });
    p.addEventListener('keydown', function (ev) {
      var salto = ev.key === 'ArrowRight' ? 1 : ev.key === 'ArrowLeft' ? -1 : 0;
      if (!salto) { return; }
      var destino = pestanas[(i + salto + pestanas.length) % pestanas.length];
      mostrarCaso(destino.getAttribute('aria-controls'));
      destino.focus();
    });
  });
  if (pestanas.length) { mostrarCaso('caso-a'); }

  /* 3. Copia rapida de contacto y plantilla */
  var aviso = document.getElementById('aviso-copia');
  var temporizador;

  function avisar(mensaje) {
    aviso.textContent = mensaje;
    clearTimeout(temporizador);
    temporizador = setTimeout(function () { aviso.textContent = ''; }, 3500);
  }

  // Alternativa para file:// o navegadores sin Clipboard API.
  function copiaManual(texto) {
    return new Promise(function (ok, fallo) {
      var area = document.createElement('textarea');
      area.value = texto;
      area.setAttribute('readonly', '');
      area.style.position = 'fixed';
      area.style.opacity = '0';
      document.body.appendChild(area);
      area.select();
      var copiado = false;
      try { copiado = document.execCommand('copy'); } catch (e) { copiado = false; }
      document.body.removeChild(area);
      if (copiado) { ok(); } else { fallo(new Error('copia no disponible')); }
    });
  }

  function copiarTexto(texto) {
    var viaApi = (navigator.clipboard && window.isSecureContext)
      ? navigator.clipboard.writeText(texto)
      : Promise.reject(new Error('sin Clipboard API'));
    return viaApi.catch(function () { return copiaManual(texto); });
  }

  document.querySelectorAll('[data-copiar-desde]').forEach(function (boton) {
    boton.addEventListener('click', function () {
      var origen = document.getElementById(boton.getAttribute('data-copiar-desde'));
      var texto = origen ? origen.textContent.trim() : '';
      if (!texto || texto.indexOf('[COMPLETAR') !== -1) {
        avisar(msg('pendiente'));
        return;
      }
      copiarTexto(texto).then(
        function () { avisar(msg('ok')); },
        function () { avisar(msg('fallo')); }
      );
    });
  });
})();
