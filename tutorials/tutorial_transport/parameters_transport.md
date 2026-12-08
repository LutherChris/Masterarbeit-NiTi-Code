
Main parameters for activating the code blocks are `highlighted`.

> Note on type hints (list): In function signatures and descriptions, (list) is historically used as a general label for various container like or table like data. Depending on the function, this may be a list, nested lists, tuple, np.ndarray, or pandas.DataFrame. Please follow the examples and default values in the code.

# Interpolation via BoltzTrap2

| Parameter | Data Type | Description | Example |
| --- | --- | --- | --- |
| `calc` | (bool) | Activates the calculations by BoltzTrap2 <br> - optional; default: False | True |
| m_values | (list) | List of m input parameters<br>m = interpolation density of the k-point grid <br> - required if calc=True | [10, 20, 30, 40, 50, 60, 70, 80] |
| T_list | (list) | List of temperature values <br> - allways required | np.arange(10, 430, 10) |
| bins_values | (list) | List with the number of bins used to determine the density of states (DOS)<br>Bins = subdivision of the DOS into equal-sized sections - the bins <br> - required if calc=True| [3000] |
| fermipm | (float),(None) | Selects bands for interpolation near the Fermi level<br>- fermipm selects the bands within the interval $\pm$ (fermipm) around the Fermi level, but does not clip them to a specific energy range <br> - optional; default: None <br> - if None: fermipm = 15 * units.BOLTZMANN * temp.max() | None |
| erange | (float),(None) | Energy range for the density of states (DOS)<br>- only the interval of bands $\pm$ (erange) is used for calculating the density of states<br> - optional; default: None <br> - if None: erange = 15 * units.BOLTZMANN * temp.max() | None |
| margin | (float),(None) | margin clips the edges of the energy range for the DOS by the value of margin<br>- serves as the domain of definition for the chemical potentials (mur)<br>- the margin value must therefore always be smaller than erange, otherwise mur will be empty<br>- margin should not be 0, as calculation errors occur at the edge<br> - optional; default: None <br> - if None:  margin = 10 * units.BOLTZMANN * temp.max() | None |


# Plots of Transport Properties

| Parameter | Data Type | Description | Example |
| --- | --- | --- | --- |
| `plot` | (bool) | Activates plotting of the transport properties <br> - optional; default: False | True |
| bins | (list) | List of bins for the plots <br> - required if plot=True | 3000 |
| Y_name | (str) | Quantity for the Y-axis:<br>"cv", "seebeck", "kappa", "sigma", "hall" <br> - required if plot=True | "seebeck" |
| X_name | (str) | Quantity for the X-axis:<br>"mu", "T", "m" <br> - required if plot=True | "mu" |
| xlim_values | (float,float),(None) | Restricts the plots to a specific range on the X-axis<br>None: no restriction <br> - optional; default: None | None |
| ylim_values | (float,float),(None) | Restricts the plots to a specific range on the Y-axis<br>None: no restriction <br> - optional; default: None | None |

## If X_name == "mu" or "T":

| Parameter | Data Type | Description | Example |
| --- | --- | --- | --- |
| plot_m_list | (list) | List of m-values for the plots <br> - required if plot=True | m_value |
| plot_T_list | (list),(None) | If X_name=mu: List of T-curves to be plotted<br>None: room temperature <br> - optional; default: None, required in plot with T  | None |
| plot_mu_list | (list),(None) | If X_name=T: List of mu-curves to be plotted<br>None: Fermi energy <br> - optional; default: None, required in plots with mu | None |
| trace | (bool) | Should the trace of the tensor be plotted?<br>False: xx-direction for 2D quantities, xyz-direction for the Hall coefficient <br> - optional; default: None | False |

## If X_name == "m":

| Parameter | Data Type, Default Value | Description | Example |
| --- | --- | --- | --- |
| plot_m_list | (list) | X-axis of the plot <br> - required if plot=True | m_values |
| plot_T | (float),(None) | T-curve to be plotted<br>None: room temperature <br> - optional; default: None, required in plot with T | 400 |
| plot_mu | (float),(None) | mu-curve to be plotted<br>None: Fermi energy <br> - optional; default: None, required in plot with mu | None |

## Heat Capacity/Temperature vs. Temperature

| Parameter | Data Type, Default Value | Description | Example |
| --- | --- | --- | --- |
| cv_perT_vs_T | (bool) | Special plot: Heat capacity/Temperature vs. Temperature <br> - optional; default: False (if plot=True) | False |
| plot_m | (int) | m-values of the curve <br> - required if cv_perT_vs_T=True   | 80 |


