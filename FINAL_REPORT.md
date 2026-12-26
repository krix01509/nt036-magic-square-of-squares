# NT-036 — Rapport de recherche et résultats certifiés
**Problème ouvert** : UnsolvedMath NT-036 — Existe-t-il un carré magique $3\times 3$ formé de 9 carrés parfaits strictement positifs et deux à deux distincts ?

$$M(E, x, y) = \begin{pmatrix} E-x & E+x-y & E+y \\ E+x+y & E & E-x-y \\ E-y & E-x+y & E+x \end{pmatrix}, \qquad E = e^2, \; x, y > 0, \; x \ne y, \; x+y < E.$$

**Statut du problème** : Toujours ouvert (aucune solution à 9 carrés ni à 8 carrés n'a été trouvée, ni de second carré primitif à 7 carrés au-delà du carré de Bremner 1999 $e=425$).
**Acquis de cette session** : **17 théorèmes / familles d'obstructions certifiés par machine** (arithmétique exacte, descentes par 2-isogénies, résultants exacts sur $\mathbb{Z}[u,v]$, groupes de classes de rayons sur $\mathbb{Q}(i)$ et bornes de Lang–Weil/Chebotarev) + **9 bornes de calcul certifiées par moteurs C++20** (`__int128`, RAM $< 300$ Mo, tous validés par tests de non-régression).

---

## 1. Protocole de vérification (Règles d'or #1–#4)

- **Vérificateur indépendant exact** : [verify.py](file:///home/krisrh/nt036_research/verify.py) (entiers Python arbitraires + contre-vérification `--sympy`, zéro flottant, zéro débordement 64 bits) et sa suite unitaire [tests/test_verify.py](file:///home/krisrh/nt036_research/tests/test_verify.py).
- **Non-régression des moteurs C++20** : chaque moteur retrouve les cas de référence avant tout lancement sur plage inconnue (Bremner 1999 `e=425, x=41496, y=138600` pour les moteurs à centre carré ; `E=25345, x=13464, y=10920` pour les moteurs à centre non carré ; `--selftest` pour les moteurs `7.III` et `7.V+7.VI`).
- **Audit automatisé reproductible** : [run_full_audit.py](file:///home/krisrh/nt036_research/run_full_audit.py) ré-exécute l'ensemble de la chaîne (Règles d'or #1, #2 et #3) avec code de sortie 0.
- **Journal complet** : [RESEARCH_LOG.md](file:///home/krisrh/nt036_research/RESEARCH_LOG.md).

---

## 2. Résultats théoriques certifiés (17 théorèmes)

### A. Obstructions locales & congruences exhaustives
- **NT-036 (9 carrés primitifs)** — [audit_local_and_pq.py](file:///home/krisrh/nt036_research/proofs/audit_local_and_pq.py), [audit_primes_upto_500.py](file:///home/krisrh/nt036_research/proofs/audit_primes_upto_500.py) :
  - $e$ impair, tous les facteurs premiers $p \mid e$ vérifient $p \equiv 1 \pmod 4$.
  - $24 \mid \gcd(x, y)$ (et $120 \mid \gcd(x, y)$ dès que $5 \nmid e$).
  - **Lemme premier** : pour tout $p \mid E$, $p \mid D_k \iff p^2 \mid D_k$ (et $p^2 \mid E$), et au plus un des 4 pas $\{x, y, x+y, |x-y|\}$ est divisible par $p$.
  - **Diviseurs premiers obligatoires de $xy(x+y)(x-y)$** (exhaustif sur $p \le 500$) : toujours $\{3,5,7,11,13,17,19,23,31,43,47,67\}$, plus $\{29,37,41,53,61\}$ dès que $p \nmid e$ (avec nombre exact de pas non nuls mod $\ell$ dans $\{0, 3\}$ pour chacun de ces 15 premiers !).
- **Théorème 10 (Obstruction pseudo-carrée sur centre non carré $E$)** — [audit_nonsq_E_qr_obstruction.py](file:///home/krisrh/nt036_research/proofs/audit_nonsq_E_qr_obstruction.py) :
  - Tout `8SQ_MISSING_CENTER` primitif impose $E \equiv 1 \pmod 8$ et $\left(\frac{E}{p}\right) \in \{0, +1\}$ pour **12 premiers** $\{3,5,7,11,13,17,19,23,29,31,41,79\}$ (aucun autre jusqu'à $p=200$, facteur de réduction exact $\approx 5\,300\times$).
  - `7.VII` impose $E \equiv 1 \pmod 8$ et QR mod $\{3,5,7,11,13,17\}$ ; `7.VIII` impose $E \equiv 1 \pmod 8$ et QR mod $\{3,5,7,17,19\}$.

### B. Obstructions multiplicatives universelles dans $S^1(\mathbb{Q})$ (courbes elliptiques de rang 0)
Les trois relations multiplicatives les plus simples entre paramètres gaussiens sur le cercle unité $S^1(\mathbb{Q})$ sont **inconditionnellement impossibles** (certifiées par descentes par 2-isogénies avec certificats locaux explicites + énumération exhaustive de torsion de Lutz–Nagell) :

| Théorème | Énoncé exact | Courbes elliptiques (rang 0 certifié) | Conséquences immédiates | Script certifié |
|---|---|---|---|---|
| **Thm 1** | $\omega(e) = 1$ ($e = p^a$, $E = p^a$) impossible | Lemme premier + tiroirs | Élimine tous les $e = p^a$ (9-sq, 8-sq centre carré, `8SQ_MISSING_CENTER`) | [audit_local_and_pq.py](file:///home/krisrh/nt036_research/proofs/audit_local_and_pq.py) |
| **Thm 2** | $e = p q$ impossible (9-sq) | Inégalités réelles élémentaires | Élimine tous les $e = pq$ | [prove_pq_and_omega2.py](file:///home/krisrh/nt036_research/proofs/prove_pq_and_omega2.py) |
| **Thm 3** | **Triple conjugué** $(\zeta\eta, \zeta\bar{\eta}, \zeta)$ impossible pour 3 paires complètes ($\eta \in S^1(\mathbb{Q})$) | $E_0: y^2=x^3-6x^2+x$, $E_1: y^2=x^3-3x^2+x$, $E_2: y^2=x^3+30x^2+x$, $E_A: y^2=x^3-14x^2+81x$ | Élimine **tout $e = p^a q$ ($\forall a \ge 1$)** pour 9-sq/8-sq, et **tout $E = p^a q, p^a q^2$ ($\forall a \ge 1$)** pour `8SQ_MISSING_CENTER` | [verify_conjugate_triple_theorem.py](file:///home/krisrh/nt036_research/proofs/verify_conjugate_triple_theorem.py) |
| **Thm 4 (Fort)** | **Quadruple multiplicatif** $z_1^{\pm 1} z_2^{\pm 1} z_3^{\pm 1} z_4^{\pm 1} \in \mathbb{Q}^\times \cup i\mathbb{Q}^\times$ impossible pour **tout centre $E$ (carré ou non carré)** | $E_1: y^2=x^3-3x^2+x$, $E_{pqr}: y^2=x^3-6x^2+25x$ (48 systèmes exhaustifs) | Tue l'Orbite 10 de $e = pqr$ **et TOUS les $E = pqr$ sans facteur carré** pour `8SQ_MISSING_CENTER` | [verify_strong_theorem4.py](file:///home/krisrh/nt036_research/proofs/verify_strong_theorem4.py) |
| **Thm 5** | **Triple multiplicatif** $z_3 = z_1 z_2$ impossible (centre carré) | $E_{\text{add},1}: y^2=x(x+1)(x+9)$, $E_{\text{add},2}: y^2=x(x+1)(x-3)$ | Tue les Orbites 1, 2, 8 de $e = pqr$ (réduit 715 quadruplets à 6 orbites $B_3$ / 76 quadruplets) ; élimine $e = pq$ même pour 3 paires (`7.I`, `7.II`, 8-sq) | [verify_multiplicative_triple_theorem.py](file:///home/krisrh/nt036_research/proofs/verify_multiplicative_triple_theorem.py) |
| **Thm 12** | **Triples de rang 1** $(k_1 A, k_2 A, k_3 A)$, $1 \le k_1 < k_2 < k_3 \le 8$ (52 triples primitifs, 832 systèmes) | Factorisations exactes dans $\mathbb{Z}[u]$ | 0 solution rationnelle non dégénérée (centres carrés et non carrés) | [prove_rank1_triples.py](file:///home/krisrh/nt036_research/proofs/prove_rank1_triples.py) |

### C. Impossibilité exacte sur $\omega(e) = 2$ (résultants exacts sur $\mathbb{Z}[u, v]$)
Tous les couples d'exposants $(a, b)$ avec **$\min(a, b) \le 1$** (Théorème 3) ou **$a + b \le 7$** sont **100 % prouvés impossibles pour tous les premiers $p, q$ jusqu'à l'infini** :
- **Thm 6** ($e = p^2 q^2$, 96 systèmes) : [prove_p2q2_exact.py](file:///home/krisrh/nt036_research/proofs/prove_p2q2_exact.py) — `zero_res=0, hits=0`.
- **Thm 7** ($e = p^3 q^2$, 192 systèmes) : [prove_p3q2_exact.py](file:///home/krisrh/nt036_research/proofs/prove_p3q2_exact.py) — `zero_res=0, hits=0`.
- **Thm 8** ($e = p^4 q^2$, 288 systèmes) : [prove_pa_q2_parallel.py](file:///home/krisrh/nt036_research/proofs/prove_pa_q2_parallel.py) — `zero_res=0, hits=0`.
- **Thm 9** ($e = p^3 q^3$, 288 systèmes) : [prove_pa_q2_parallel.py](file:///home/krisrh/nt036_research/proofs/prove_pa_q2_parallel.py) — `zero_res=0, hits=0`.
- **Thm 11** ($e = p^5 q^2$, 384 systèmes) : [prove_p5q2_exact.py](file:///home/krisrh/nt036_research/proofs/prove_p5q2_exact.py) — `zero_res=0, hits=0`.
- **Thm 13** ($e = p^4 q^3$, 576 systèmes, 12 blocs) : [prove_p4q3_exact.py](file:///home/krisrh/nt036_research/proofs/prove_p4q3_exact.py) — `zero_res=0, hits=0`.

### D. Théorèmes de densité (densité naturelle 0 universelle & obstructions infinies en exposants)
- **Théorème 14 (Densité explicite mod 56 sur $e = pqr$)** — [verify_theorem14_pqr_density.py](file:///home/krisrh/nt036_research/proofs/verify_theorem14_pqr_density.py) :
  - **3/16 = 18,75 %** de tous les triplets de premiers $\{p, q, r\} \equiv 1 \pmod 4$ (exactement deux non-résidus quadratiques mod 7, incongruents mod 8) sont impossibles pour NT-036 par les seuls morphismes de parité dans $\mathbb{Z}[i]/(8)$ et $S^1(\mathbb{F}_7) \cong \mathbb{Z}/8\mathbb{Z}$.
- **Théorème 15 (Densité naturelle nulle universelle — tous les carrés à $\ge 3$ paires)** — [verify_theorem15_zero_density.py](file:///home/krisrh/nt036_research/proofs/verify_theorem15_zero_density.py) :
  - Via le morphisme $\psi : \mathbb{Z}[i] \to \mathbb{F}_\ell$ ($\ell \equiv 1 \pmod 4$), $2 j_0 (D/e^2) \equiv \pm (W^2 - W^{-2}) \pmod \ell$ (et $W - W^{-1}$ pour centre non carré), la disjonction des 6 supports monomiaux, le lemme de Schwartz–Zippel et l'équidistribution de Chebotarev dans le corps de classes de rayons $K_{(\ell)}/\mathbb{Q}(i)$ (plus induction de Landau) :
    - **Densité naturelle 0 (100 % impossibles)** pour toute base fixée $e = m \cdot p^a$ (resp. $E = m \cdot p^a$), pour toute signature $(a_1, \dots, a_r)$, **et pour tout ensemble de centres $e \le X$ à $\omega(e) \le K$ (exposants non bornés, $\forall K \ge 1$)** couvrant 9-sq, les 3 orbites 8-sq, `7.I`, `7.II`, `7.VII`, `7.VIII`.
  - **Certificat rationnel exact (sans flottants) pour $e = pqr$** : avec les seuls 11 premiers $\ell \in \{7,11,13,17,19,23,29,31,37,41,43\}$, la densité survivante est $\le \frac{489\,098\,090\,857}{165\,628\,828\,366\,848\,000\,000} \approx 2{,}953 \times 10^{-9}$ ($< 1$ sur $338\,641\,330$, soit **$\ge 99{,}99999970\,\%$ éliminés**).
- **Théorème 16 (Densité naturelle nulle universelle — TOUTES les 12 orbites à $\ge 7$ carrés, dont Bremner `7.IV` / Énigme #1 de Boyer)** — [verify_theorem16_7sq_zero_density.py](file:///home/krisrh/nt036_research/proofs/verify_theorem16_7sq_zero_density.py) :
  - Preuve UFD en 5 lignes via l'identité réciproque $P(T) + T^{4k_2} P(T^{-1}) = 2 T^{2k_2}$ que toute case externe additionnelle d'un carré à 2 paires est non carrée dans $\overline{\mathbb{F}}_\ell(z)$ ($\ell \ge 5$). Par Lang–Weil + CRT + Chebotarev, **100 %** des centres $e \le X$ à $\omega(e) \le K$ (exposants non bornés) n'admettent **aucun** carré magique primitif à 7, 8 ou 9 carrés (toutes les 12 orbites $D_4$).
- **Théorème 17 (Obstructions élémentaires infinies en exposants sur $\omega(e) = 2$)** — [verify_theorem17_omega2_infinite_exp.py](file:///home/krisrh/nt036_research/proofs/verify_theorem17_omega2_infinite_exp.py) & [verify_theorem17_95pct.py](file:///home/krisrh/nt036_research/proofs/verify_theorem17_95pct.py) :
  - Sans courbes elliptiques ni Chebotarev : par les seuls quotients cycliques $S^1(\mathbb{F}_\ell)/H \cong \mathbb{Z}/m_\ell\mathbb{Z}$ sur 9 petits premiers ($\{7,17,31\}$ 2-adique = 3/4 ; $\{11,13,37\}$ 3-adique = 4/9 ; $\{19,41,61\}$ 5-adique = 16/25), **exactement 19/20 = 95,00 % de tous les couples d'exposants $(a, b) \in \mathbb{Z}_{\ge 1}^2$ jusqu'à l'infini** possèdent une famille explicite de densité positive de paires de premiers $\{p, q\}$ inconditionnellement impossibles (pour $(a, b)$ impairs, $p, q \bmod 56$ suffit : 12,5 % des paires).

---

## 3. Bornes de calcul certifiées (moteurs C++20, `__int128`, RAM $< 300$ Mo)

| Classe ciblée | Plage certifiée | Volume exploré | Solutions trouvées | Moteur & temps |
|---|---|---|---|---|
| **Tous les carrés à 3 paires, centre carré** (9-sq, 8-sq centre carré, `7.I`, `7.II`) | **$e \le 10^9$ ($E \le 10^{18}$)** | 17 484 755 centres / 5,144 Md paires | **0** | [nt036_3pair_seg.cpp](file:///home/krisrh/nt036_research/src/nt036_3pair_seg.cpp) (482,8 s, $< 15$ Mo) |
| **$\omega(e) \le 2$ (3 paires : 9-sq, 8-sq, `7.I`, `7.II`)** | **$e \le 10^{18}$ ($E \le 10^{36}$)** | 37 327 731 centres / 3,694 Md paires | **0** | [nt036_engine_v2.cpp](file:///home/krisrh/nt036_research/src/nt036_engine_v2.cpp) (215,3 s + 55,8 s crible) |
| **Centre non carré `8SQ_MISSING_CENTER`** (Thms 1, 3, 4-Fort + Thm 10 12-QR) | **$E \le 10^{12}$ (mille milliards)** | 5,295 Md visités / 1,800 M passés QR | **0** | [nt036_8sq_center.cpp](file:///home/krisrh/nt036_research/src/nt036_8sq_center.cpp) (695,3 s, $< 50$ Mo) |
| **Centre non carré 7-sq (`7.VII` + `7.VIII`)** | **$E \le 10^{10}$** | 180,7 M visités / 9,66 M passés QR | **0** | [nt036_8sq_center.cpp](file:///home/krisrh/nt036_research/src/nt036_8sq_center.cpp) (37,5 s) |
| **Toutes les 6 orbites 7-sq à centre carré (`7.I`–`7.VI`, Énigme #1 de Boyer)** | **$e \le 10^7$ ($E \le 10^{14}$)** | 482 002 centres / 27,8 M paires | **1 (unique : Bremner $e=425$)** | [nt036_engine_v2.cpp](file:///home/krisrh/nt036_research/src/nt036_engine_v2.cpp) (36,2 s) |
| **Pell $\mathbb{Z}[\sqrt{2}]$ `7.IV` (Bremner) / 8-sq / 9-sq** | **$h \le 10^6, k \le 12$ ($e \le 10^{18}$)** | 76 608 $h$ / 1,460 Md paires Pell | **1 (unique : Bremner $h=527$)** | [nt036_pell_7iv.cpp](file:///home/krisrh/nt036_research/src/nt036_pell_7iv.cpp) (122,2 s) |
| **Pell $\mathbb{Z}[\sqrt{2}]$ `7.III` (zéro racine carrée) / 8-sq / 9-sq** | **$h \le 3 \times 10^6, k \le 14$ ($e \le 10^{18}$)** | 221 421 $h$ / 3,458 Md paires | **0** | [nt036_pell_7iii.cpp](file:///home/krisrh/nt036_research/src/nt036_pell_7iii.cpp) (89,6 s) |
| **Espace rationnel 2D $(t, s)$ `7.IV` (Bremner)** | **$M = 500$ ($e \lesssim 2{,}5 \times 10^{11}, E \lesssim 6 \times 10^{22}$)** | 7,456 Md paires (filtre 8-premiers) | **1 (unique : Bremner)** | [nt036_ts_7iv_fast.cpp](file:///home/krisrh/nt036_research/src/nt036_ts_7iv_fast.cpp) (246,0 s) |
| **Espace rationnel 2D $(t, s)$ `7.V` + `7.VI`** | **$M = 350$ ($e \lesssim 10^{11}$)** | 4,960 Md paires (2,48 Md chacun) | **0** | [nt036_ts_7v_7vi.cpp](file:///home/krisrh/nt036_research/src/nt036_ts_7v_7vi.cpp) (167,4 s) |

---

## 4. Frontières ouvertes & pistes suivantes

1. **Clôture totale de $\omega(e) = 2$ (tous exposants $a, b \ge 2$)** : les cas $(a, b)$ à $a + b \le 7$ sont tous prouvés impossibles et 95 % des couples $(a, b)$ jusqu'à l'infini sont frappés par le Théorème 17 ; la borne directe certifiée atteint **$e \le 10^{18}$ ($E \le 10^{36}$)**. Une preuve uniforme pour tous $(a, b) \ge 2$ passerait par une borne de hauteur ou une étude de genre/Faltings sur les courbes modulaires de congruence associées à l'intersection de deux courbes $(u, v)$ dans $\mathbb{P}^1 \times \mathbb{P}^1$.
2. **Clôture des 6 orbites restantes de $e = p q r$** : déjà éliminées à $> 99{,}99999970\,\%$ par les seuls 11 premiers $\le 43$ (et densité 0 exacte par Théorème 15). Les 6 orbites résiduelles (Orbites 3, 4, 5, 6, 7, 9) sont des courbes algébriques dans $(u, v)$ ; une analyse de genre / revêtement de Chabauty sur ces 6 courbes explicites est la voie théorique la plus prometteuse pour éliminer complètement $e = pqr$ sans exception.
3. **Chasse à l'Énigme #1 de Boyer (second 7-carrés) et aux 8-carrés** : nos moteurs $(t, s)$ et Pell $\mathbb{Z}[\sqrt{2}]$ explorent déjà des centres jusqu'à $e \sim 10^{18}$ ($E \sim 10^{36}$) ; une recherche de points rationnels de grande hauteur sur les fibres elliptiques de Bremner (via `PARI/GP` ou `SageMath` si installés ultérieurement) complèterait idéalement l'exploration algorithmique.

---

## 5. Reproduction en une commande

```bash
python3 /home/krisrh/nt036_research/run_full_audit.py
```
