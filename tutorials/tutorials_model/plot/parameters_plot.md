The following explains all the parameters of the submodule `plot`.
Main parameters for activating code blocks are `highlighted`.

> Note on type hints (list): In function signatures and descriptions, (list) is historically used as a general label for various container like or table like data. Depending on the function, this may be a list, nested lists, tuple, np.ndarray, or pandas.DataFrame. Please follow the examples and default values in the code.

# Values from e.g. "calc" for loading the DataFrames

| Parameter | Data Type | Description | Example |
| --- | --- | --- | --- |
| p | (float),(list) | Grid length array or float of the grid <br> - allways required | (0.008, 0.024, 0) |
| n | (int),(list) | Number of data points array or float of the grid <br> - allways required | (8,25,31) |
| grid_type | (str) | Defines the shape of the grid <br> - required if plot_3dplots=True | "path" |
| datlabel | (str) | Label in filename (for folders and files) <br> - allways required | "punkt1_path_000_center" |
| a_coeffs | (list), None | Coefficients of the space curve <br> - optional; default: None (but required if plot_2Dplot=True in some model plots) | None |
| b_coeffs | (list), None | Coefficients of the space curve <br> - optional; default: None (but required if plot_2Dplot=True in some model plots) | None |
| modeltype_path | (str) | Path model for coordinate transformation {t,vN,vB} --> {t,rho,phi}, if `coord_system="tNB"` <br> - optional; default: None (but required if plot_2Dplot=True in some model plots) | "path_point3" |

# Basic Configuration

## Model and Symmetry

| Parameter | Data Type | Description | Example |
| --- | --- | --- | --- |
| coord_system | (str) | Defines the coordinate system used for plotting<br>"kxyz": Original coordinate system<br>"xyz": Coordinate system at the center<br>"xyz_scaled": Scaled coordinate system at the center to [-1,1]<br>"path": Coordinate system along the path r(t)<br>"tNB": Coordinate system of shifted paths r(t) <br> - allways required | "xyz" |
| modeltype | (str) | Defines the model type (for file folder) <br> - optional; default: "out-data"; (required in model plots) | "model_path_abs_4" |
| symmetry | (int),(None) | Symmetry of the data from the model fit <br> - optional; default: 1 | 1 |
| no_a0 | (bool) | Was the first coefficient omitted in the model fit? <br> - optional; default: False | False |

## Orders

| Parameter | Data Type | Description | Example |
| --- | --- | --- | --- |
| p_order | (int) | p-order of the model <br> - optional; default: 0 (required in some modelbplots) | 2 |
| f_order | (int) | f-order of the model <br> - optional; default: 0 (required in some model plots) | 17 |
| l_order | (int) | l-order of the model <br> - optional; default: 0 (required in some model plots) | 20 |
| k_order | (int) | k-order of the model <br> - optional; default: 0 (required in some model plots) | 3 |
| p1_order | (int) | p1-order of the model <br> - optional; default: 0 (required in some model plots) | 0 |
| p2_order | (int) | p2-order of the model <br> - optional; default: 0 (required in some model plots) | 0 |
| p3_order | (int) | p3-order of the model <br> - optional; default: 0 (required in some model plots) | 0 |

# Trimming of the Energy DataFrame

| Parameter | Data Type | Description | Example |
| --- | --- | --- | --- |
| `thz_cut_diff` | (bool) | Filters band difference according to criterion < cut_value_diff <br> -optional; default: False | True |
| `thz_cut_band0` | (bool) | Filters lower band according to criterion > - cut_value_bands <br> -optional; default: False | True |
| `thz_cut_band1` | (bool) | Filters upper band according to criterion < cut_value_bands <br> -optional; default: False | True |
| cut_value_diff | (float) | For the band difference in eV <br> - required if thz_cut_diff=True | 0.009 |
| cut_value_bands | (float) | For the bands in eV <br> - required if thz_cut_band0=True or thz_cut_band1=True | 0.05 |

| Parameter | Data Type | Description | Example |
| --- | --- | --- | --- |
| `filter_df` | (bool) | Activates filtering of a specific axis <br> -optional; default: False | True |
| filter_col | (str) | Defines the axis by which the filter is applied <br> - required if filter_df=True | "sigma_trace_abs" |
| filter_values | (list) | ​​defines a list of target values <br> - optional; default: None | None |
| filter_atol | (float) | Tolerance of the comparison <br> - optional; default: 1e-8 | 1e-8 |
| filter_min | (float), (None) | minimum value of a closed interval <br> - optional; default: None | 1e-6 |
| filter_max | (float), (None) | maximum value of a closed interval <br> - optional; default: None | 1 |

# Plot Configuration

## Energy Axis for All Plots

| Parameter | Data Type | Description | Example |
| --- | --- | --- | --- |
| plot_energy_axis | (str) | Energy axis for all plots <br> - allways required | "diff" |

# 2D Slider Plots

| Parameter | Data Type | Description | Example |
| --- | --- | --- | --- |
| `plot_2Dplots` | (bool) | Activates plot of 2D slider plots <br> - optional; default: False | False |
| plot_model | (bool) | Should model data points be plotted? <br> - optional; default: False | True |
| axis_2D | (str) | x-axis in 2D slider plot <br> - required if plot_2Dplots=True | "phi" |
| nk_model | (int) | Number of model points in 2D slider plot <br> - required if plot_2Dplots=True | 1000 |
| error | (bool) | Target axis in 2D slider plot are errors <br> - optional; default: False | False |

# 3D Slider Plots

| Parameter | Data Type | Description | Example |
| --- | --- | --- | --- |
| `plot_3Dplot` | (bool) | Activates plot of 3D surface plots <br> - optional; default: False | False |
| axis_3D | (str) | Axis of the slider (perpendicular to plotted plane) <br> - required if plot_3Dplot=True | "x" |

# 4D Plots

| Parameter | Data Type | Description | Example |
| --- | --- | --- | --- |
| `plot_4Dplots` | (bool) | Activates 4D plots <br> - optional; default: False | False |
| black_plot | (bool) | Colorbar becomes completely black <br> - optional; default: False | False |
| plot_cube | (bool) | Plots the cube edges as lines <br> - optional; default: False | False |
| plot_titel | (str) | Title of the 4D plot <br> - optional; default: "" | "" |

# Plot of Gradients and Curvature

| Parameter | Data Type | Description | Example |
| --- | --- | --- | --- |
| `plot_gradient` | (bool) | Activates plot of gradients <br> - optional; default: False | False |
| `plot_curv` | (bool) | Activates plot of curvature vectors <br> - optional; default: False | False |
| step | (int) | Density of gradient and curvature vectors <br> - required if plot_gradient=True or plot_curv=True | 5 |

# 2D Error Plots

| Parameter | Data Type | Description | Example |
| --- | --- | --- | --- |
| `plot_errors_2D` | (bool) | Activates error plot for different model orders <br> - optional; default: False | False |
| axis1 | (str) | Order axis in plot; Example: "p_order" <br> - required if plot_errors_2D=True | "len_diff" |
| max_error_2D | (float),(None) | Pre-filters DataFrame according to error_energy < max_error <br> - optional; default: None | None |
| thz_range | (bool) | Plot errors in THz-active region <br> - required if plot_errors_2D=True | True |

# 3D Wireframe Error Plots

| Parameter | Data Type | Description | Example |
| --- | --- | --- | --- |
| `plot_errors_3D` | (bool) | Activates 3D wireframe error plot for model orders <br> - optional; default: False | False |
| axis1_3D | (str) | First order axis in plot; Example: "p_order" <br> - required if plot_errors_3D=True | "p_order" |
| axis2_3D | (str) | Second order axis in plot; Example: "l_order" <br> - required if plot_errors_3D=True | "k_order" |
| max_error_3D | (float),(None) | Pre-filters DataFrame according to error_energy < max_error <br> - optional; default: None | None |
| thz_range_3D | (bool) | Plot errors in THz-active region <br> - required if plot_errors_3D=True | True |