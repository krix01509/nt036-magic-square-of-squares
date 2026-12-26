/* eslint-disable no-var */
window.NT036 = window.NT036 || {};

window.NT036.MATH = (function () {
  "use strict";

  function bigIsqrt(n) {
    if (n < 0n) return -1n;
    if (n < 2n) return n;
    var x = n;
    var y = (x + 1n) >> 1n;
    while (y < x) {
      x = y;
      y = (x + n / x) >> 1n;
    }
    return x;
  }

  function toBigInt(v) {
    if (typeof v === "bigint") return v;
    if (typeof v === "number" && Number.isFinite(v)) {
      return BigInt(Math.trunc(v));
    }
    return 0n;
  }

  function formatBigIntFr(v) {
    var s = toBigInt(v).toString();
    var neg = s.startsWith("-");
    if (neg) s = s.slice(1);
    var out = "";
    for (var i = 0; i < s.length; i++) {
      if (i > 0 && (s.length - i) % 3 === 0) out += "\u202F";
      out += s[i];
    }
    return neg ? "−" + out : out;
  }

  function squareInfo(n) {
    var bn = toBigInt(n);
    if (bn <= 0n) {
      return {
        value: bn,
        isSquare: false,
        root: null,
        lowerRoot: 0n,
        excess: bn,
        upperRoot: 1n,
        deficit: 1n - bn,
      };
    }
    var r = bigIsqrt(bn);
    var r2 = r * r;
    if (r2 === bn) {
      return {
        value: bn,
        isSquare: true,
        root: r,
        lowerRoot: r,
        excess: 0n,
        upperRoot: r,
        deficit: 0n,
      };
    }
    var nextR = r + 1n;
    return {
      value: bn,
      isSquare: false,
      root: null,
      lowerRoot: r,
      excess: bn - r2,
      upperRoot: nextR,
      deficit: nextR * nextR - bn,
    };
  }

  // Exact 8-line definitions: 3 rows, 3 cols, 2 diagonals
  var LINES = [
    { id: "r0", label: "Ligne 1", kind: "row", index: 0, cells: [[0, 0], [0, 1], [0, 2]] },
    { id: "r1", label: "Ligne 2", kind: "row", index: 1, cells: [[1, 0], [1, 1], [1, 2]] },
    { id: "r2", label: "Ligne 3", kind: "row", index: 2, cells: [[2, 0], [2, 1], [2, 2]] },
    { id: "c0", label: "Colonne 1", kind: "col", index: 0, cells: [[0, 0], [1, 0], [2, 0]] },
    { id: "c1", label: "Colonne 2", kind: "col", index: 1, cells: [[0, 1], [1, 1], [2, 1]] },
    { id: "c2", label: "Colonne 3", kind: "col", index: 2, cells: [[0, 2], [1, 2], [2, 2]] },
    { id: "d0", label: "Diagonale ↘", kind: "diag", index: 0, cells: [[0, 0], [1, 1], [2, 2]] },
    { id: "d1", label: "Diagonale ↙", kind: "diag", index: 1, cells: [[0, 2], [1, 1], [2, 0]] },
  ];

  function evaluateGrid(grid3x3) {
    var bg = [];
    var cellInfos = [];
    var counts = new Map();
    var allPositive = true;
    var squareCount = 0;

    for (var r = 0; r < 3; r++) {
      bg[r] = [];
      cellInfos[r] = [];
      for (var c = 0; c < 3; c++) {
        var val = toBigInt(grid3x3[r][c]);
        bg[r][c] = val;
        if (val <= 0n) allPositive = false;
        var key = val.toString();
        counts.set(key, (counts.get(key) || 0) + 1);
        var info = squareInfo(val);
        if (info.isSquare && val > 0n) squareCount++;
        cellInfos[r][c] = info;
      }
    }

    var duplicates = new Set();
    counts.forEach(function (cnt, key) {
      if (cnt > 1) duplicates.add(key);
    });
    var allDistinct = duplicates.size === 0;

    var lineResults = LINES.map(function (line) {
      var sum = 0n;
      for (var i = 0; i < 3; i++) {
        sum += bg[line.cells[i][0]][line.cells[i][1]];
      }
      return {
        id: line.id,
        label: line.label,
        kind: line.kind,
        index: line.index,
        cells: line.cells,
        sum: sum,
      };
    });

    // Mode of the 8 line sums (handles Parker Square honestly!)
    var sumFreq = new Map();
    var targetSum = lineResults[0].sum;
    var bestFreq = 0;
    lineResults.forEach(function (lr) {
      var k = lr.sum.toString();
      var f = (sumFreq.get(k) || 0) + 1;
      sumFreq.set(k, f);
      if (f > bestFreq || (f === bestFreq && lr.sum < targetSum)) {
        bestFreq = f;
        targetSum = lr.sum;
      }
    });

    var matchingLines = 0;
    lineResults.forEach(function (lr) {
      lr.matches = lr.sum === targetSum;
      if (lr.matches) matchingLines++;
    });

    return {
      grid: bg,
      cellInfos: cellInfos,
      lines: lineResults,
      targetSum: targetSum,
      matchingLines: matchingLines,
      squareCount: squareCount,
      allPositive: allPositive,
      allDistinct: allDistinct,
      duplicates: duplicates,
      distinctCount: counts.size,
      isFullSolution: allPositive && allDistinct && squareCount === 9 && matchingLines === 8,
    };
  }

  // Exact integer pairs (a, b) with 0 < a < e < b and a^2 + b^2 = 2*e^2
  function findSquarePairsForCenter(e) {
    var ei = Math.trunc(e);
    var twoE2 = 2n * BigInt(ei) * BigInt(ei);
    var e2 = BigInt(ei) * BigInt(ei);
    var pairs = [];
    for (var a = 1; a < ei; a++) {
      var a2 = BigInt(a) * BigInt(a);
      var b2 = twoE2 - a2;
      var b = bigIsqrt(b2);
      if (b * b === b2 && b > BigInt(ei)) {
        pairs.push({
          a: a,
          b: Number(b),
          step: Number(e2 - a2),
        });
      }
    }
    return pairs;
  }

  function isPrime(n) {
    var x = Math.trunc(n);
    if (x < 2) return false;
    if (x === 2 || x === 3) return true;
    if (x % 2 === 0 || x % 3 === 0) return false;
    for (var d = 5; d * d <= x; d += 6) {
      if (x % d === 0 || x % (d + 2) === 0) return false;
    }
    return true;
  }

  function testPrimeTripleMod56(p, q, r) {
    var nums = [Math.trunc(p), Math.trunc(q), Math.trunc(r)];
    var problems = [];
    if (new Set(nums).size !== 3) {
      problems.push("Les 3 nombres doivent être différents.");
    }
    nums.forEach(function (v) {
      if (!isPrime(v)) problems.push(v + " n'est pas un nombre premier.");
      else if (v % 4 !== 1) problems.push(v + " ne laisse pas 1 en le divisant par 4.");
    });
    if (problems.length > 0) {
      return { valid: false, blocked: false, reason: problems.join(" "), details: [] };
    }

    var qr7 = new Set([1, 2, 4]);
    var details = nums.map(function (v) {
      var r7 = v % 7;
      var r8 = v % 8;
      var isQr7 = qr7.has(r7);
      var b7 = isQr7 ? 0 : 1;
      var b16 = r8 === 1 ? 0 : 1;
      return {
        p: v,
        r7: r7,
        r8: r8,
        b7: b7,
        b16: b16,
        qr7Text: isQr7 ? "oui (carré mod 7)" : "non (pas carré mod 7)",
      };
    });

    var nqr7 = details.filter(function (d) {
      return d.b7 === 1;
    });
    var blocked = nqr7.length === 2 && nqr7[0].b16 !== nqr7[1].b16;
    var reason;
    if (blocked) {
      reason =
        "Bloqué à 100 % ! Exactement deux des trois nombres (" +
        nqr7[0].p +
        " et " +
        nqr7[1].p +
        ") ne sont pas des carrés modulo 7, et leurs restes modulo 8 sont différents (" +
        nqr7[0].r8 +
        " et " +
        nqr7[1].r8 +
        "). Aucun carré magique 3×3 de 9 carrés ne peut avoir pour base " +
        nums.join(" × ") +
        ".";
    } else if (nqr7.length !== 2) {
      reason =
        "Non bloqué par la règle simple mod 56 (" +
        nqr7.length +
        " nombre(s) non-carré mod 7 au lieu de 2). Il reste quand même éliminé à plus de 99,9999997 % par les 11 premiers de 7 à 43.";
    } else {
      reason =
        "Non bloqué par la règle mod 56 : les deux non-carrés mod 7 (" +
        nqr7[0].p +
        " et " +
        nqr7[1].p +
        ") ont le même reste modulo 8 (" +
        nqr7[0].r8 +
        "). Les autres petits premiers (11 à 43) l'éliminent tout de même dans plus de 99,9999997 % des cas.";
    }

    return { valid: true, blocked: blocked, reason: reason, details: details };
  }

  function makeQRSet(mod) {
    var s = new Uint8Array(mod);
    for (var i = 0; i < mod; i++) s[(i * i) % mod] = 1;
    return s;
  }

  // Generate 10,000 genuine admissible non-square odd candidate centers E
  // (all prime factors == 1 mod 4, omega(E) >= 2, not a perfect square)
  // and precompute the 13-bit mask of locks (Theorem 10) each one passes.
  function generatePseudoSquareSample(count) {
    var target = count || 10000;
    var locks = window.NT036.DATA.PSEUDO_SQ_LOCKS;
    var qrTables = locks.map(function (lk) {
      return lk.isMod8 ? null : makeQRSet(lk.mod);
    });

    // Small odd-only check: test n = 65, 69, 73, ... keeping only integers whose
    // prime factors are ALL == 1 (mod 4), omega >= 2, and NOT a perfect square.
    // 10,000 such numbers lie below ~115,000 (runs in < 10 ms!).
    var numbers = new Int32Array(target);
    var masks = new Uint16Array(target);
    var found = 0;
    var firstPassingAll = null;

    function isAdmissibleNonSqCenter(n) {
      var x = n;
      var omega = 0;
      var allEven = true;
      for (var d = 3; d * d <= x; d += 2) {
        if (x % d === 0) {
          if ((d & 3) !== 1) return false;
          var exp = 0;
          while (x % d === 0) {
            x = (x / d) | 0;
            exp++;
          }
          omega++;
          if ((exp & 1) === 1) allEven = false;
        }
      }
      if (x > 1) {
        if ((x & 3) !== 1) return false;
        omega++;
        allEven = false;
      }
      return omega >= 2 && !allEven;
    }

    var FULL_MASK = (1 << locks.length) - 1;
    for (var n = 65; found < target; n += 4) {
      if (!isAdmissibleNonSqCenter(n)) continue;
      var mask = 0;
      for (var i = 0; i < locks.length; i++) {
        var lk = locks[i];
        var ok = lk.isMod8 ? (n & 7) === 1 : qrTables[i][n % lk.mod] === 1;
        if (ok) mask |= 1 << i;
      }
      numbers[found] = n;
      masks[found] = mask;
      if (mask === FULL_MASK && firstPassingAll === null) {
        firstPassingAll = n;
      }
      found++;
    }

    return {
      count: target,
      numbers: numbers,
      masks: masks,
      maxE: numbers[target - 1],
      firstPassingAll: firstPassingAll,
      fullMask: FULL_MASK,
    };
  }

  function v2(n) {
    var c = 0;
    var x = Math.trunc(n);
    while (x > 0 && (x & 1) === 0) {
      x >>= 1;
      c++;
    }
    return c;
  }

  // Exact classification matching Theorems 1-3, 6-9, 11, 13, 15-17
  function classifyOmega2Pair(a, b) {
    var va = v2(a);
    var vb = v2(b);
    if (a === 1 || b === 1) {
      return {
        kind: "proven",
        shortLabel: "Prouvé impossible",
        title: "Impossible pour TOUS les nombres premiers",
        detail:
          "Dès qu'un des deux exposants vaut 1 (comme p" +
          (a === 1 ? "¹ × q" + toSup(b) : toSup(a) + " × q¹") +
          "), aucun carré magique de 9 carrés ne peut exister, aussi grands que soient p et q.",
        proofRef: "Théorème 3 (triple conjugué)",
      };
    }
    if (a + b <= 7) {
      return {
        kind: "proven",
        shortLabel: "Prouvé impossible",
        title: "Impossible pour TOUS les nombres premiers",
        detail:
          "Somme des exposants = " +
          (a + b) +
          " (≤ 7). Éliminé définitivement par calcul algébrique exact sur toutes les combinaisons possibles, sans exception jusqu'à l'infini.",
        proofRef: "Théorèmes 6–9, 11, 13",
      };
    }

    var reasons = [];
    if (Math.min(va, vb) <= 1 && Math.max(va, vb) <= 2) {
      reasons.push("famille des divisions par 7, 17 et 31 (paires/impaires)");
    }
    if (a % 3 !== 0 && b % 3 !== 0) {
      reasons.push("famille des divisions par 11, 13 et 37 (non multiples de 3)");
    }
    if (a % 5 !== 0 && b % 5 !== 0) {
      reasons.push("famille des divisions par 19, 41 et 61 (non multiples de 5)");
    }

    if (reasons.length > 0) {
      return {
        kind: "thm17",
        shortLabel: "Règles simples + rareté 0",
        title: "Frappé par des règles simples (infinité de paires bloquées) + densité nulle",
        detail:
          "Ce couple (" +
          a +
          ", " +
          b +
          ") fait partie des 95 % d'exposants bloqués par la " +
          reasons.join(" et la ") +
          ". De plus, la part de solutions possibles tend vers 0 %, et aucune n'existe jusqu'à E = 10³⁶.",
        proofRef: "Théorème 17 (95 %) + Théorèmes 15–16",
      };
    }

    return {
      kind: "density0",
      shortLabel: "Densité 0 + vérifié 10³⁶",
      title: "Quasiment 100 % impossible (densité 0) et vérifié jusqu'à E = 10³⁶",
      detail:
        "Ce rare couple (" +
        a +
        ", " +
        b +
        ") échappe aux 9 petits premiers du Théorème 17 (les 5 % restants). Mais nos théorèmes généraux prouvent que la proportion de paires (p, q) possibles vaut 0 %, et l'ordinateur a vérifié jusqu'à E = 10³⁶ sans rien trouver.",
      proofRef: "Théorèmes 15–16",
    };
  }

  var SUP_MAP = ["⁰", "¹", "²", "³", "⁴", "⁵", "⁶", "⁷", "⁸", "⁹"];
  function toSup(n) {
    return String(n)
      .split("")
      .map(function (ch) {
        return SUP_MAP[Number(ch)] || ch;
      })
      .join("");
  }

  return {
    LINES: LINES,
    bigIsqrt: bigIsqrt,
    toBigInt: toBigInt,
    formatBigIntFr: formatBigIntFr,
    squareInfo: squareInfo,
    evaluateGrid: evaluateGrid,
    findSquarePairsForCenter: findSquarePairsForCenter,
    isPrime: isPrime,
    testPrimeTripleMod56: testPrimeTripleMod56,
    generatePseudoSquareSample: generatePseudoSquareSample,
    classifyOmega2Pair: classifyOmega2Pair,
    toSup: toSup,
  };
})();
