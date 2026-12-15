The following explains all the parameters of the submodule `kubo`.
Main parameters for activating code blocks are `highlighted`.

> Note on type hints (list): In function signatures and descriptions, (list) is historically used as a general label for various container like or table like data. Depending on the function, this may be a list, nested lists, tuple, np.ndarray, or pandas.DataFrame. Please follow the examples and default values in the code.

# Folder parameters of grids

| Variable | Coordinates | Description | 
| --- | --- | --- |
| p_list | (list) | List of Grid-Parameters defined in the previous `model/calc` calculations <br> - required if calc_kubo_macro=True |
| n_list | (list) | List of Grid-Parameters defined in the previous `model/calc` calculations <br> - required if calc_kubo_macro=True |
| datlabel_list | (list) | List of Labels in file name defined in the previous `model/calc` calculations <br> - required if calc_kubo_macro=True |
| modeltype_list | (list) | List of suffix folder names defined in the previous `model/calc` calculations <br> - optional; default: ["out-data"] * N_points |

# Values for macroscopic quantities

| Variable | Coordinates | Description | Example |
| --- | --- | --- | --- |
| epsilon_r | (float) | Relative permittivity $\epsilon_r$ used to calculate the macroscopic optical quantities ($\tilde{n}$, $\alpha$, $\delta$, $R$, $A$) <br> - required if calc_kubo_macro=True | 0 |

# Parameters for Calculation

| Variable | Coordinates | Description | Example |
| --- | --- | --- | --- |
| `calc_kubo_macro` | (bool) | Enables (`True`) or disables (`False`) the calculation of the total macroscopic conductivity and optical quantities <br> - optional; default: False | True |
| drude_weight | (float) | Defines the Drude term $D$ for the analytical calculation of the intraband contribution (if `None`, only the grid contributions are used) <br> - optional; default: None | None |
| `calc_with_summed_sigma_tensor` | (bool) | If `True`, sums the full $(3 \times 3)$ conductivity tensors over all grids first and computes the trace afterwards; if `False`, sums the pre-calculated isotropic traces ($\text{Tr}(\sigma)/3$) directly (recommended for cubic systems) <br> - optional; default: False | False |

# Parameters for Plots

| Variable | Coordinates | Description | Example |
| --- | --- | --- | --- |
| `plot_kubo_macro` | (bool) | Enables (`True`) or disables (`False`) plotting of the calculated macroscopic results <br> - optional; default: False | True |
| plot_optics_drude | (bool) | Uses `df_optics_drude` for plotting if `True`, or `df_optics_grid` if `False` <br> - required if plot_kubo_macro=True | True |
| kubo_2d | (bool) | Enables (`True`) or disables (`False`) 2D plots <br> - optional; default: False | True |
| kubo_3d | (bool) | Enables (`True`) or disables (`False`) 3D plots <br> - optional; default: False | True |
| axis1 | (str) | Defines the x-axis of the plot (`"omega"`, `"eta"`, or `"T"`) | "eta" <br> - required if plot_kubo_macro=True |
| axis2 | (str) | Defines the y-axis in 3D plots (`"omega"`, `"eta"`, or `"T"`) <br> - required if plot_kubo_macro=True | "omega | 
| fixed_axis | (str) | Defines the parameter held constant at `fixed_value` in 2D plots (`"omega"`, `"eta"`, or `"T"`) <br> - required if plot_kubo_macro=True | "T" |
| fixed_value | (float) | Defines the constant value of `fixed_axis` in 2D plots <br> - required if plot_kubo_macro=True | 10 |
| z_axis | (str) | Defines the y-axis in 2D plots or the z-axis in 3D plots <br> - required if plot_kubo_macro=True | "R" |
| max_z | (float) | Filters the plot data to values smaller than this threshold <br> - required if plot_kubo_macro=True | None |