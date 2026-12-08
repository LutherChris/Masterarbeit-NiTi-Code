# General information about configuration files with "plot"

This section loads the required files from the `"calc"` calculation and enables various plots:
* 2D slider plots
* 3D slider plots
* 4D plots
* 4D plots_mme_in_thz
* Plotting of gradients and curvature
* 2D error plots
* 3D wireframe error plots

## Basic configuration

```
p=(0.009, 0.04, 0)
n=(19,34,60)
datlabel="punkt1"
grid_type="path"
# -----------------------------------
a_coeffs=[-0.7332429642612501, 1.7826111869586354, -8.391775184580466, 99.06024644165981]
b_coeffs=[-0.7332557473726407, 1.7698517082611422, -8.400680635383303, 222.30588634644334]
modeltype_path="path_point1"
modeltype= "model_path_abs_5"
symmetry=1
no_a0 = False
# -----------------------------------
p_order = 5
f_order = 27
l_order = 29
k_order = 5
```

* To activate the plots, some basic configurations from `calc` must be set so that Python can load the CSV files and model coefficients (copy and paste). 
  These include the parameters that define the subfolder `suffix`, as well as the parameters from the last model calculation.
  The orders are not defined as lists in this part of the module.

```
thz_cut_diff=False; thz_cut_band0=False; thz_cut_band1=False
cut_value_diff=0.0124; cut_value_bands=0.05
# ------------------------------------------------------------
filter_df=False
filter_col="sigma_trace_abs"
filter_values=None
filter_min=1e-9; filter_max=None
# ------------------------------------------------------------
coord_system = "path"
plot_energy_axis = "diff"
```

* Next, it is defined whether the data is filtered before plotting.
  Analogous to the calculation, the filtering criterion is defined by the parameters `cut_value_diff` and `cut_value_bands`. 
  Unlike in the calculation, the two filter criteria can be activated individually for each energy:
	* `thz_cut_diff=True` activates $\Delta E < 0.0124eV$
	* `thz_cut_band0=True` activates $E_0 > -0.05eV$
	* `thz_cut_band1=True` activates $E_1 < 0.05eV$
	* If all three parameters are set to `True`, the data is filtered to the THz-active region.

* Then, it is then possible to filter the data with respect to a specific axis.
  The parameter `filter_df` activates this filtering.
  * `filter_col` defines the axis by which the filter is applied. 
  * `filter_values` ​​defines a list of target values. Alternatively, a closed interval can be defined using the parameters `filter_min` and `filter_max`.

* Then, the $\vec{k}$ axes in the plot are defined via the parameter `coord_system`.
  Not all plotting functions can handle all coordinate systems.
  Maybe check the code (`qe_model_plot.py`) or just try it out. In the worst case, an error message will appear.
  The options are:
  * "kxyz": Original coordinate system: {$k_{x}, k_{y}, k_{z}$}
  * "xyz": Coordinate system centered: {$x,y,z$}
  * "xyz_scaled": Coordinate system centered and scaled to [-1,1]: {$x_{scaled},y_{scaled},z_{scaled}$}
  * "path": Coordinate system along the path r(t): {$t, \rho, \phi$}
  * "tNB": Coordinate system of shifted paths r(t): {$t, v_{N}, v_{B}$}
* The energy axis (or MME-axis) of the plots is determined by the parameter `plot_energy_axis`.
  Again, not all plotting functions work with every setting. 
  Functions that simply plot the QE data can basically plot any column of the CSV file.
  There are functions that evaluate the model at values between the grid points.
  These functions require that the model coefficients were also calculated for this axis.
  Examples are:
	* "band0", "band1", "diff", "band0_model", "error_band0", "diff_model", "error_diff", "px_abs2_14-15", "sigma_pypy_abs", "sigma_mean"

Subsequently, individual plots are activated or deactivated using main parameters.
Some plots have individual options, which are listed together with other parameters in the tabular list:
`parameters_plot.md`