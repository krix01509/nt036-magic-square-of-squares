# NT-036 — Carré magique 3×3 de carrés parfaits distincts

Recherche mathématique et algorithmique reproductible sur le problème ouvert **[UnsolvedMath NT-036](https://www.unsolvedmath.com/problems/NT-036)** : existe-t-il 9 entiers strictement positifs et deux à deux distincts dont les carrés forment un carré magique 3×3 (même somme $S = 3e^2$ sur les 3 lignes, 3 colonnes et 2 diagonales) ?

**Statut** : problème toujours ouvert (aucune solution à 9 carrés ni à 8 carrés trouvée ; le carré de Bremner 1999, $e = 425$, reste l'unique carré primitif à 7 carrés connu).

---

## Documents et applications

- **Monographie complète des preuves (PDF, A4 tagué)** : [`docs/NT036_Monographie_Preuves_et_Bornes.pdf`](docs/NT036_Monographie_Preuves_et_Bornes.pdf)
- **Application interactive pédagogique (hors-ligne, 5 chapitres + Mode histoire)** : [`visualizer/index.html`](visualizer/index.html) *(directement déployable via GitHub Pages)*
- **Rapport de synthèse** : [`FINAL_REPORT.md`](FINAL_REPORT.md)
- **Journal de recherche complet** : [`RESEARCH_LOG.md`](RESEARCH_LOG.md)

---

## Résultats théoriques certifiés (17 théorèmes)

| Théorème | Résultat principal | Script certifié |
|---|---|---|
| **Thm 1** | Impossibilité de $\omega(e) = 1$ ($e = p^a$, $E = p^a$) | `proofs/audit_local_and_pq.py` |
| **Thm 2** | Impossibilité de $e = p q$ (9 carrés) | `proofs/prove_pq_and_omega2.py` |
| **Thm 3** | Triple conjugué impossible (4 courbes elliptiques de rang 0) → élimine tout $e = p^a q$ et $E = p^a q, p^a q^2$ | `proofs/verify_conjugate_triple_theorem.py` |
| **Thm 4 (Fort)** | Quadruple multiplicatif impossible pour tout centre $E$ (carré ou non) → élimine tout $E = pqr$ (`8SQ_MISSING_CENTER`) | `proofs/verify_strong_theorem4.py` |
| **Thm 5** | Triple multiplicatif impossible → ramène $e = pqr$ à 6 orbites $B_3$ (76 quadruplets) | `proofs/verify_multiplicative_triple_theorem.py` |
| **Thms 6–9, 11, 13** | Impossibilité exacte par résultants sur $\mathbb{Z}[u,v]$ (1 824 systèmes) : tout $\omega(e) \le 2$ avec $\min(a,b) \le 1$ ou $a+b \le 7$ | `proofs/prove_p*q*_exact.py` |
| **Thm 10** | Obstruction pseudo-carrée sur `8SQ_MISSING_CENTER` : $E \equiv 1 \pmod 8$ et QR mod 12 premiers ($\{3,\dots,79\}$, ×5 300) | `proofs/audit_nonsq_E_qr_obstruction.py` |
| **Thm 12** | 52 triples primitifs de rang 1 ($k_3 \le 8$, 832 factorisations) : 0 solution non dégénérée | `proofs/prove_rank1_triples.py` |
| **Thm 14** | 18,75 % (3/16) des triplets $e = pqr$ bloqués explicitement mod 56 | `proofs/verify_theorem14_pqr_density.py` |
| **Thm 15** | Densité naturelle 0 universelle (3 paires complètes) + borne rationnelle exacte $e = pqr \le 2{,}953 \times 10^{-9}$ ($< 1 / 338{,}6$ M) | `proofs/verify_theorem15_zero_density.py` |
| **Thm 16** | Densité naturelle 0 universelle étendue aux **12 orbites à $\ge 7$ carrés** (preuve UFD + Lang–Weil + Chebotarev) | `proofs/verify_theorem16_7sq_zero_density.py` |
| **Thm 17** | Obstructions élémentaires sur **19/20 = 95,00 %** de tous les exposants $(a, b) \in \mathbb{Z}_{\ge 1}^2$ via 9 petits premiers | `proofs/verify_theorem17_95pct.py` |

## Bornes de calcul certifiées (moteurs C++20 `__int128`)

| Classe | Plage certifiée | Hits | Moteur |
|---|---|---|---|
| **3 paires, centre carré** (9-sq, 8-sq, `7.I`, `7.II`) | $e \le 10^9$ ($E \le 10^{18}$) | 0 | `src/nt036_3pair_seg.cpp` |
| **$\omega(e) \le 2$ (3 paires)** | $e \le 10^{18}$ ($E \le 10^{36}$) | 0 | `src/nt036_engine_v2.cpp` |
| **Centre non carré `8SQ_MISSING_CENTER`** | $E \le 10^{12}$ | 0 | `src/nt036_8sq_center.cpp` |
| **Centre non carré `7.VII` + `7.VIII`** | $E \le 10^{10}$ | 0 | `src/nt036_8sq_center.cpp` |
| **Toutes les 6 orbites 7-sq (centre carré)** | $e \le 10^7$ ($E \le 10^{14}$) | 1 (Bremner $e=425$) | `src/nt036_engine_v2.cpp` |
| **Pell $\mathbb{Z}[\sqrt{2}]$ `7.IV` & `7.III`** | $h \le 10^6$ (`7.IV`), $3\times 10^6$ (`7.III`), $e \le 10^{18}$ | 1 (`7.IV`: Bremner) / 0 (`7.III`) | `src/nt036_pell_7iv.cpp`, `src/nt036_pell_7iii.cpp` |
| **Espace rationnel 2D $(t, s)$ `7.IV`, `7.V+7.VI`** | $M = 500$ (`7.IV`), $M = 350$ (`7.V+7.VI`) | 1 (Bremner) / 0 | `src/nt036_ts_7iv_fast.cpp`, `src/nt036_ts_7v_7vi.cpp` |

---

## Reproduire en une commande

```bash
make                        # Compile les 9 moteurs C++20
python3 run_full_audit.py   # Audit complet (vérificateur, moteurs, 12 scripts de preuve)
make pdf                    # Reconstruit la monographie PDF et les figures 300 DPI
```

### Structure du dépôt

- `verify.py` & `tests/` : vérificateur exact en précision arbitraire (Python / SymPy, zéro flottant).
- `proofs/` : scripts autonomes certifiant les Théorèmes 1 à 17.
- `src/` : moteurs C++20 (`__int128`, cribles segmentés) et réductions Pell.
- `visualizer/` : application web interactive hors-ligne (HTML/CSS/JS pur, aucun build).
- `docs/` : monographie PDF complète, script générateur `build_monograph_pdf.py` et figures 300 DPI.
