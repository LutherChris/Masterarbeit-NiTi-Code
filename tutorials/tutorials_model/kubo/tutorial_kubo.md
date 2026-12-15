# General information about configuration files with "kubo"

The purpose of this submodule `kubo` is to sum up the contributions of different k-grids `(P)` to obtain the macroscopic conductivity, calculate derived optical quantities, and plot the results.

The configuration file is `src/model/example_model_kubo.py`.

## Calculation

```
# (the settings need to be completed)
p1=
n1=
datlabel1=
# -------------------
p2=
n2=
datlabel2=
# -------------------
p3=
n3=
datlabel3=
# -------------------
p_list = [p1, p2, p3]
n_list = [n1, n2, n3]
datlabel_list = [datlabel1, datlabel2, datlabel3]
```

* We assume that the macroscopic conductivity tensors were calculated in three different grids within the Bruilloin zone using the `calc` submodule $(P_1, P_2, P_3)$.
  The results for each grid are saved as `df_sigma` in their folder `main_directory/prefix_out/suffix/modeltype/`.
* To locate these files, the configuration parameters `p`, `n` and `datlabel` that define the folder locations are set at the beginning of the `kubo` configuration file. 
* If the parameter `modeltype` was used to define the name of a suffix folder, these must be added in the same way. (This parameter was optional and its default is `out-data`.)
* The settings are then summarized as lists.

```
epsilon_r=0
```
* The parameter `epsilon_r` defines $\epsilon_r$ and is used to calculate macroscopic quantities that follow from the conductivity. The quantities are:
  * Complex refractive index $\tilde{n}$
  * Reflectance coefficient $\alpha$
  * Penetration depth $\delta = 1/ \alpha$
  * Reflectivity $R$
  * Absorption, assuming that no transmission takes place $A$

$$
\tilde{n}= \sqrt{\epsilon_{r} + \frac{i \sigma}{\omega\epsilon_{0}}}
$$
$$
\alpha = \frac{2\omega \xi}{c}= \frac{Re[\sigma]}{c\epsilon_{0}\cdot Re[n]}
$$
$$
\delta = \frac{1}{\alpha}
$$
$$
R = \left| \frac{1-\tilde{n}}{1+\tilde{n}} \right|^{2}
$$
$$
A = 1-R
$$

> Source: \
> Gerd Czycholl. Theoretische Festkörperphysik Band 2. Springer Spektrum Berlin, Heidelberg, 2017. isbn: 978-3-662-53701-5. doi: https://doi.org/10.1007/978-3-662-53701-5.

* These formulas are not applied to the conductivity tensor itself, but to its trace divided by 3 (isotropic average):

$$
\sigma^{(\text{TR})} := \frac{\sigma_{xx}+\sigma_{yy}+\sigma_{zz}}{3}
$$

```
calc_kubo_macro = True
drude_weight = None
calc_with_summed_sigma_tensor = False
```
* If the main parameter `calc_kubo_macro` is `True`, the following steps are performed:
* (1.) The data frames of the grids $(P_1, P_2, P_3)$ are loaded. A consistency check is then performed to verify that the columns of the combinations of `omega_list`, `eta_list`, and `t_list` are identical. Finally, the contributions to the conductivity are summed column by column.
* (2.) Depending on the parameter `calc_with_summed_sigma_tensor`, the isotropic average (trace divided by 3) is obtained in one of two ways:
  * If `calc_with_summed_sigma_tensor=True`: The full $(3 \times 3)$ conductivity tensors are summed over all grids first, and the trace is calculated afterwards. 
    If local grids use a multiplicity factor $\lambda > 1$ to represent symmetry-equivalent regions of the Brillouin zone, summing the unrotated tensors directly does not apply the corresponding symmetry operations.
  * If `calc_with_summed_sigma_tensor=False` (recommended for cubic systems): The pre-calculated isotropic averages $\sigma^{(P),\text{inter},(\text{TR})}$ and $\sigma^{(P),\text{intra},(\text{TR})}$ from each grid are summed directly without reconstructing the full $(3 \times 3)$ tensors.

For each combination of `omega_list`, `eta_list`, and `t_list`, the isotropic average is calculated:

If `calc_with_summed_sigma_tensor=True`:

$$
\sigma^{(\text{inter}), (TR)} = \frac{\sigma_{xx}^{(\text{inter})}+ \sigma_{yy}^{(\text{inter})} + \sigma_{zz}^{(\text{inter})}}{3}
\quad \text{with} \quad
\sigma_{\alpha\beta}^{(\text{inter})}
= \sum_{P \in \{P_{1},P_{2}, P_{3}\}} \sigma_{\alpha \beta}^{(P),\text{inter}}
$$

$$
\sigma^{(\text{intra}), (TR)} = \frac{\sigma_{xx}^{(\text{intra})}+ \sigma_{yy}^{(\text{intra})} + \sigma_{zz}^{(\text{intra})}}{3}
\quad \text{with} \quad
\sigma_{\alpha\beta}^{(\text{intra})}
= \sum_{P \in \{P_{1},P_{2}, P_{3}\}} \sigma_{\alpha \beta}^{(P),\text{intra}}
$$

if `calc_with_summed_sigma_tensor=False`:

$$
\sigma^{(\text{inter}), (TR)}
= \sum_{P \in \{P_{1},P_{2}, P_{3}\}} \frac{\sigma_{xx}^{(\text{inter}), (P)}+ \sigma_{yy}^{(\text{inter}), (P)} + \sigma_{zz}^{(\text{inter}), (P)}}{3}
$$

$$
\sigma^{(\text{intra}), (TR)}
= \sum_{P \in \{P_{1},P_{2}, P_{3}\}} \frac{\sigma_{xx}^{(\text{intra}), (P)}+ \sigma_{yy}^{(\text{intra}), (P)} + \sigma_{zz}^{(\text{intra}), (P)}}{3}
$$

* (3.) Then the total macroscopic conductivity is calculated. The following should be noted:
  * The summed intraband and interband contributions yield the total macroscopic conductivity only if the combined local k-grids cover the entire Brillouin zone without double-counting.
  * If local meshes are placed exclusively around band-crossing points, the intraband contribution is incomplete because it originates from the entire Fermi surface across the whole Brillouin zone. Conversely, the total interband contribution (particularly in the low-frequency regime) can be well approximated using local meshes restricted to the vicinity of these band crossings. These local meshes must be sufficiently dense to accurately capture the interband conductivity contributions, which may require a convergence test.
  * To resolve the issue of missing intraband contributions, they can be calculated analytically using the `drude_weight` parameter, which defines the Drude term `D`.

$$
\sigma^{(\text{grid}), (TR)} := \sigma^{(\text{inter}), (TR)} + \sigma^{(\text{intra}), (TR)}
$$

If `drude_weight`  is not None:

$$
\sigma^{(\text{drude}), (TR)} := \sigma^{(\text{inter}), (TR)} + \frac{D}{\eta - i \omega}
$$

* (4.) After calculating the macroscopic conductivity, the percentage share of the interband conductivity is computed for both cases as follows:

$$
\sigma^{(\text{perc}), (\text{grid}), (TR)} := 100 \cdot \frac{Re[\sigma^{(\text{inter}), (TR)}]}{Re[\sigma^{(\text{grid}), (TR)}]}
$$

If `drude_weight`  is not None:

$$
\sigma^{(\text{perc}), (\text{drude}), (TR)} := 100 \cdot \frac{Re[\sigma^{(\text{inter}), (TR)}]}{Re[\sigma^{(\text{drude}), (TR)}]}
$$

* (5.) Subsequently, the macroscopic optical quantities derived from the conductivity:  $\tilde{n}$, $\alpha$, $\delta$, $R$ und $A$ are calculated for both cases.

* (6.) Finally, the results are saved as CSV files in the directory `main_directory/prefix_out/`.
	* `df_optics_grid` for the calculations performed exclusively on the k-grids
	* `df_optics_drude` for the calculations including the analytical intraband contribution

## Plots

```
plot_kubo_macro = True
plot_optics_drude = True

kubo_2d = False
kubo_3d = False

axis1 = "eta"
axis2 = "omega"
fixed_axis = "T"; fixed_value = 10
z_axis = "A"; max_z = None
```
* After the calculation, the results can be plotted with respect to `omega_list`, `eta_list`, and `t_list`.  To enable this, the parameter `plot_kubo_macro` must be set to `True`.
* If the parameter `plot_optics_drude` is set to `True`, the data from the CSV file `df_optics_drude` is used for the plot. Otherwise, if `plot_optics_drude` is `False`, the data from `df_optics_grid` is used.
* The parameters `kubo_2d` and `kubo_3d` enable different plot types (2D or 3D).
* The plot axes are defined by the remaining parameters, where `axis1` specifies the x-axis of the plot.
	* In the case of 2D plots, `z_axis` defines the y-axis, while `fixed_axis` specifies the parameter held constant at `fixed_value`.
	* In the case of 3D plots, `z_axis` defines the z-axis, and `axis2` defines the y-axis.
	* The parameter `max_z` allows filtering the data to values smaller than this threshold.

---

* An overview with all parameters can be found in `parameters_kubo.md`