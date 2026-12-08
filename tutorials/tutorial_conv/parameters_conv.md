The following explains all the parameters of the module:
Main parameters for activating the code blocks are `highlighted`.

> Note on type hints (list): In function signatures and descriptions, (list) is historically used as a general label for various container like or table like data. Depending on the function, this may be a list, nested lists, tuple, np.ndarray, or pandas.DataFrame. Please follow the examples and default values in the code.

# general parameters

| Parameter | Data Type | Description | Example  |
| ---| --- | --- | --- |
| diff_value | (float) | Parameter of the convergence criterion in meV <br> - allways required | 2 |

# Convergence with respect to "ecutwfc"

| Parameter | Data Type | Description | Example |
| --- | --- | --- | --- |
| `ecutwfc` | (bool) | Activates convergence with respect to "ecutwfc" <br> - optional; default: False | True |
| cutoff_list | (list) | List of different ecutwfc values <br> - required if ecutwfc=True | np.arange(20,51,1) |

# Convergence with respect to "nk" in "K_POINTS automatic nk nk nk 1 1 1"

| Parameter | Data Type | Description | Example |
| --- | ----| --- | --- |
| `k_points` | (bool) | Activates convergence with respect to "K_POINTS automatic" <br> - optional; default: False | True |
| nk_list_K_POINTS | (list) | List of different nk values <br> - required if k_points=True | np.arange(2, 23, 1) |

# Convergence with respect to "celldm(1)"

| Parameter | Data Type | Description | Example |
| --- | --- | --- | --- |
| `celldm` | (bool) | Activates convergence with respect to "celldm" <br> - optional; default: False | True |
| celldm_list | (list) | List of different celldm values <br> - required if celldm=True | np.arange(5.5626, 5.6627, 0.01) |

# Convergence with respect to smearing

| Parameter | Data Type | Description | Example |
| --- | --- | --- | --- |
| `smearing` | (bool)    | Activates convergence with respect to smearing <br> - optional; default: False | True |
| key_smearing | (str) | Smearing type available: "gauss", "marzari-vanderbilt", "methfessel-paxton" <br> - required if smearing=True | "gauss" |
| degauss_list | (list) | List of different degauss values <br> - required if smearing=True | np.arange(0.01, 0.105, 0.01) |
| nk_list_smearing  | (list) | List of different nk values <br> - required if smearing=True | [18, 19, 20] |

# Plots

| Parameter | Data Type | Description | Example |
| --- | --- | --- | --- |
| `plot` | (bool) | Activates plots <br> - optional; default: False | True |
| key_plot | (str) | Which convergence curve should be plotted? available: "celldm", "ecutwfc", "k_points", "smearing" <br> - required if plot=True | "smearing" |
| nk_list_smearing_plot | (list) | If key_plot="smearing", which nk values should be plotted? <br> - required if plot=True and key_plot="smearing" | [18, 19, 20] |