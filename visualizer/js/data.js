/* eslint-disable no-var */
window.NT036 = window.NT036 || {};

window.NT036.DATA = {
  PRESETS: {
    loshu: {
      id: "loshu",
      label: "Lo Shu (classique)",
      badge: "Modèle ancien",
      grid: [
        [8, 1, 6],
        [3, 5, 7],
        [4, 9, 2],
      ],
      summary:
        "Le carré magique le plus connu : les 8 sommes valent 15 et les 9 nombres sont différents. Mais seulement 3 cases sont des carrés parfaits (1, 4 et 9).",
      editable: false,
    },
    parker: {
      id: "parker",
      label: "Parker (faux espoir)",
      badge: "7/8 sommes · doublons",
      grid: [
        [841, 1, 2209],
        [1681, 1369, 1],
        [529, 1681, 841],
      ],
      summary:
        "Toutes les cases sont des carrés parfaits, et 7 sommes sur 8 valent 3 051. Mais trois nombres se répètent (1, 841 et 1 681) et une diagonale vaut 4 107 au lieu de 3 051.",
      editable: false,
    },
    bremner: {
      id: "bremner",
      label: "Bremner (1999)",
      badge: "Record mondial : 7/9",
      grid: [
        [139129, 83521, 319225],
        [360721, 180625, 529],
        [42025, 277729, 222121],
      ],
      summary:
        "Le seul carré magique primitif à 7 carrés parfaits distincts connu depuis 1999. Les 8 sommes valent exactement 541 875. Seules deux cases ratent la cible : 360 721 et 222 121.",
      editable: false,
    },
    free: {
      id: "free",
      label: "À vous d'essayer",
      badge: "Bac à sable",
      roots: [
        [1, 2, 3],
        [4, 5, 6],
        [7, 8, 9],
      ],
      summary:
        "Changez la base de chaque case avec − et + (ou tapez un nombre). La grille élève chaque nombre au carré et recalcule les 8 sommes en direct.",
      editable: true,
    },
  },

  NONSQ6_EXAMPLE: {
    label: "Centre non carré (6/9, cas de test)",
    E: 25345,
    x: 13464,
    y: 10920,
    grid: [
      [11881, 27889, 36265],
      [49729, 25345, 961],
      [14425, 22801, 38809],
    ],
    summary:
      "Exemple réel vérifié par notre moteur : les 8 sommes valent 76 035 et 6 cases extérieures forment 3 paires complètes de carrés autour du centre 25 345 (qui n'est pas un carré).",
  },

  // Centers e with a^2 + b^2 = 2*e^2 for Chapter 2 circle explorer
  CIRCLE_CENTERS: [
    {
      e: 5,
      factorLabel: "5",
      omega: 1,
      note: "Un seul facteur premier : une seule paire primitive sur le cercle. Impossible d'en trouver 4.",
      highlightSteps: [],
    },
    {
      e: 25,
      factorLabel: "5 × 5",
      omega: 1,
      note: "Même au carré, un seul facteur premier ne donne qu'une paire neuve (l'autre est juste un agrandissement de e = 5).",
      highlightSteps: [],
    },
    {
      e: 65,
      factorLabel: "5 × 13",
      omega: 2,
      note: "Deux facteurs premiers donnent 4 paires sur le cercle. Mais nos calculs prouvent que leurs écarts ne peuvent jamais s'additionner correctement.",
      highlightSteps: [],
    },
    {
      e: 425,
      factorLabel: "5 × 5 × 17",
      omega: 2,
      note: "Le centre du record de Bremner (1999) ! Deux de ses paires (205/565 et 289/527) fournissent déjà 5 carrés avec le centre, plus 2 carrés isolés : 7 sur 9.",
      highlightSteps: [138600, 97104],
    },
    {
      e: 1105,
      factorLabel: "5 × 13 × 17",
      omega: 3,
      note: "Trois facteurs premiers donnent 13 paires différentes sur le cercle ! Pourtant, même ici, aucun agencement ne produit 9 carrés.",
      highlightSteps: [],
    },
  ],

  // 4 canonical opposite pairs in M(E, x, y)
  OPPOSITE_PAIRS: [
    {
      id: "x",
      shortLabel: "Paire 1",
      stepLabel: "x",
      cells: [
        [0, 0],
        [2, 2],
      ],
      desc: "Coin haut-gauche et coin bas-droit : même distance x autour du centre.",
      bremnerStep: 41496,
      bremnerA: "373²",
      bremnerB: "222 121 (raté)",
    },
    {
      id: "y",
      shortLabel: "Paire 2",
      stepLabel: "y",
      cells: [
        [0, 2],
        [2, 0],
      ],
      desc: "Coin haut-droit et coin bas-gauche : même distance y autour du centre.",
      bremnerStep: 138600,
      bremnerA: "205²",
      bremnerB: "565²",
    },
    {
      id: "x+y",
      shortLabel: "Paire 3",
      stepLabel: "x + y",
      cells: [
        [1, 0],
        [1, 2],
      ],
      desc: "Bord gauche et bord droit : leur distance au centre vaut obligatoirement la somme x + y.",
      bremnerStep: 180096,
      bremnerA: "23²",
      bremnerB: "360 721 (raté)",
    },
    {
      id: "y-x",
      shortLabel: "Paire 4",
      stepLabel: "y − x",
      cells: [
        [0, 1],
        [2, 1],
      ],
      desc: "Bord haut et bord bas : leur distance au centre vaut obligatoirement l'écart |x − y|.",
      bremnerStep: 97104,
      bremnerA: "289²",
      bremnerB: "527²",
    },
  ],

  // Near-miss silhouettes for Chapter 3
  SILHOUETTES: [
    {
      id: "goal9",
      label: "Objectif NT-036",
      score: "9 / 9 carrés",
      status: "Inconnu (0 trouvé)",
      mask: [
        [1, 1, 1],
        [1, 1, 1],
        [1, 1, 1],
      ],
      caption: "La grille parfaite : 9 carrés parfaits tous différents et 8 sommes égales.",
    },
    {
      id: "miss8c",
      label: "8 carrés (centre raté)",
      score: "8 / 9 carrés",
      status: "0 jusqu'à E = 10¹²",
      mask: [
        [1, 1, 1],
        [1, 0, 1],
        [1, 1, 1],
      ],
      caption: "Toutes les cases extérieures sont des carrés ; seul le milieu ne l'est pas. Notre filtre ×5 300 cible exactement cette forme.",
    },
    {
      id: "miss8e",
      label: "8 carrés (bord raté)",
      score: "8 / 9 carrés",
      status: "0 jusqu'à E = 10¹⁸",
      mask: [
        [1, 1, 1],
        [0, 1, 1],
        [1, 1, 1],
      ],
      caption: "Une seule case du bord échoue. Éliminée avec les 9 carrés jusqu'à E = 10¹⁸.",
    },
    {
      id: "bremner7",
      label: "Bremner (1999)",
      score: "7 / 9 carrés",
      status: "Unique connu",
      mask: [
        [1, 1, 1],
        [0, 1, 1],
        [1, 1, 0],
      ],
      caption: "Le seul exemple primitif connu depuis 1999 : un coin et un bord non alignés échouent.",
    },
    {
      id: "nonsq6",
      label: "Centre non carré (6/9)",
      score: "6 / 9 carrés",
      status: "Trouvé (E = 25 345)",
      mask: [
        [1, 1, 0],
        [1, 0, 1],
        [0, 1, 1],
      ],
      caption: "Un vrai exemple trouvé et vérifié (somme 76 035) : 3 paires complètes de carrés mais le centre et une diagonale manquent.",
    },
  ],

  // 13 locks for 8SQ_MISSING_CENTER (Theorem 10 — mod 8 + 12 primes)
  PSEUDO_SQ_LOCKS: [
    { id: "m8", label: "÷ 8 (= 1)", mod: 8, isMod8: true, bit: 0, note: "Tout carré impair laisse toujours 1 en le divisant par 8." },
    { id: "p3", label: "÷ 3", mod: 3, bit: 1, note: "Reste autorisé : 0 ou 1 (jamais 2)." },
    { id: "p5", label: "÷ 5", mod: 5, bit: 2, note: "Reste autorisé : 0, 1 ou 4." },
    { id: "p7", label: "÷ 7", mod: 7, bit: 3, note: "Reste autorisé : 0, 1, 2 ou 4." },
    { id: "p11", label: "÷ 11", mod: 11, bit: 4, note: "Un seul verrou divise déjà par près de 2." },
    { id: "p13", label: "÷ 13", mod: 13, bit: 5, note: "Se comporte comme un carré modulo 13." },
    { id: "p17", label: "÷ 17", mod: 17, bit: 6, note: "Obligatoire même quand le centre n'est pas un carré." },
    { id: "p19", label: "÷ 19", mod: 19, bit: 7, note: "Réduit encore les survivants de moitié." },
    { id: "p23", label: "÷ 23", mod: 23, bit: 8, note: "Vérifié de manière exhaustive sur Z/23Z." },
    { id: "p29", label: "÷ 29", mod: 29, bit: 9, note: "Écarte les faux centres restants." },
    { id: "p31", label: "÷ 31", mod: 31, bit: 10, note: "Avant-dernier grand verrou découvert." },
    { id: "p41", label: "÷ 41", mod: 41, bit: 11, note: "41 est le plus grand verrou avant le saut à 79." },
    { id: "p79", label: "÷ 79", mod: 79, bit: 12, note: "Dernier verrou forcé (aucun autre jusqu'à 200) !" },
  ],

  // Exact rational upper-bound funnel for square-free e = p * q * r (Theorem 15, verify_theorem15_zero_density.py)
  PQR_FUNNEL: [
    { ell: 7, avgPass: 0.421053, rawBound: 32.0, invText: "76 motifs possibles", pctText: "Filtre individuel : 42,1 % par motif" },
    { ell: 11, avgPass: 0.473684, rawBound: 15.0, invText: "Cumul divisé par 2", pctText: "Filtre individuel : 47,4 % par motif" },
    { ell: 13, avgPass: 0.473684, rawBound: 7.407407, invText: "Cumul divisé par 4", pctText: "Filtre individuel : 47,4 % par motif" },
    { ell: 17, avgPass: 0.195724, rawBound: 1.466435, invText: "Presque sous 100 %", pctText: "Filtre individuel : 19,6 % par motif" },
    { ell: 19, avgPass: 0.129263, rawBound: 0.1900185, invText: "1 sur 5,3 survivants", pctText: "81,0 % déjà éliminés" },
    { ell: 23, avgPass: 0.146199, rawBound: 0.02885697, invText: "1 sur 35 survivants", pctText: "97,1 % éliminés" },
    { ell: 29, avgPass: 0.04987, rawBound: 0.001515112, invText: "1 sur 660 survivants", pctText: "99,85 % éliminés" },
    { ell: 31, avgPass: 0.046669, rawBound: 0.00007441245, invText: "1 sur 13 439 survivants", pctText: "99,9926 % éliminés" },
    { ell: 37, avgPass: 0.038337, rawBound: 0.000003133402, invText: "1 sur 319 142 survivants", pctText: "99,99969 % éliminés" },
    { ell: 41, avgPass: 0.04, rawBound: 0.0000001217083, invText: "1 sur 8,2 millions", pctText: "99,999988 % éliminés" },
    { ell: 43, avgPass: 0.023291, rawBound: 2.9529768e-9, invText: "1 sur 338 641 330", pctText: "99,99999970 % éliminés !" },
  ],

  TRIPLE_PRESETS: [
    { label: "5, 17, 29 (bloqué)", p: 5, q: 17, r: 29 },
    { label: "5, 41, 29 (bloqué)", p: 5, q: 41, r: 29 },
    { label: "5, 13, 17 (passe mod 56)", p: 5, q: 13, r: 17 },
  ],

  // Honest log10 magnitude ruler for Chapter 5 (case centrale E)
  BOUNDS: [
    {
      id: "bremner",
      label: "Record connu (Bremner, 7/9)",
      log10E: 5.257,
      valueText: "E = 180 625 (≈ 10⁵)",
      detail: "Seul exemple primitif à 7 carrés parfaits. Base centrale e = 425.",
      kind: "record",
    },
    {
      id: "nonsq8",
      label: "8 carrés (centre non carré)",
      log10E: 12,
      valueText: "E ≤ 10¹² (mille milliards)",
      detail: "5,295 milliards de centres visités grâce au filtre ×5 300. Aucune solution.",
      kind: "bound",
    },
    {
      id: "all7",
      label: "Toutes les 6 formes à 7 carrés (centre carré)",
      log10E: 14,
      valueText: "E ≤ 10¹⁴ (base e ≤ 10⁷)",
      detail: "Seul Bremner existe sur toute cette plage.",
      kind: "bound",
    },
    {
      id: "all9",
      label: "9 carrés & 8 carrés (centre carré)",
      log10E: 18,
      valueText: "E ≤ 10¹⁸ (base e ≤ 10⁹)",
      detail: "17,48 millions de centres et 5,144 milliards de paires vérifiés. Aucune solution.",
      kind: "bound",
    },
    {
      id: "omega2",
      label: "2 facteurs premiers (pᵃ × qᵇ)",
      log10E: 36,
      valueText: "E ≤ 10³⁶ (base e ≤ 10¹⁸)",
      detail: "37,33 millions de centres et 3,694 milliards de paires vérifiés. Aucune solution.",
      kind: "bound",
    },
  ],

  EXTRA_HUNTS: [
    {
      label: "Pell 7.III (sans racine carrée)",
      range: "h ≤ 3 000 000, e ≤ 10¹⁸",
      result: "3,458 Md paires · 0 trouvée",
    },
    {
      label: "Pell 7.IV (famille de Bremner)",
      range: "h ≤ 1 000 000, e ≤ 10¹⁸",
      result: "1,460 Md paires · unique : Bremner",
    },
    {
      label: "Espace rationnel 2D · 7.IV",
      range: "M = 500 (e jusqu'à ~2,5×10¹¹)",
      result: "7,456 Md paires · unique : Bremner",
    },
    {
      label: "Espace rationnel 2D · 7.V + 7.VI",
      range: "M = 350 (e jusqu'à ~10¹¹)",
      result: "4,960 Md paires · 0 trouvée",
    },
  ],

  // Guided Story Mode walkthrough (automated interactive tour)
  STORY_STEPS: [
    {
      chapter: 1,
      durationMs: 6500,
      action: { preset: "loshu" },
      text: "Voici le carré magique classique (Lo Shu) : chaque ligne, colonne et diagonale fait 15. Mais seulement 3 cases sont des carrés parfaits.",
    },
    {
      chapter: 1,
      durationMs: 7000,
      action: { preset: "parker" },
      text: "Le célèbre carré de Parker remplit les 9 cases avec des carrés parfaits… mais il triche : des nombres se répètent et une diagonale échoue (4 107 ≠ 3 051).",
    },
    {
      chapter: 1,
      durationMs: 7000,
      action: { preset: "bremner" },
      text: "Le défi NT-036 demande 9 carrés différents et 8 sommes égales. Depuis 1999, le record mondial (Bremner) bloque à 7 carrés sur 9.",
    },
    {
      chapter: 2,
      durationMs: 7500,
      action: { pairIndex: 1, circleCenter: 5 },
      text: "Pour équilibrer toutes les sommes, chaque paire opposée agit comme une balançoire autour du centre E. Avec un seul facteur premier (e = 5), une seule paire existe.",
    },
    {
      chapter: 2,
      durationMs: 8000,
      action: { pairIndex: 3, circleCenter: 425 },
      text: "Pour trouver 4 paires de carrés, on cherche des points entiers sur un cercle (a² + b² = 2e²). Le centre e = 425 de Bremner en offre plusieurs, mais jamais 4 compatibles.",
    },
    {
      chapter: 3,
      durationMs: 8000,
      action: { inspectCell: "360721" },
      text: "En zoomant sur une des 2 cases ratées de Bremner : 360 721 remplit un grand carré de 600 × 600… mais il reste un ruban orange de 721 carreaux en trop.",
    },
    {
      chapter: 4,
      durationMs: 9000,
      action: { triggerCascade: true },
      text: "Pour chasser un carré à 8 carrés (seul le centre manque), 12 verrous de division font fondre les 10 000 premiers candidats réels jusqu'à 0 (le premier survivant est 625 465, soit 1 sur ~5 300).",
    },
    {
      chapter: 4,
      durationMs: 8000,
      action: { triplePreset: 0 },
      text: "Pour les centres à 3 nombres premiers (p × q × r), 11 petits nombres premiers éliminent déjà plus de 99,9999997 % des cas (moins de 1 sur 338 millions).",
    },
    {
      chapter: 5,
      durationMs: 8500,
      action: { matrixFocus: [4, 3] },
      text: "Sur cette carte des puissances pᵃ × qᵇ : en bleu plein, c'est prouvé impossible jusqu'à l'infini ; en hachuré, 95 % des combinaisons sont frappées par des règles élémentaires.",
    },
    {
      chapter: 5,
      durationMs: 7500,
      action: { matrixFocus: [2, 2] },
      text: "Enfin, nos programmes C++ ont vérifié jusqu'à E = 10¹⁸ (et 10³⁶ pour 2 nombres premiers) sans erreur. L'énigme reste ouverte : explorez librement !",
    },
  ],
};
