# Macroscopic conductivity

> Sources:
> * P.B. Allen. Chapter 6 Electron Transport. Bd. 2. Contemporary Concepts of Conden-
sed Matter Science. Elsevier, 2006, S. 165–218. url: https://www.sciencedirect.com/science/article/pii/S1572093406020063
> * Gerd Czycholl. Theoretische Festkörperphysik Band 2. Springer Spektrum Berlin, Heidelberg, 2017. isbn: 978-3-662-53701-5. doi: https://doi.org/10.1007/978-3-662-53701-5.

Initial formula (sources): 

$$
\sigma_{\alpha\beta}(\omega)=\frac{i \hbar}{V}\sum_{mn}
\left( \frac{f_{n} -f_{m}}{E_m-E_n} \right)
\frac{\langle n | j_{\alpha} | m \rangle \langle m | j_{\beta} | n \rangle}{\hbar(\omega+i\eta) + (E_{n}-E_{m})} 
$$

---

* We use the momentum instead of the current density, assumed that the momentum matrix elements contain non-local components.
$$
\frac{e}{m_{e}}\langle n | \hat{P_{\alpha}} | m \rangle = \langle n | \hat{j}_{\alpha} | m \rangle
$$
* We add the sum over all $\vec{k}$ points.
* We distinguish between interband and intraband contributions using L'Hôpital's rule.
* The QE quantities are in atomic units. The conductivity should be in SI units.

These points lead to the following formulas.

The Brillouin zone is divided into different $\vec{k}$-grids $(P)$.
The summed intraband and interband contributions yield the total macroscopic conductivity `if` the combined local $\vec{k}$-grids $(P)$ cover the entire Brillouin zone without double-counting.

$$
\sigma_{\alpha\beta} \approx \sum_{P\in \{P_{1},P_{2}, P_{3}, \dots \}} \sigma^{(P)}_{\alpha\beta} = \sum_{P\in \{P_{1},P_{2}, P_{3}, \dots \}} \left( \sigma_{\alpha \beta}^{(P),\text{inter}, SI} + \sigma_{\alpha \beta}^{(P),\text{intra}, SI} \right)
$$


| Quantity | Description |
| --- | --- |
| $(P)$ | Vicinity of the band crossing (Point 1, Point 2, Point 3, ...) |
| $\sigma_{\alpha\beta}$ | Total macroscopic conductivity tensor in SI units $(C^{2} / (J~s~m))$ |
| $\sigma_{\alpha \beta}^{(P),\text{inter}, SI}$ | Conductivity tensor of the interband contributions from the vicinity of point $(P)$ in SI units |
| $\sigma_{\alpha \beta}^{(P),\text{intra}, SI}$ | Conductivity tensor of the intraband contributions from the vicinity of point $(P)$ in SI units |

For the environments $(P)$, the following applies:


$$
\sigma_{\alpha \beta}^{(P),\text{inter}, SI}=
-\frac{i e^{2}}{V  \hbar a_{0}}
\sum_{\vec{k}\in\Omega^{(P)}} s\cdot w_{\vec{k}}
\sum_{n \neq m}
\left( \frac{f_{n\vec{k}} -f_{m\vec{k}}}{\Delta_{nm}(\vec{k})} \right)
\frac{P^{\alpha}_{nm}(\vec{k}) P^{\beta}_{mn}(\vec{k})}{\frac{\hbar(\omega+i\eta)}{(2R_{y})}+\Delta_{nm}(\vec{k})}
$$
$$
\sigma_{\alpha \beta}^{(P),\text{intra}, SI}=
\frac{i e^{2} (2 R_{y})}{V  \hbar^{2} a_{0}(\omega+i\eta)k_{B}T}
\sum_{\vec{k}\in\Omega^{(P)}} s\cdot w_{\vec{k}}
\sum_{n}
f_{n\vec{k}}\left(1-f_{n\vec{k}}\right)
P^{\alpha}_{nn}(\vec{k}) P^{\beta}_{nn}(\vec{k})
$$
$$
f_{n\vec{k}}=\frac{1}{\exp\left(\frac{(E_{n}(\vec{k})-E_{f})}{k_{B}T}\right)+1}
$$
$$
\Delta_{nm}(\vec{k})=E_n(\vec{k})-E_{m}(\vec{k})
$$
$$
P^{\alpha}_{nm}(\vec{k})=\langle n\vec{k} | \hat{P}_{\alpha}| m\vec{k} \rangle
$$


| Quantity | Description | Value or Unit |
| --- | --- | --- |
| $P^{\alpha}_{nm}(\vec{k})$ | $\alpha$-component of the momentum matrix element between initial state $n$ and final state $m$ at $\vec{k}$ | $[P^{\alpha}_{nm}(\vec{k})] = \text{a.u.}$ |
| $E_n(\vec{k})$ | Energy of the $n$-th band at $\vec{k}$ | $[E_{n}] = \text{Hartree}$ |
| $\Delta_{nm}(\vec{k})$ | Band energy difference between bands $n$ and $m$ at $\vec{k}$ | $[\Delta_{nm}] = \text{Hartree}$ |
| $E_f$ | Fermi energy | $[E_f] = \text{Hartree}$ |
| $f_{n\vec{k}}$ | Fermi–Dirac distribution function | $[f_{n\vec{k}}] = 1$ |
| $w_{\vec{k}}$ | Weights of the $k$-summation | $[w_{\vec{k}}] = 1$ |
| $\Omega^{(P)}$ | Total volume of the band-crossing vicinity  | $[\Omega^{(P)}] = (\text{a.u.})^{-3}$ |
| $s$ | Spin factor for spin degeneracy = 2 | $s = 2$ |
| $e$ | Elementary charge | $e = 1.602176634 \cdot 10^{-19}\,\text{C}$ |
| $R_{y}$ | Rydberg energy | $R_{y} = 2.179872361030 \cdot 10^{-18}\,\text{J}$ |
| $V$ | Unit cell volume | $[V] = (\text{a.u.})^{3}$ |
| $\hbar$ | Reduced Planck constantm| $\hbar \approx 1.0545718176461565 \cdot 10^{-34}\,\text{J}\cdot\text{s}$ |
| $a_{0}$ | Bohr radius | $a_{0} = 5.29177210544 \cdot 10^{-11}\,\text{m}$ |
| $\omega$ | Frequency  | $[\omega] = \frac{\text{rad}}{\text{s}}$ |
| $\eta$  | Scattering rate | $[\eta] = \frac{\text{rad}}{\text{s}}$   |
| $k_B$ | Boltzmann constant | $k_{B} \approx 3.166811563562458 \cdot 10^{-6}\,\frac{\text{Hartree}}{\text{K}}$ |
| $T$ | Temperature | $[T] = \text{K} |

In the data structure, the quantities of Quantum ESPRESSO are represented in atomic units, which gives rise to the special prefactors.


| Quantity in Data Structure | $X_{\text{data}}$ | Conversion Factor $a$<br>$X_{\text{SI}} = a \cdot X_{\text{data}}$ | SI Unit<br>$X_{\text{SI}}$ |
| --- | --- | --- | --- |
| $V$ | $(\text{a.u.})^3$ | $(a_{0})^3$ | $\text{m}^3$ |
| $E_{n}$ | $\text{Hartree}$  | $2 \cdot R_{y} = 4.35974472206 \cdot 10^{-18}\,\text{J}$ | $\text{J}$ |
| $P^{\alpha}_{nm}$ | $\text{a.u.}$ | $\frac{\hbar}{a_{0}}$ | $\frac{\text{kg}\cdot\text{m}}{\text{s}}$ |

## Weights

* Based on the total volume of the Brillouin zone (BZ), the weighting is given as follows:

$$
w_{\vec{k}}=\frac{\lambda^{(P)} \Delta V_{\vec{k}}^{(P)}}{V_{BZ}}
$$

| Quantity | Description  |
| --- | --- |
| $\lambda^{(P)}$ | Multiplicity factor of the vicinity of point $(P)$<br>Due to symmetry, the vicinity of point $(P)$ occurs $\lambda^{(P)}$ times within the entire BZ.m|
| $\Delta V_{\vec{k}}^{(P)}$ | Volume element of point $\vec{k} \in \Omega^{(P)}$ |
| $V_{\text{BZ}}$ | Volume of the BZ |
| $\Omega^{(P)}$ | Total volume of the vicinity $(P)$ |

The following applies:

$$
\sum\limits_{\vec{k} \in \Omega^{(P)}} \Delta V_{\vec{k}}^{(P)}=\Omega^{(P)}
$$
$$
V_{BZ} = \frac{(2\pi)^{3}}{V}
$$
$$
\Delta V_{\vec{k}}^{(P)} = detJ \cdot \Delta \chi_1  \Delta \chi_2 \Delta \chi_3
$$