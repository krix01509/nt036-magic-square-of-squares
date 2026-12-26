/* eslint-disable no-var */
window.NT036 = window.NT036 || {};

window.NT036.CHAPTERS = (function () {
  "use strict";

  var DATA = window.NT036.DATA;
  var MATH = window.NT036.MATH;

  var ICON_CHECK =
    '<svg viewBox="0 0 12 12" width="10" height="10" aria-hidden="true">' +
    '<path d="M2 6.2L4.8 9L10 3" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>' +
    "</svg>";

  var ICON_CROSS =
    '<svg viewBox="0 0 12 12" width="10" height="10" aria-hidden="true">' +
    '<path d="M3 3L9 9M9 3L3 9" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round"/>' +
    "</svg>";

  function el(tag, className, text) {
    var node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = text;
    return node;
  }

  function resizeHiDPICanvas(canvas, fallbackW, fallbackH) {
    var rect = canvas.getBoundingClientRect();
    var w = Math.max(200, Math.round(rect.width || fallbackW));
    var h = Math.max(200, Math.round(rect.height || fallbackH));
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
    }
    var ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return { ctx: ctx, w: w, h: h };
  }

  /* =====================================================================
   * CHAPTER 1: L'ÉNIGME (Interactive 3x3 grid + live 8 sums)
   * ===================================================================== */
  var ch1State = {
    presetId: "bremner",
    freeRoots: [
      [1, 2, 3],
      [4, 5, 6],
      [7, 8, 9],
    ],
    highlightedCells: [],
  };

  function getCh1Grid() {
    if (ch1State.presetId === "free") {
      return ch1State.freeRoots.map(function (row) {
        return row.map(function (r) {
          var v = Math.max(1, Math.trunc(Number(r) || 1));
          return BigInt(v) * BigInt(v);
        });
      });
    }
    return DATA.PRESETS[ch1State.presetId].grid;
  }

  function renderCh1MiniTile(isSquare, isCenter, isMiss) {
    var color = isMiss ? "#C2410C" : isCenter ? "#B45309" : "#1D4ED8";
    if (isSquare) {
      return (
        '<svg class="cell-mini-tile" viewBox="0 0 24 24" aria-hidden="true">' +
        '<rect x="3" y="3" width="18" height="18" rx="3" fill="' +
        color +
        '" opacity="0.16" stroke="' +
        color +
        '" stroke-width="1.8"/>' +
        '<line x1="9" y1="3" x2="9" y2="21" stroke="' +
        color +
        '" stroke-width="0.8" opacity="0.35"/>' +
        '<line x1="15" y1="3" x2="15" y2="21" stroke="' +
        color +
        '" stroke-width="0.8" opacity="0.35"/>' +
        '<line x1="3" y1="9" x2="21" y2="9" stroke="' +
        color +
        '" stroke-width="0.8" opacity="0.35"/>' +
        '<line x1="3" y1="15" x2="21" y2="15" stroke="' +
        color +
        '" stroke-width="0.8" opacity="0.35"/>' +
        "</svg>"
      );
    }
    // Broken square tile (square + small orange remainder strip!)
    return (
      '<svg class="cell-mini-tile" viewBox="0 0 24 24" aria-hidden="true">' +
      '<rect x="2" y="3" width="15" height="18" rx="2.5" fill="' +
      color +
      '" opacity="0.14" stroke="' +
      color +
      '" stroke-width="1.6"/>' +
      '<rect x="19" y="7" width="3.2" height="14" rx="1" fill="' +
      color +
      '"/>' +
      "</svg>"
    );
  }

  function applyHighlight(cells) {
    ch1State.highlightedCells = cells || [];
    var arena = document.getElementById("ch1-arena");
    if (!arena) return;
    var nodes = arena.querySelectorAll(".magic-cell");
    nodes.forEach(function (node) {
      var r = Number(node.dataset.r);
      var c = Number(node.dataset.c);
      var hit = ch1State.highlightedCells.some(function (pair) {
        return pair[0] === r && pair[1] === c;
      });
      node.classList.toggle("is-highlighted", hit);
    });
  }

  function makeSumPill(lineResult, shortTag) {
    var btn = el(
      "button",
      "sum-pill " + (lineResult.matches ? "is-match" : "is-miss")
    );
    btn.type = "button";
    btn.setAttribute(
      "aria-label",
      lineResult.label +
        " : somme " +
        MATH.formatBigIntFr(lineResult.sum) +
        (lineResult.matches ? " (égale à la cible)" : " (différente)")
    );
    var tag = el("span", "sum-tag", shortTag);
    var val = el("span", "", MATH.formatBigIntFr(lineResult.sum));
    btn.appendChild(tag);
    btn.appendChild(val);

    btn.addEventListener("mouseenter", function () {
      applyHighlight(lineResult.cells);
    });
    btn.addEventListener("focus", function () {
      applyHighlight(lineResult.cells);
    });
    btn.addEventListener("mouseleave", function () {
      applyHighlight([]);
    });
    btn.addEventListener("blur", function () {
      applyHighlight([]);
    });
    return btn;
  }

  function renderCh1() {
    var presetsBar = document.getElementById("ch1-presets");
    presetsBar.innerHTML = "";
    ["loshu", "parker", "bremner", "free"].forEach(function (id) {
      var p = DATA.PRESETS[id];
      var b = el("button", "pill-btn", p.label);
      b.type = "button";
      b.setAttribute("aria-pressed", String(ch1State.presetId === id));
      b.addEventListener("click", function () {
        ch1State.presetId = id;
        renderCh1();
      });
      presetsBar.appendChild(b);
    });

    var grid = getCh1Grid();
    var ev = MATH.evaluateGrid(grid);
    var arena = document.getElementById("ch1-arena");
    arena.innerHTML = "";

    // Top row: 3 spacers + anti-diagonal pill
    for (var s = 0; s < 3; s++) {
      arena.appendChild(el("div", "arena-spacer"));
    }
    arena.appendChild(makeSumPill(ev.lines[7], "Diag ↙"));

    // Middle 3 rows: 3 cells + row sum pill
    for (var r = 0; r < 3; r++) {
      for (var c = 0; c < 3; c++) {
        var info = ev.cellInfos[r][c];
        var key = info.value.toString();
        var isDup = ev.duplicates.has(key);
        var isCenter = r === 1 && c === 1;
        var cellClasses = "magic-cell";
        if (isCenter) cellClasses += " is-center";
        if (info.isSquare && !isDup) cellClasses += " is-square";
        else if (isDup) cellClasses += " is-dup";
        else cellClasses += " is-miss";

        var cell = el("div", cellClasses);
        cell.dataset.r = String(r);
        cell.dataset.c = String(c);

        var badge = el("span", "cell-status-icon");
        badge.innerHTML = info.isSquare && !isDup ? ICON_CHECK : ICON_CROSS;
        cell.appendChild(badge);

        var tileWrap = el("span", "");
        tileWrap.innerHTML = renderCh1MiniTile(info.isSquare, isCenter, !info.isSquare || isDup);
        cell.appendChild(tileWrap);

        cell.appendChild(el("span", "cell-val", MATH.formatBigIntFr(info.value)));

        var rootText;
        if (info.isSquare) {
          rootText = info.root.toString() + "²" + (isDup ? " (doublon)" : "");
        } else {
          rootText =
            info.lowerRoot.toString() + "² + " + MATH.formatBigIntFr(info.excess);
        }
        cell.appendChild(el("span", "cell-root", rootText));

        if (ch1State.presetId === "free") {
          (function (rr, cc) {
            var editor = el("div", "cell-editor");
            var minus = el("button", "step-btn", "−");
            minus.type = "button";
            minus.setAttribute("aria-label", "Diminuer la base de la case " + (rr + 1) + "," + (cc + 1));
            var inp = document.createElement("input");
            inp.type = "number";
            inp.min = "1";
            inp.max = "999";
            inp.className = "root-input";
            inp.value = String(ch1State.freeRoots[rr][cc]);
            inp.setAttribute("aria-label", "Base de la case " + (rr + 1) + "," + (cc + 1));
            var plus = el("button", "step-btn", "+");
            plus.type = "button";
            plus.setAttribute("aria-label", "Augmenter la base de la case " + (rr + 1) + "," + (cc + 1));

            minus.addEventListener("click", function () {
              ch1State.freeRoots[rr][cc] = Math.max(1, ch1State.freeRoots[rr][cc] - 1);
              renderCh1();
            });
            plus.addEventListener("click", function () {
              ch1State.freeRoots[rr][cc] = Math.min(999, ch1State.freeRoots[rr][cc] + 1);
              renderCh1();
            });
            inp.addEventListener("change", function () {
              var nv = Math.max(1, Math.min(999, Math.trunc(Number(inp.value) || 1)));
              ch1State.freeRoots[rr][cc] = nv;
              renderCh1();
            });
            editor.appendChild(minus);
            editor.appendChild(inp);
            editor.appendChild(plus);
            cell.appendChild(editor);
          })(r, c);
        }

        arena.appendChild(cell);
      }
      arena.appendChild(makeSumPill(ev.lines[r], "L" + (r + 1)));
    }

    // Bottom row: 3 col sum pills + main diagonal pill
    for (var cc2 = 0; cc2 < 3; cc2++) {
      arena.appendChild(makeSumPill(ev.lines[3 + cc2], "C" + (cc2 + 1)));
    }
    arena.appendChild(makeSumPill(ev.lines[6], "Diag ↘"));

    // Scoreboard
    var sb = document.getElementById("ch1-scoreboard");
    sb.innerHTML = "";
    var items = [
      {
        num: ev.squareCount + " / 9",
        lbl: "carrés parfaits",
        cls: ev.squareCount === 9 ? "ok" : "warn",
      },
      {
        num: ev.matchingLines + " / 8",
        lbl: "sommes égales à " + MATH.formatBigIntFr(ev.targetSum),
        cls: ev.matchingLines === 8 ? "ok" : "warn",
      },
      {
        num: ev.distinctCount + " / 9",
        lbl: ev.allDistinct ? "tous différents" : "doublons présents",
        cls: ev.allDistinct ? "ok" : "warn",
      },
    ];
    items.forEach(function (it) {
      var tile = el("div", "score-tile " + it.cls);
      tile.appendChild(el("span", "score-num", it.num));
      tile.appendChild(el("span", "score-lbl", it.lbl));
      sb.appendChild(tile);
    });

    // Callout
    var preset = DATA.PRESETS[ch1State.presetId];
    var callout = document.getElementById("ch1-callout");
    callout.className = "callout-card" + (ch1State.presetId === "parker" ? " callout-miss" : "");
    callout.innerHTML =
      "<strong>" +
      preset.label +
      " — " +
      preset.badge +
      "</strong><br>" +
      preset.summary +
      (ev.isFullSolution
        ? "<br><strong>INCROYABLE : cette grille remplit toutes les conditions !</strong>"
        : "");
  }

  function setCh1Preset(id) {
    if (DATA.PRESETS[id]) {
      ch1State.presetId = id;
      renderCh1();
    }
  }

  /* =====================================================================
   * CHAPTER 2: LA BALANCE & LE CERCLE
   * ===================================================================== */
  var ch2State = {
    pairIndex: 1,
    centerE: 425,
    selectedCircleIdx: 0,
  };

  function renderCh2Balance() {
    var pairBtns = document.getElementById("ch2-pair-buttons");
    pairBtns.innerHTML = "";
    DATA.OPPOSITE_PAIRS.forEach(function (p, idx) {
      var b = el("button", "pill-btn pill-small", p.shortLabel + " (" + p.stepLabel + ")");
      b.type = "button";
      b.setAttribute("aria-pressed", String(idx === ch2State.pairIndex));
      b.addEventListener("click", function () {
        ch2State.pairIndex = idx;
        renderCh2Balance();
      });
      pairBtns.appendChild(b);
    });

    var activePair = DATA.OPPOSITE_PAIRS[ch2State.pairIndex];
    var labels = [
      ["E−x", "E+x−y", "E+y"],
      ["E+x+y", "E", "E−x−y"],
      ["E−y", "E−x+y", "E+x"],
    ];
    var mini = document.getElementById("ch2-mini-scheme");
    mini.innerHTML = "";
    for (var r = 0; r < 3; r++) {
      for (var c = 0; c < 3; c++) {
        var mc = el("div", "mini-cell", labels[r][c]);
        if (r === 1 && c === 1) mc.classList.add("is-center");
        var inPair = activePair.cells.some(function (xy) {
          return xy[0] === r && xy[1] === c;
        });
        if (inPair) mc.classList.add("is-pair-active");
        mini.appendChild(mc);
      }
    }

    // Balance beam SVG showing exact equal lever arms around pivot E
    var stepRatio = [0.42, 0.72, 0.92, 0.58][ch2State.pairIndex];
    var halfSpan = 135 * stepRatio;
    var leftX = 210 - halfSpan;
    var rightX = 210 + halfSpan;
    var beamWrap = document.getElementById("ch2-beam-wrap");
    beamWrap.innerHTML =
      '<svg class="beam-svg" viewBox="0 0 420 148" role="img" aria-label="Balance centrée sur E montrant deux cases opposées à distance égale ' +
      activePair.stepLabel +
      '">' +
      // Fulcrum base
      '<polygon points="210,82 192,118 228,118" fill="#FEF3C7" stroke="#B45309" stroke-width="2"/>' +
      '<line x1="168" y1="118" x2="252" y2="118" stroke="#0F1B2D" stroke-width="2.5" stroke-linecap="round"/>' +
      '<text x="210" y="138" text-anchor="middle" font-size="13" font-weight="700" fill="#92400E">Pivot E = 425² = 180 625</text>' +
      // Beam bar
      '<line x1="56" y1="76" x2="364" y2="76" stroke="#CBD5E1" stroke-width="6" stroke-linecap="round"/>' +
      '<line x1="' +
      leftX +
      '" y1="76" x2="' +
      rightX +
      '" y2="76" stroke="#1D4ED8" stroke-width="6" stroke-linecap="round"/>' +
      // Equal distance markers
      '<line x1="' +
      leftX +
      '" y1="90" x2="210" y2="90" stroke="#475569" stroke-width="1.2" stroke-dasharray="3 2"/>' +
      '<line x1="210" y1="90" x2="' +
      rightX +
      '" y2="90" stroke="#475569" stroke-width="1.2" stroke-dasharray="3 2"/>' +
      '<text x="' +
      (leftX + 210) / 2 +
      '" y="104" text-anchor="middle" font-size="11" font-weight="600" fill="#475569">−' +
      activePair.stepLabel +
      "</text>" +
      '<text x="' +
      (rightX + 210) / 2 +
      '" y="104" text-anchor="middle" font-size="11" font-weight="600" fill="#475569">+' +
      activePair.stepLabel +
      "</text>" +
      // Left pan
      '<rect x="' +
      (leftX - 42) +
      '" y="28" width="84" height="36" rx="8" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="2"/>' +
      '<text x="' +
      leftX +
      '" y="45" text-anchor="middle" font-size="11" font-weight="700" fill="#1E3A8A">E − (' +
      activePair.stepLabel +
      ")</text>" +
      '<text x="' +
      leftX +
      '" y="58" text-anchor="middle" font-size="10.5" fill="#475569">' +
      activePair.bremnerA +
      "</text>" +
      // Right pan
      '<rect x="' +
      (rightX - 44) +
      '" y="28" width="88" height="36" rx="8" fill="' +
      (activePair.bremnerB.indexOf("raté") !== -1 ? "#FFF7ED" : "#EFF6FF") +
      '" stroke="' +
      (activePair.bremnerB.indexOf("raté") !== -1 ? "#C2410C" : "#1D4ED8") +
      '" stroke-width="2"/>' +
      '<text x="' +
      rightX +
      '" y="45" text-anchor="middle" font-size="11" font-weight="700" fill="#0F1B2D">E + (' +
      activePair.stepLabel +
      ")</text>" +
      '<text x="' +
      rightX +
      '" y="58" text-anchor="middle" font-size="10.5" fill="#475569">' +
      activePair.bremnerB +
      "</text>" +
      // Center dot
      '<circle cx="210" cy="76" r="7" fill="#B45309" stroke="#FFFFFF" stroke-width="2"/>' +
      "</svg>";

    var detail = document.getElementById("ch2-pair-detail");
    detail.innerHTML =
      "<strong>" +
      activePair.shortLabel +
      " — écart " +
      activePair.stepLabel +
      "</strong><br>" +
      activePair.desc +
      "<br>Dans le record de 1999 : écart exact = <strong>" +
      MATH.formatBigIntFr(activePair.bremnerStep) +
      "</strong> (" +
      activePair.bremnerA +
      " et " +
      activePair.bremnerB +
      ").";
  }

  function drawCh2Circle() {
    var canvas = document.getElementById("ch2-circle-canvas");
    if (!canvas) return;
    var panel = document.getElementById("panel-2");
    if (panel.hidden) return;

    var info = DATA.CIRCLE_CENTERS.find(function (cc) {
      return cc.e === ch2State.centerE;
    });
    var pairs = MATH.findSquarePairsForCenter(ch2State.centerE);

    var rObj = resizeHiDPICanvas(canvas, 340, 340);
    var ctx = rObj.ctx;
    var w = rObj.w;
    var h = rObj.h;
    ctx.clearRect(0, 0, w, h);

    var pad = 38;
    var ox = pad;
    var oy = h - pad;
    var span = Math.min(w, h) - pad * 2;
    var maxCoord = ch2State.centerE * Math.SQRT2;

    function toX(a) {
      return ox + (a / maxCoord) * span;
    }
    function toY(b) {
      return oy - (b / maxCoord) * span;
    }

    // Subtle grid
    ctx.strokeStyle = "#E8EEF5";
    ctx.lineWidth = 1;
    for (var g = 0; g <= 4; g++) {
      var gx = ox + (span * g) / 4;
      var gy = oy - (span * g) / 4;
      ctx.beginPath();
      ctx.moveTo(gx, oy);
      ctx.lineTo(gx, oy - span);
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(ox, gy);
      ctx.lineTo(ox + span, gy);
      ctx.stroke();
    }

    // Axes
    ctx.strokeStyle = "#94A3B8";
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(ox, oy);
    ctx.lineTo(ox + span + 8, oy);
    ctx.moveTo(ox, oy);
    ctx.lineTo(ox, oy - span - 8);
    ctx.stroke();

    // Diagonal a = b (the center point (e, e)!)
    ctx.setLineDash([4, 4]);
    ctx.strokeStyle = "#B45309";
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.moveTo(ox, oy);
    ctx.lineTo(toX(ch2State.centerE), toY(ch2State.centerE));
    ctx.stroke();
    ctx.setLineDash([]);

    // Quarter circle a^2 + b^2 = 2*e^2
    ctx.strokeStyle = "#1D4ED8";
    ctx.lineWidth = 2.2;
    ctx.beginPath();
    ctx.arc(ox, oy, span, -Math.PI / 2, 0);
    ctx.stroke();

    // Center point (e, e)
    var ceX = toX(ch2State.centerE);
    var ceY = toY(ch2State.centerE);
    ctx.fillStyle = "#B45309";
    ctx.beginPath();
    ctx.arc(ceX, ceY, 5.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.font = "700 11px Liberation Sans, DejaVu Sans, sans-serif";
    ctx.fillStyle = "#78350F";
    ctx.fillText("centre (" + info.e + ", " + info.e + ")", ceX + 8, ceY - 4);

    // Draw all integer pairs (a, b) with a < b
    pairs.forEach(function (pair, idx) {
      var px = toX(pair.a);
      var py = toY(pair.b);
      var isBrem = info.highlightSteps.indexOf(pair.step) !== -1;
      var isSel = idx === ch2State.selectedCircleIdx;

      if (isSel) {
        ctx.strokeStyle = "rgba(29, 78, 216, 0.35)";
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.moveTo(ox, oy);
        ctx.lineTo(px, py);
        ctx.stroke();
      }

      ctx.beginPath();
      ctx.arc(px, py, isSel ? 7.5 : isBrem ? 6.5 : 4.5, 0, Math.PI * 2);
      ctx.fillStyle = isBrem ? "#B45309" : isSel ? "#1D4ED8" : "#60A5FA";
      ctx.fill();
      ctx.strokeStyle = isSel ? "#0F1B2D" : "#FFFFFF";
      ctx.lineWidth = isSel ? 2 : 1.5;
      ctx.stroke();

      // Mirrored point (b, a) subtly shown
      var mx = toX(pair.b);
      var my = toY(pair.a);
      ctx.beginPath();
      ctx.arc(mx, my, 3, 0, Math.PI * 2);
      ctx.fillStyle = "rgba(148, 163, 184, 0.55)";
      ctx.fill();
    });

    // Axis labels
    ctx.fillStyle = "#475569";
    ctx.font = "600 11px Liberation Sans, DejaVu Sans, sans-serif";
    ctx.fillText("a", ox + span + 12, oy + 4);
    ctx.fillText("b", ox - 4, oy - span - 14);
    ctx.fillText("a² + b² = 2 × " + info.e + "²", ox + 8, 20);
  }

  function renderCh2Circle() {
    var pills = document.getElementById("ch2-center-pills");
    pills.innerHTML = "";
    DATA.CIRCLE_CENTERS.forEach(function (cc) {
      var b = el("button", "pill-btn pill-small pill-gold", "e = " + cc.e);
      b.type = "button";
      b.setAttribute("aria-pressed", String(cc.e === ch2State.centerE));
      b.addEventListener("click", function () {
        ch2State.centerE = cc.e;
        ch2State.selectedCircleIdx = 0;
        renderCh2Circle();
      });
      pills.appendChild(b);
    });

    var info = DATA.CIRCLE_CENTERS.find(function (cc) {
      return cc.e === ch2State.centerE;
    });
    var pairs = MATH.findSquarePairsForCenter(ch2State.centerE);
    if (ch2State.selectedCircleIdx >= pairs.length) ch2State.selectedCircleIdx = 0;

    var list = document.getElementById("ch2-circle-list");
    list.innerHTML = "";
    pairs.forEach(function (pair, idx) {
      var isBrem = info.highlightSteps.indexOf(pair.step) !== -1;
      var row = el(
        "button",
        "pair-row" +
          (isBrem ? " is-bremner" : "") +
          (idx === ch2State.selectedCircleIdx ? " is-active" : "")
      );
      row.type = "button";
      row.appendChild(el("strong", "", pair.a + "² et " + pair.b + "²"));
      row.appendChild(
        el(
          "span",
          "",
          "écart " + MATH.formatBigIntFr(pair.step) + (isBrem ? " · Bremner" : "")
        )
      );
      row.addEventListener("click", function () {
        ch2State.selectedCircleIdx = idx;
        renderCh2Circle();
      });
      list.appendChild(row);
    });

    var cd = document.getElementById("ch2-center-detail");
    cd.innerHTML =
      "<strong>e = " +
      info.e +
      " (" +
      info.factorLabel +
      ") — " +
      pairs.length +
      (pairs.length > 1 ? " paires trouvées" : " paire trouvée") +
      "</strong><br>" +
      info.note;

    drawCh2Circle();
  }

  function setCh2State(opts) {
    if (typeof opts.pairIndex === "number") ch2State.pairIndex = opts.pairIndex;
    if (typeof opts.circleCenter === "number") {
      ch2State.centerE = opts.circleCenter;
      ch2State.selectedCircleIdx = 0;
    }
    renderCh2Balance();
    renderCh2Circle();
  }

  /* =====================================================================
   * CHAPTER 3: LE RECORD DE 1999 (Bremner Tile Zoom & Silhouettes)
   * ===================================================================== */
  var ch3State = {
    selectedVal: "360721",
    selectedSil: "bremner7",
  };

  function renderCh3() {
    var grid = DATA.PRESETS.bremner.grid;
    var ev = MATH.evaluateGrid(grid);
    var wrap = document.getElementById("ch3-grid-wrap");
    wrap.innerHTML = "";

    for (var r = 0; r < 3; r++) {
      for (var c = 0; c < 3; c++) {
        var info = ev.cellInfos[r][c];
        var valStr = info.value.toString();
        var isCenter = r === 1 && c === 1;
        var cls =
          "magic-cell is-clickable " +
          (isCenter ? "is-center " : "") +
          (info.isSquare ? "is-square" : "is-miss") +
          (ch3State.selectedVal === valStr ? " is-selected" : "");

        var btn = el("button", cls);
        btn.type = "button";
        btn.setAttribute(
          "aria-label",
          MATH.formatBigIntFr(info.value) +
            (info.isSquare
              ? ", carré parfait de " + info.root
              : ", pas un carré parfait, " + info.lowerRoot + " au carré plus " + info.excess)
        );

        var badge = el("span", "cell-status-icon");
        badge.innerHTML = info.isSquare ? ICON_CHECK : ICON_CROSS;
        btn.appendChild(badge);
        var tile = el("span", "");
        tile.innerHTML = renderCh1MiniTile(info.isSquare, isCenter, !info.isSquare);
        btn.appendChild(tile);
        btn.appendChild(el("span", "cell-val", MATH.formatBigIntFr(info.value)));
        btn.appendChild(
          el(
            "span",
            "cell-root",
            info.isSquare
              ? info.root.toString() + "²"
              : info.lowerRoot.toString() + "² + " + MATH.formatBigIntFr(info.excess)
          )
        );

        (function (vs) {
          btn.addEventListener("click", function () {
            ch3State.selectedVal = vs;
            renderCh3();
          });
        })(valStr);
        wrap.appendChild(btn);
      }
    }

    // Tile Zoom visual
    var zoomInfo = MATH.squareInfo(BigInt(ch3State.selectedVal));
    var zoomBox = document.getElementById("ch3-tile-zoom");
    var svgHtml;
    var heading;
    var text1;
    var text2;

    if (zoomInfo.isSquare) {
      svgHtml =
        '<svg viewBox="0 0 220 190" role="img" aria-label="Carré parfait de côté ' +
        zoomInfo.root +
        '">' +
        '<rect x="34" y="18" width="144" height="144" rx="6" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="2.5"/>' +
        '<line x1="70" y1="18" x2="70" y2="162" stroke="#93C5FD" stroke-width="1"/>' +
        '<line x1="106" y1="18" x2="106" y2="162" stroke="#93C5FD" stroke-width="1"/>' +
        '<line x1="142" y1="18" x2="142" y2="162" stroke="#93C5FD" stroke-width="1"/>' +
        '<line x1="34" y1="54" x2="178" y2="54" stroke="#93C5FD" stroke-width="1"/>' +
        '<line x1="34" y1="90" x2="178" y2="90" stroke="#93C5FD" stroke-width="1"/>' +
        '<line x1="34" y1="126" x2="178" y2="126" stroke="#93C5FD" stroke-width="1"/>' +
        '<text x="106" y="96" text-anchor="middle" font-size="16" font-weight="700" fill="#1E3A8A">' +
        zoomInfo.root +
        " × " +
        zoomInfo.root +
        "</text>" +
        '<text x="106" y="182" text-anchor="middle" font-size="12" font-weight="600" fill="#1D4ED8">Aucun carreau en trop !</text>' +
        "</svg>";
      heading = MATH.formatBigIntFr(zoomInfo.value) + " — carré parfait !";
      text1 =
        "Avec " +
        MATH.formatBigIntFr(zoomInfo.value) +
        " petits carreaux, on forme un grand carré exact de " +
        zoomInfo.root +
        " carreaux sur " +
        zoomInfo.root +
        ".";
      text2 = "Reste : 0 carreau. Cette case est validée.";
    } else {
      // Visual representation of Bremner's broken square: clean square + thin leftover strip
      var side = zoomInfo.lowerRoot.toString();
      var exc = MATH.formatBigIntFr(zoomInfo.excess);
      var def = MATH.formatBigIntFr(zoomInfo.deficit);
      var pct = ((Number(zoomInfo.excess) / Number(zoomInfo.value)) * 100).toFixed(2).replace(".", ",");
      svgHtml =
        '<svg viewBox="0 0 236 196" role="img" aria-label="Carré de côté ' +
        side +
        ' plus un ruban de ' +
        exc +
        ' carreaux en trop">' +
        '<rect x="18" y="16" width="146" height="146" rx="5" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="2.2"/>' +
        '<line x1="54.5" y1="16" x2="54.5" y2="162" stroke="#93C5FD" stroke-width="0.9"/>' +
        '<line x1="91" y1="16" x2="91" y2="162" stroke="#93C5FD" stroke-width="0.9"/>' +
        '<line x1="127.5" y1="16" x2="127.5" y2="162" stroke="#93C5FD" stroke-width="0.9"/>' +
        '<line x1="18" y1="52.5" x2="164" y2="52.5" stroke="#93C5FD" stroke-width="0.9"/>' +
        '<line x1="18" y1="89" x2="164" y2="89" stroke="#93C5FD" stroke-width="0.9"/>' +
        '<line x1="18" y1="125.5" x2="164" y2="125.5" stroke="#93C5FD" stroke-width="0.9"/>' +
        '<text x="91" y="86" text-anchor="middle" font-size="14" font-weight="700" fill="#1E3A8A">' +
        side +
        " × " +
        side +
        "</text>" +
        '<text x="91" y="104" text-anchor="middle" font-size="11" fill="#475569">(' +
        MATH.formatBigIntFr(zoomInfo.lowerRoot * zoomInfo.lowerRoot) +
        ")</text>" +
        // Orange leftover strip (widened slightly so label stays crisp inside!)
        '<rect x="174" y="16" width="38" height="146" rx="4" fill="#FFF7ED" stroke="#C2410C" stroke-width="1.8" stroke-dasharray="3 2"/>' +
        '<rect x="174" y="56" width="38" height="106" rx="3" fill="#C2410C" opacity="0.88"/>' +
        '<text x="193" y="42" text-anchor="middle" font-size="10.5" font-weight="700" fill="#9A3412">+' +
        exc +
        "</text>" +
        '<text x="118" y="183" text-anchor="middle" font-size="11.5" font-weight="700" fill="#C2410C">Manque ' +
        def +
        " carreaux pour atteindre " +
        zoomInfo.upperRoot +
        "²</text>" +
        "</svg>";
      heading = MATH.formatBigIntFr(zoomInfo.value) + " — raté de justesse !";
      text1 =
        "Ce nombre remplit un carré de " +
        side +
        " × " +
        side +
        ", mais il reste un petit ruban de " +
        exc +
        " carreaux en trop (seulement " +
        pct +
        " % du total).";
      text2 =
        "Et il manque " +
        def +
        " carreaux pour compléter le carré suivant (" +
        zoomInfo.upperRoot +
        " × " +
        zoomInfo.upperRoot +
        "). Schéma du ruban élargi pour la lisibilité.";
    }

    zoomBox.innerHTML =
      '<div class="zoom-svg-box">' +
      svgHtml +
      "</div>" +
      '<div class="zoom-text"><h3>' +
      heading +
      "</h3><p>" +
      text1 +
      "</p><p>" +
      text2 +
      "</p></div>";

    // Silhouettes
    var silGrid = document.getElementById("ch3-silhouettes");
    silGrid.innerHTML = "";
    DATA.SILHOUETTES.forEach(function (sil) {
      var card = el("button", "sil-card");
      card.type = "button";
      card.setAttribute("aria-pressed", String(sil.id === ch3State.selectedSil));
      var mg = el("div", "sil-mini-grid");
      for (var sr = 0; sr < 3; sr++) {
        for (var sc = 0; sc < 3; sc++) {
          mg.appendChild(el("span", "sil-dot " + (sil.mask[sr][sc] ? "on" : "off")));
        }
      }
      card.appendChild(mg);
      card.appendChild(el("span", "sil-title", sil.label));
      card.appendChild(el("span", "sil-score", sil.score));
      card.addEventListener("click", function () {
        ch3State.selectedSil = sil.id;
        renderCh3();
      });
      silGrid.appendChild(card);
    });

    var activeSil = DATA.SILHOUETTES.find(function (s) {
      return s.id === ch3State.selectedSil;
    });
    var sd = document.getElementById("ch3-silhouette-detail");
    var extra = "";
    if (activeSil.id === "nonsq6") {
      var ns = DATA.NONSQ6_EXAMPLE;
      extra =
        "<br>Grille : <strong>109², 167², 36 265</strong> / <strong>223², 25 345, 31²</strong> / <strong>14 425, 151², 197²</strong> (somme 76 035).";
    }
    sd.innerHTML =
      "<strong>" +
      activeSil.label +
      " — " +
      activeSil.status +
      "</strong><br>" +
      activeSil.caption +
      extra;
  }

  function setCh3Inspect(valStr) {
    ch3State.selectedVal = String(valStr);
    renderCh3();
  }

  /* =====================================================================
   * CHAPTER 4: LES TAMIS MAGIQUES (12-prime sieve + 11-prime funnel + tester)
   * ===================================================================== */
  var ch4State = {
    sample: null,
    activeMask: 0,
    lastLockIdx: -1,
    cascadeTimer: null,
  };

  function ensureCh4Sample() {
    if (!ch4State.sample) {
      ch4State.sample = MATH.generatePseudoSquareSample(10000);
    }
    return ch4State.sample;
  }

  function stopCascade() {
    if (ch4State.cascadeTimer) {
      clearInterval(ch4State.cascadeTimer);
      ch4State.cascadeTimer = null;
    }
  }

  function countSurvivors(sample, activeMask) {
    var cnt = 0;
    var masks = sample.masks;
    for (var i = 0; i < masks.length; i++) {
      if ((masks[i] & activeMask) === activeMask) cnt++;
    }
    return cnt;
  }

  function drawCh4Sieve() {
    var canvas = document.getElementById("ch4-sieve-canvas");
    if (!canvas) return;
    var panel = document.getElementById("panel-4");
    if (panel.hidden) return;

    var sample = ensureCh4Sample();
    var rObj = resizeHiDPICanvas(canvas, 340, 340);
    var ctx = rObj.ctx;
    var size = Math.min(rObj.w, rObj.h);
    ctx.clearRect(0, 0, rObj.w, rObj.h);

    var pad = 8;
    var cell = (size - pad * 2) / 100;
    var dotSize = Math.max(1.8, cell * 0.78);
    var active = ch4State.activeMask;
    var masks = sample.masks;

    // Background rejected dots (single fast pass)
    ctx.fillStyle = "#E2E8F0";
    for (var i = 0; i < 10000; i++) {
      if ((masks[i] & active) !== active) {
        var x = pad + (i % 100) * cell;
        var y = pad + Math.floor(i / 100) * cell;
        ctx.fillRect(x, y, dotSize, dotSize);
      }
    }

    // Surviving dots (crisp cobalt blue, or gold ring when <= 25 survive so eyes spot them instantly!)
    var survivors = 0;
    var survivorPositions = [];
    ctx.fillStyle = "#1D4ED8";
    for (var j = 0; j < 10000; j++) {
      if ((masks[j] & active) === active) {
        survivors++;
        var sx = pad + (j % 100) * cell;
        var sy = pad + Math.floor(j / 100) * cell;
        ctx.fillRect(sx, sy, dotSize, dotSize);
        if (survivors <= 40) survivorPositions.push([sx, sy, sample.numbers[j]]);
      }
    }

    if (survivors <= 25) {
      ctx.strokeStyle = "#B45309";
      ctx.lineWidth = 2;
      survivorPositions.forEach(function (pos) {
        ctx.beginPath();
        ctx.arc(pos[0] + dotSize / 2, pos[1] + dotSize / 2, 6, 0, Math.PI * 2);
        ctx.stroke();
      });
    }

    document.getElementById("ch4-survivors-count").textContent =
      MATH.formatBigIntFr(survivors);
    document.getElementById("ch4-survivors-label").textContent =
      survivors === 1
        ? "candidat survivant sur 10 000"
        : "candidats survivants sur 10 000";
    var bar = document.getElementById("ch4-survivors-bar");
    var frac = survivors / 10000;
    bar.style.transform = "scaleX(" + Math.max(frac, survivors > 0 ? 0.008 : 0) + ")";
    bar.style.backgroundColor = survivors <= 20 ? "#B45309" : "#1D4ED8";

    var noteEl = document.getElementById("ch4-lock-note");
    if (active === sample.fullMask) {
      noteEl.innerHTML =
        "<strong>Tous les 13 verrous actifs !</strong> Plus que <strong>" +
        survivors +
        "</strong> survivant(s) sur les 10 000 premiers candidats (jusqu'à E = " +
        MATH.formatBigIntFr(sample.maxE) +
        "). Le tout premier nombre réel qui les passe tous est <strong>E = 625 465</strong> — en moyenne seul <strong>1 sur ~5 300</strong> survit !";
    } else if (ch4State.lastLockIdx >= 0) {
      var lk = DATA.PSEUDO_SQ_LOCKS[ch4State.lastLockIdx];
      noteEl.innerHTML =
        "<strong>Verrou " +
        lk.label +
        "</strong> : " +
        lk.note +
        " (" +
        ((1 - frac) * 100).toFixed(2).replace(".", ",") +
        " % déjà éliminés).";
    } else {
      noteEl.textContent =
        "Activez un verrou ou lancez « Tester un par un » pour voir le tri en direct.";
    }
  }

  function renderCh4Locks() {
    var grid = document.getElementById("ch4-locks");
    grid.innerHTML = "";
    DATA.PSEUDO_SQ_LOCKS.forEach(function (lk, idx) {
      var isOn = (ch4State.activeMask & (1 << idx)) !== 0;
      var btn = el("button", "lock-btn", lk.label);
      btn.type = "button";
      btn.setAttribute("aria-pressed", String(isOn));
      btn.addEventListener("click", function () {
        stopCascade();
        ch4State.activeMask ^= 1 << idx;
        ch4State.lastLockIdx = idx;
        renderCh4Locks();
        drawCh4Sieve();
      });
      grid.appendChild(btn);
    });
  }

  function startCh4Cascade() {
    stopCascade();
    ch4State.activeMask = 0;
    ch4State.lastLockIdx = -1;
    renderCh4Locks();
    drawCh4Sieve();
    var step = 0;
    ch4State.cascadeTimer = setInterval(function () {
      if (step >= DATA.PSEUDO_SQ_LOCKS.length) {
        stopCascade();
        return;
      }
      ch4State.activeMask |= 1 << step;
      ch4State.lastLockIdx = step;
      step++;
      renderCh4Locks();
      drawCh4Sieve();
    }, 520);
  }

  function renderCh4Funnel() {
    var wrap = document.getElementById("ch4-funnel");
    wrap.innerHTML = "";
    // Show individual honest bar for survival % (zero-based!) from 7 to 43
    DATA.PQR_FUNNEL.forEach(function (row, idx) {
      var rDiv = el(
        "div",
        "funnel-row" + (idx === DATA.PQR_FUNNEL.length - 1 ? " is-last" : "")
      );
      rDiv.appendChild(el("span", "funnel-prime", "÷ " + row.ell));

      var track = el("div", "funnel-bar-track");
      var fill = el(
        "div",
        "funnel-bar-fill" + (row.rawBound < 0.01 ? " is-tiny" : "")
      );
      // Display capped cumulative survival fraction directly on a 0%..100% baseline
      var pct = Math.min(1, row.rawBound) * 100;
      fill.style.width = Math.max(pct, 0.8) + "%";
      track.appendChild(fill);
      rDiv.appendChild(track);

      rDiv.appendChild(el("span", "funnel-meta", row.invText));
      wrap.appendChild(rDiv);
    });
  }

  function runTripleCheck() {
    var p = Number(document.getElementById("triple-p").value);
    var q = Number(document.getElementById("triple-q").value);
    var r = Number(document.getElementById("triple-r").value);
    var res = MATH.testPrimeTripleMod56(p, q, r);
    var box = document.getElementById("ch4-triple-result");
    box.innerHTML = "";

    if (!res.valid) {
      var err = el("div", "callout-card callout-miss", res.reason);
      box.appendChild(err);
      return;
    }

    var dials = el("div", "triple-dials");
    res.details.forEach(function (d) {
      var card = el("div", "dial-card" + (d.b7 === 1 ? " is-nqr" : ""));
      card.appendChild(el("span", "dial-p", String(d.p)));
      card.appendChild(el("span", "", "÷7 → " + d.r7 + (d.b7 === 1 ? " (non carré)" : " (carré)")));
      card.appendChild(document.createElement("br"));
      card.appendChild(el("span", "", "÷8 → " + d.r8));
      dials.appendChild(card);
    });
    box.appendChild(dials);

    var msg = el(
      "div",
      "callout-card" + (res.blocked ? "" : " callout-subtle")
    );
    msg.innerHTML =
      "<strong>" +
      (res.blocked ? "Triplet bloqué à 100 %" : "Passe la règle simple mod 56") +
      "</strong><br>" +
      res.reason;
    box.appendChild(msg);
  }

  function initCh4() {
    document
      .getElementById("ch4-cascade-btn")
      .addEventListener("click", startCh4Cascade);
    document
      .getElementById("ch4-reset-locks")
      .addEventListener("click", function () {
        stopCascade();
        ch4State.activeMask = 0;
        ch4State.lastLockIdx = -1;
        renderCh4Locks();
        drawCh4Sieve();
      });

    var presets = document.getElementById("ch4-triple-presets");
    presets.innerHTML = "";
    DATA.TRIPLE_PRESETS.forEach(function (tp) {
      var b = el("button", "pill-btn pill-small", tp.label);
      b.type = "button";
      b.addEventListener("click", function () {
        document.getElementById("triple-p").value = String(tp.p);
        document.getElementById("triple-q").value = String(tp.q);
        document.getElementById("triple-r").value = String(tp.r);
        runTripleCheck();
      });
      presets.appendChild(b);
    });
    document
      .getElementById("triple-check-btn")
      .addEventListener("click", runTripleCheck);

    renderCh4Locks();
    renderCh4Funnel();
    runTripleCheck();
  }

  function setCh4TriplePreset(idx) {
    var tp = DATA.TRIPLE_PRESETS[idx];
    if (!tp) return;
    document.getElementById("triple-p").value = String(tp.p);
    document.getElementById("triple-q").value = String(tp.q);
    document.getElementById("triple-r").value = String(tp.r);
    runTripleCheck();
  }

  /* =====================================================================
   * CHAPTER 5: NOS PREUVES (10x10 exponent matrix + log10 ruler)
   * ===================================================================== */
  var ch5State = {
    a: 4,
    b: 3,
  };

  function updateCh5Detail() {
    var a = ch5State.a;
    var b = ch5State.b;
    var info = MATH.classifyOmega2Pair(a, b);
    var detail = document.getElementById("ch5-matrix-detail");
    detail.className =
      "callout-card" + (info.kind === "thm17" ? " callout-subtle" : "");
    detail.innerHTML =
      "<strong>Forme p" +
      MATH.toSup(a) +
      " × q" +
      MATH.toSup(b) +
      " — " +
      info.shortLabel +
      "</strong><br>" +
      info.detail +
      '<br><span style="font-size:0.82rem;color:#475569;">Référence interne : ' +
      info.proofRef +
      "</span>";

    var cells = document.querySelectorAll("#ch5-matrix .mx-cell");
    cells.forEach(function (node) {
      var sel =
        Number(node.dataset.a) === a && Number(node.dataset.b) === b;
      node.classList.toggle("is-selected", sel);
      node.setAttribute("tabindex", sel ? "0" : "-1");
    });
  }

  function initCh5() {
    var mx = document.getElementById("ch5-matrix");
    mx.innerHTML = "";
    mx.appendChild(el("div", "mx-axis", "a\\b"));
    for (var bh = 1; bh <= 10; bh++) {
      mx.appendChild(el("div", "mx-axis", String(bh)));
    }

    for (var a = 1; a <= 10; a++) {
      mx.appendChild(el("div", "mx-axis", String(a)));
      for (var b = 1; b <= 10; b++) {
        var info = MATH.classifyOmega2Pair(a, b);
        var cls =
          "mx-cell " +
          (info.kind === "proven"
            ? "m-proven"
            : info.kind === "thm17"
            ? "m-thm17"
            : "m-density0");
        var glyph = info.kind === "proven" ? "✓" : info.kind === "thm17" ? "◆" : "○";
        var cell = el("button", cls, glyph);
        cell.type = "button";
        cell.dataset.a = String(a);
        cell.dataset.b = String(b);
        cell.setAttribute(
          "aria-label",
          "p puissance " + a + " fois q puissance " + b + " : " + info.shortLabel
        );
        (function (aa, bb) {
          cell.addEventListener("click", function () {
            ch5State.a = aa;
            ch5State.b = bb;
            updateCh5Detail();
          });
          cell.addEventListener("keydown", function (ev) {
            var na = aa;
            var nb = bb;
            if (ev.key === "ArrowRight") nb = Math.min(10, bb + 1);
            else if (ev.key === "ArrowLeft") nb = Math.max(1, bb - 1);
            else if (ev.key === "ArrowDown") na = Math.min(10, aa + 1);
            else if (ev.key === "ArrowUp") na = Math.max(1, aa - 1);
            else return;
            ev.preventDefault();
            ch5State.a = na;
            ch5State.b = nb;
            updateCh5Detail();
            var target = mx.querySelector(
              '.mx-cell[data-a="' + na + '"][data-b="' + nb + '"]'
            );
            if (target) target.focus();
          });
        })(a, b);
        mx.appendChild(cell);
      }
    }
    updateCh5Detail();

    // Honest log10 ruler (0 to 36)
    var ruler = document.getElementById("ch5-ruler");
    ruler.innerHTML = "";
    var scaleRow = el("div", "ruler-scale");
    scaleRow.appendChild(el("div", "", "Case centrale E"));
    var ticks = el("div", "ruler-ticks");
    [0, 6, 12, 18, 24, 30, 36].forEach(function (exp) {
      var tk = el("span", "ruler-tick", exp === 0 ? "1" : "10" + MATH.toSup(exp));
      tk.style.left = (exp / 36) * 100 + "%";
      ticks.appendChild(tk);
    });
    scaleRow.appendChild(ticks);
    ruler.appendChild(scaleRow);

    DATA.BOUNDS.forEach(function (bd) {
      var row = el("div", "ruler-row");
      var lbl = el("div", "ruler-lbl", bd.label);
      lbl.appendChild(el("span", "ruler-val", bd.valueText));
      row.appendChild(lbl);

      var track = el("div", "ruler-track");
      var fill = el("div", "ruler-fill" + (bd.kind === "record" ? " is-record" : ""));
      fill.style.width = (bd.log10E / 36) * 100 + "%";
      track.appendChild(fill);
      row.appendChild(track);

      row.appendChild(el("div", "ruler-detail", bd.detail));
      ruler.appendChild(row);
    });

    var extraWrap = document.getElementById("ch5-extra-hunts");
    extraWrap.innerHTML = "";
    DATA.EXTRA_HUNTS.forEach(function (eh) {
      var card = el("div", "hunt-card");
      card.appendChild(el("strong", "", eh.label));
      card.appendChild(el("span", "", eh.range));
      card.appendChild(el("span", "", eh.result));
      extraWrap.appendChild(card);
    });
  }

  function setCh5Focus(a, b) {
    ch5State.a = a;
    ch5State.b = b;
    updateCh5Detail();
  }

  function initAll() {
    renderCh1();
    renderCh2Balance();
    renderCh2Circle();
    renderCh3();
    initCh4();
    initCh5();
  }

  function onChapterVisible(ch) {
    if (ch === 2) drawCh2Circle();
    if (ch === 4) {
      drawCh4Sieve();
    }
  }

  return {
    initAll: initAll,
    onChapterVisible: onChapterVisible,
    setCh1Preset: setCh1Preset,
    setCh2State: setCh2State,
    setCh3Inspect: setCh3Inspect,
    startCh4Cascade: startCh4Cascade,
    stopCascade: stopCascade,
    setCh4TriplePreset: setCh4TriplePreset,
    setCh5Focus: setCh5Focus,
  };
})();
