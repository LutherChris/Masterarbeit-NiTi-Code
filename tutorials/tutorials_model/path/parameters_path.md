The following explains all the parameters of the submodule `path`.
Main parameters for activating code blocks are `highlighted`.

> Note on type hints (list): In function signatures and descriptions, (list) is historically used as a general label for various container like or table like data. Depending on the function, this may be a list, nested lists, tuple, np.ndarray, or pandas.DataFrame. Please follow the examples and default values in the code.

# Fixed Initial Parameters

| Parameter | Data Type | Description | Example |
| --- | --- | --- | --- |
| point | (str) | Point in the BZ, e.g., "punkt1"<br>- determines which functions are loaded for filtering and fitting <br> - allways required | "punkt1" |
| bandnumbers | (list) | Selection of bands for reading the QE XML file <br> - required if calc_dft=True | (14, 15) |
| modeltype | (str) | Folder of the first DataFrame for the iteration <br> - allways required | "out-Dateien" |
| model_energy | (str) | Energy axis by which the DataFrame is filtered <br> - allways required | "diff" |
| k0 | (list) | -  offset vector for the grid at the coordinate origin <br> - allways required | (0.343927, 0.11924648, 0.11924648) |
| p | (float),(list) | Grid length array or float of the first DataFrame <br> - allways required | 0.015 |
| n | (int),(list) | Number-of-data-points array or float of the first DataFrame <br> - allways required | 11 |
| datlabel | (str) | datlabel of the first DataFrame <br> - allways required | "punkt1_000" |
| coord_system | (str) | Coordinate system in which the fit is performed <br> - allways required | "xyz" |
| model_axis | (str) | Axis along which the path is parameterized<br>- Point 1: "x"<br>- Point 2: "t" <br> - allways required | "x" |

# Iteration Parameters

## Calculation of the First Path

| Parameter | Data Type | Description | Example |
| --- | --- | --- | --- |
| x_order_0 | (int) | Order in x-direction of the path model; Example Point 1: 0 <br> - allways required | None |
| y_order_0 | (int) | Order in y-direction of the path model; Example Point 1: 4 <br> - allways required | 4 |
| z_order_0 | (int) | Order in z-direction of the path model; Example Point 1: 4 <br> - allways required | 4 |
| no_a0_0 | (bool) | Should the 0th order be omitted in the polynomial models? <br> - allways required | True |
| filter_intersection_0 | (bool) | Should the region near the (111)-direction at Point 2 be removed? <br> - optional; default: False  | False |
| filter_tol_0 | (float) | Numerical tolerance for comparison in (111)-direction <br> - optional; default: 1e-6 | 1e-6 |
| cut_energy_0 | (float) | Filters energies to be smaller than cut_energy <br> - optional; default: None | 1e-3 |
| plot_nk_model_0 | (int) | Number of data points for plotting the path <br> - allways required | 1000 |
| plot_path_0 | (bool) | Should the calculated path be plotted? <br> - allways required | False |
| calc_path_0 | (bool) | Activates the calculation of the path via fitting <br> - allways required | False |

## Calculation of the New Grid

| Parameter | Data Type | Description | Example |
| --- | --- | --- | --- |
| delta | (float) | Defines grid boundaries of the new grid along the path<br>Example Point 1: grid boundaries in y and z directions (symmetric) <br> - allways required | 0.00005 |
| n_grid | (list) | Number of data points in (x,y,z) direction <br> - allways required | (50, 10, 10) |
| path_step | (int) | Iteration step number; new datlabel names are generated via path_step <br> - optional; default: 0 | 2 |
| alpha | (float) | Transparency of grid points from the DataFrame in the plot <br> - optional; default: 0.1 | 0.05 |
| plot_grid | (bool) | Should the new grid be plotted? <br> - allways required | False |
| path_grid | (bool) | Activates definition of the new grid <br> - allways required | False |
| calc_dft | (bool) | Activates calculation of the new grid via QE and saves new DF <br> - allways required | False |
| load_new_csv | (bool) | load_new_csv: (bool) <br> - allways required | False |

## Calculation of the New Path

- Parameters analogous to the first path, but with _1 instead of _0

| Parameter | Data Type | Description | Example |
| --- | --- | --- | --- |
| x_order_1 | (int) | Order in x-direction of the path model; Example Point 1: 0 <br> - allways required | None |
| y_order_1 | (int) | Order in y-direction of the path model; Example Point 1: 4 <br> - allways required | 4 |
| z_order_1 | (int) | Order in z-direction of the path model; Example Point 1: 4 <br> - allways required | 4 |
| no_a0_1 | (bool) | Should the 0th order be omitted in the polynomial models? <br> - allways required | True |
| filter_intersection_1 | (bool) | Should the region near the (111)-direction at Point 2 be removed? <br> - optional;  default: False | False |
| filter_tol_1 | (float) | Numerical tolerance for comparison in (111)-direction <br> - optional; default: 1e-6 | 1e-6 |
| cut_energy_1 | (float) | Filters energies to be smaller than cut_energy <br> - optional; default: None | 1e-3 |
| plot_nk_model_1 | (int) | Number of data points for plotting the path <br> - allways required | 1000 |
| plot_path_1 | (bool) | Should the calculated path be plotted? <br> - allways required | False |
| calc_path_1 | (bool) | Activates the calculation of the path via fitting <br> - allways required | False |

# Additional Plots

- The plots always use the last active DataFrame

| Parameter | Data Type | Description | Example |
| --- | --- | --- | --- |
| plot_titel | (str) | Title for the plots <br> - optional; default: "" | "Differenz der Bänder" |

## 4D Plots

| Parameter | Data Type | Description | Example |
| --- | --- | --- | --- |
| `plot_data` | (bool) | Activates the plot <br> - optional; default: False | False |
| black_plot | (bool) | All points are colored black <br> - optional; default: False | False |
| plot_thz_cut_diff | (bool) | Activates filtering of the DataFrame by plot_cut_value <br> - optional; default: False | False |
| plot_cut_value | (float) | Filters the DataFrame: energy axis < plot_cut_value <br> - required if plot_data=True and plot_thz_cut_diff=True  | 0.005 |
| energy_4D | (str) | Sets the energy axis of the plot (also filtered by this) <br> - allways required | "diff" |

## Plotting Both Paths Simultaneously

| Parameter | Data Type | Description | Example |
| --- | --- | --- | --- |
| `plot_path_both` | (bool) | Plots old and new path simultaneously <br> - optional; default: False | False |

## Energy in THz-Active Region

| Parameter | Data Type | Description | Example |
| --- | --- | --- | --- |
| cut_value_diff | (float) | Energy in eV to which the band difference is trimmed <br> - required if final_analysis_point1=True or final_analysis_point2=True | 0.01241 |
| cut_value_bands | (float) | Energy in eV to which the bands are trimmed <br> - required if final_analysis_point1=True or final_analysis_point2=True | 0.05 |
| `final_analysis_point2` | (bool) | Activates analysis at Point 2 <br> - optional; default: False | False |
| plot_analysis_point2 | (bool) | Plot of intervals along the path <br> - required if final_analysis_point2=True | False |
| `calc_point_2A_2B` | (bool) | Activates calculation of intersection points of 2A and 2B <br> - optional; default: False | False |
| plot_2A_2B | (bool) | Plot of 3D space curves 2A and 2B <br> - required if calc_point_2A_2B=True | False |
| `final_analysis_point1` | (bool) | Activates analysis at Point 1 <br> - optional; default: False | False |
| plot_analysis_point1 | (bool) | Plot of intervals along the path <br> - required if final_analysis_point1=True | False |