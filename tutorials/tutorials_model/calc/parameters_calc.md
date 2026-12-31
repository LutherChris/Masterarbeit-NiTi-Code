
The following explains all the parameters of the submodule `calc`.
Main parameters for activating code blocks are `highlighted`.

> Note on type hints (list): In function signatures and descriptions, (list) is historically used as a general label for various container like or table like data. Depending on the function, this may be a list, nested lists, tuple, np.ndarray, or pandas.DataFrame. Please follow the examples and default values in the code.

# Fundamental coordinate systems in the code:

* All the grids are located in reciprocal space!

| Variable | Coordinates | Description |
| --- | --- | --- |
| k_grid_center | $\{x,y,z\}$ | Grid centered at origin, regardless of grid type |
| k_grid | $\{k_x,k_y,k_z\}$ | Grid for Quantum Espresso |
| k_grid_rot | $\{k_x',k_y',k_z'\}$ | Rotated grid for Quantum Espresso |
| t_grid | $\{t,\rho,\phi\}$ | Grid for polar coordinates along the path |
| v_grid | $\{t,v_N,v_B\}$ | Grid with shifted paths in $N$ and $B$ direction<br>$v_N = \text{component of the normal vector}$<br>$v_B = \text{component of the binormal vector}$ |

# Fixed parameters

## From THz study

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| u | (list) | Unit vector of the central line through origin around which rotation occurs <br> - optional: default: None | (1, 0, 0); u / np.linalg.norm(u) |
| a | (list) | Unit vector for initial path orthogonal to u <br> - optional: default: None | (0, 1, 0); a / np.linalg.norm(a) |
| v | (list) | Shift vector for initial path <br> - optional: default: None | (0, 0, 0) |
| R | (float) | Radius for unit vector u <br> - optional: default: None | 0.343927 |
| r | (float) | Radius for unit vector a <br> - optional: default: None | 0.2 |
| phi_steps | (int) | Number of intermediate paths between $0^\circ$ and $180^\circ$ <br> - optional: default: None | 20 |
| bandnumbers | (list) | Selection of bands for reading the QE XML file <br> - required if analysis=True or calc_kubu=True <br>- Note: counting starts at 0| (14, 15) |

## From path determination

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| coord_basis_path_transformation | (str) | Coordinate system used during path determination<br>"xyz" or "xyz_scaled" <br> - required for path transformations | "xyz" |
| a_coeffs | (list) | $a$-coefficients of $r(t)$ <br> - required for path definitions or path models | [-0.7410615827179478, 1.840838706272784, -11.842134854139516, 7.412966199122343] |
| b_coeffs | (list) | $b$-coefficients of $r(t)$ <br> -  required for path definitions or path models | [-0.7415216975597553, 1.7940027615351415, -8.71052528076767, 287.3393435525252] |
| modeltype_path | (str) | Path model<br>"path_point1": Path for Point 1<br>"path_point2A": Path for Point 2A<br>"path_point2B": Path for Point 2B<br>"path_point3": Path for Point 3<br>"path_point1_center": Path for Point 1 along the shell center <br> -  required for path definitions| "path_point1" |
| decimals | (float) | Specifies how many decimal places QE vectors are rounded to <br> - optional; default: 12 | 12 |

# Main parameters for block activation

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| `plot_grid` | (bool) | 2. Plotting the grid<br>- Should the grid be plotted? <br> - optional: default: False | False |
| `calc_dft` | (bool) | 3. Band energy calculation via Quantum Espresso<br>- Activates energy DFT calculation via Quantum Espresso (QE) <br> - optional: default: False | False |
| `calc_mme` | (bool) | 4. Momentum matrix element calculation via QE<br>- Activates MME DFT calculation via QE <br> - optional: default: False | False |
| `analysis` | (bool) | 5. DataFrame calculation, analysis, and adjustment<br>- Activates analysis block after DFT calculation <br> - optional: default: False | False |
| `load_csv` | (bool) | 6. Loading pandas DataFrames<br>- Activates loading CSV files after analysis <br> - optional: default: False | False |
| `calc_model` | (bool) | 7. Modeling with loop over all orders <br> - optional: default: False | False |
| `calc_kubo` | (bool) | 8. Calculating parts of the Kubo-Greenwood-Formula <br> - optional: default: False | False |

# Parameters for BLOCK 1: calculation of the grid

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| k0 | (list) | Offset vector for the grid at origin (zero or zero_0) <br> - allways required | zero = (0.343927, 0.11924648, 0.11924648); zero |
| p | (float),(list) | Grid length array or float for the grid <br> - allways required | (0.008, 0.024, 0) |
| n | (int),(list) | Number of data points array or float for the grid <br> - allways required | (8, 25, 31) |
| grid_type | (str) | Defines grid geometry; Examples:<br>"regular" = Cartesian grid<br>"cylindrical" = Cylindrical grid<br>"path" = Polar grid along path<br>"path_grid_semi_regular" = Regular grid formed by path shift<br>"path_grid_2B" = Grid for Point 2A and Point 2B <br> - allways required | "path" |
| datlabel | (str) | Label in file name (for folders and files) <br> - allways required | "punkt1_path_000_center" |

Meaning of parameter p for different grid types:

| Grid type grid_type | Meaning of p | Format |
| --- | --- | --- |
| "regular" | Half edge length of grid in $x$, $y$, and $z$ direction | $[x_{\text{max}}, y_{\text{max}}, z_{\text{max}}]$ |
| "cylindrical" | Edge lengths along radius and half edge length along cylinder axis | $[r_{\text{max}}, 0, z_{\text{max}}]$ |
| "path" | Half edge length in $t$-direction and radius in polar plane | $[t_{\text{max}}, \rho_{\text{max}}, 0]$ |
| "path_grid_semi_regular" | Half edge length in $t$-direction, half edge length in $V_N$ direction, and half edge length in $V_B$ direction | $[t_{\text{max}}, V_{N_{\text{max}}}, V_{B_{\text{max}}}]$ |
| "path_grid_2B" | Half edge length in $t$-direction and radius in polar plane | $[t_{\text{max}}, \rho_{\text{max}}, 0]$ |

Meaning of parameter n for different grid types:

| Grid type grid_type | Meaning of n | Format |
| --- | --- | --- |
| "regular" | Number of data points along half edge length | $[N_x, N_y, N_z]$ |
| "cylindrical" | Number of data points along radius, number of angles, and number of data points along half edge length in cylinder axis direction | $[N_r, N_\phi, N_z]$ |
| "path" | Number of data points along half edge length of $t$-axis, along radius, and number of angles | $[N_t, N_\rho, N_\phi]$ |
| "path_grid_semi_regular" | Number of data points along half edge lengths in $t$, $V_N$, and $V_B$ directions | $[N_t, N_{V_N}, N_{V_B}]$ |
| "path_grid_2B" | Number of data points along half edge length of $t$-axis, along radius, and number of angles | $[N_t, N_\rho, N_\phi]$ |

## Grid rotation

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| `rotation` | (bool) | Activates grid rotation $\{x,y,z\} \to \{k_x',k_y',k_z'\}$ <br> - optional; default: False | False |
| u_axis | (list) | Original principal axis of k-grid <br> - required if rotation=True | (0,0,1) |
| a_axis | (list) | Target axis of new grid <br> - required if rotation=True | (0,1,1) |

## Specifically for grid_type="cylindrical":

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| z_axis | (list) | Principal axis of cylinder <br> - required if grid_type="cylindrical" | None |
| phi_sym | (int) | Number of symmetry sectors <br> - optional; default: 1 | 1 |
| R_dense | (float) | Radius of radial Gaussian density <br> - optional; default: None | None |
| r_sigma | (float) | Width/strength of radial Gaussian density <br> - optional; default: None | None |
| n_phi_min | (int) | Minimum number of $\phi$ points per symmetry sector <br> - optional; default: 2 | 2 |
| base_weight | (float) | Base value for density outside Gaussian <br> - optional; default: 0.25 | 0.25 |

## Specifically for grid_type="path":

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| path_phi_sym | (int) | Number of symmetry sectors, no symmetry: $\{0,1\}$ <br> - optional; default: 1 | 1 |
| path_n_phi_min | (int) | Minimum number of $\phi$ points per symmetry sector <br> - optional; default: None | None |
| non_equidistant | (float) | Shifted angles by non_equidistant * np.sin(np.arange(n_phi)) <br> - optional; default: None | None |
| path_rho_dense | (float) | Radius of radial Gaussian density <br> - optional; default: None | None |
| path_rho_sigma | (float) | Width/strength of radial Gaussian density <br> - optional; default: None | None |
| path_base_weight | (float) | Base value for density outside Gaussian <br> - optional; default: 0.25 | 0.25 |
| path_no_rho0 | (bool) | Points with $\rho=0$ are not defined <br> - optional; default: False | False |

## Specifically for grid_type="path_grid_2B":

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| path_phi_sym | (int) | Number of symmetry sectors, no symmetry: $\{0,1\}$ <br> - optional; default: 1 | 1 |
| path_phi_sigma | (float) | $\phi$-dependent Gaussian compression around Point 2B as a function of $t$ <br> - optional; default: None | 1 |
| path_rho_sigma | (float) | Width/strength of radial Gaussian density around $\rho=0$ (Point 2A) <br> - optional; default: None | None |
| path_rho_sigmaB | (float) | Width/strength of radial Gaussian density around $\rho=0$ (Point 2A) as a function of $t$ <br> - optional; default: None | None |
| path_no_rho0 | (bool) | Points with $\rho=0$ are not defined <br> - optional; default: False | False |

# Basic parameters for BLOCK 5 and BLOCK 7

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| coord_system | (str) | Selects specific coordinate axes from DataFrame for calculations in Analysis and Modeling blocks<br>"kxyz": Original coordinate system - Axes: ("kx", "ky", "kz")<br>"xyz": Center coordinate system - Axes: ("x", "y", "z")<br>"xyz_scaled": Scaled center coordinate system on $[-1,1]$ - Axes: ("x_scaled", "y_scaled", "z_scaled")<br>"path": Coordinate systems along path $r(t)$ - Axes: ("t", "rho", "phi")<br>"tNB": Coordinate system of shifted paths $r(t)$ <br> - allways required | "path" |

Note: If coord_system="path" but grid_type is not a path coordinate system, the axes ("t", "rho", "phi") are calculated numerically via coordinate transformation using the following parameters:

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| bounds | (list) | Interval of $t$ for minimum search <br> - optional; default: (-2,2) | (-2, 2) |
| tol | (float) | Tolerance for non-orthogonality <br> - optional; default: 1e-7 | 1e-7 |
| xatol | (float) | Tolerance in minimum search function <br> - optional; default: 1e-8 | 1e-8 |

# Parameters for BLOCK 5 DataFrame Calculation, Analysis, and Adjustment

## Principal Component Analysis

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| `pca` | (bool) | Activates Principal Component Analysis in analysis block <br> - optional; default: False | False |
| `energy_pca` | (str) | Axis, on which the pca-analysis is performed <br> - required of pca=True | "diff" |

## Removal of zero values from data

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| `no_000` | (bool) | Activates removal of zero values from data<br>if coord_system="xyz": removes $x=y=z=0$ from data before modeling<br>if coord_system="path": removes $\rho=0$ from data before modeling <br> - optional; default: False | False |

## Filtering DataFrame to THz-active region

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| `cut_df_for_fit` | (bool) | Activates filtering of DataFrame to THz-active region <br> - optional; default: False | False |
| cut_value_diff | (float) | THz condition for band difference <br> - required for calculating errors in THz active region or if cut_df_for_fit=True  | 0.009 |
| cut_value_bands | (float) | THz condition for bands <br> - required for calculating errors in THz active region or if cut_df_for_fit=True | 0.05 |
| complete_cut | (bool) | Bands are cropped exactly to THz conditions! <br> - required if cut_df_for_fit=True| True |

## Calculation of intersection point $k_0$

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| `find_intersection` | (bool) | Should intersection $k_0$ be calculated in DataFrame? <br> - optional; default: False | False |
| intersect_point | (str) | Which intersection point is concerned? <br> - required if find_intersection=True | "point_1" |

## Calculation of statistical values for momentum matrix elements

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| `mme_statistics` | (bool) | Activates calculation of statistical values for momentum matrix elements <br> - optional; default: False | False |
| df_key | (str) | Quantity on which the statistical calculation is performed <br> - required if mme_statistics=True | "px_abs2_14-15" |

# Parameters for BLOCK 7 Model Calculation

## Omit 0-th polynomial orders?

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| no_a0 | (bool) | Should 0-th order be omitted in polynomial models? <br> - optional; default: False | False |

## Maximum number of coefficients

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| max_coeffs | (int) | Maximum number of coefficients before aborting model calculations <br> - optional; default: 3000 | 3000 |

## Configuration

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| modeltype | (str) | Specifies model type and suffix folder <br> - optional; default: "out-data" <br> - required if calc_model=True | "model_path_abs_4" |
| symmetry | (int),(None) | Symmetry factor in model functions <br> - optional; default: 1 | 1 |
| energy_model | (str) | Quantity on which the model calculation is performed <br> - required if calc_model=True | "diff" |

## Orders to be calculated

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| p_order_list | (list) | $p$-orders for model calculation loop <br> - optional; default: [0] | [2, 3] |
| f_order_list | (list) | $f$-orders for model calculation loop <br> - optional; default: [0] | [17, 18] |
| l_order_list | (list) | $l$-orders for model calculation loop <br> - optional; default: [0] | [20, 21] |
| k_order_list | (list) | $k$-orders for model calculation loop <br> - optional; default: [0] | [3, 4] |
| p1_order_list | (list) | $p_1$-orders for model calculation loop <br> - optional; default: [0] | [0] |
| p2_order_list | (list) | $p_2$-orders for model calculation loop <br> - optional; default: [0] | [0] |
| p3_order_list | (list) | $p_3$-orders for model calculation loop <br> - optional; default: [0] | [0] |

## Adjustment of the (only!) constant coefficient

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| `a0_correction` | (bool) | Adjustment of the (only!) constant coefficient<br>- Shift of constant order for energy at $(0,0,0)$<br>- Note: Only works if first coefficient is the (only!) constant term  <br> - optional; default: False | False |

## Ridge solver instead of linear regression

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| `ridgeCV` | (bool) | Activates Ridge solver instead of linear regression  <br> - optional; default: False | False |
| ridge_alphas | (list) | List of alphas in Ridge procedure for testing  <br> - optional; default: np.logspace(-6, 2, 9) | np.logspace(-6, 2, 9) |

## Column scaling of data matrix

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| `col_weighting` | (bool) | Activates column scaling of data matrix according to GOLUB & VAN LOAN <br> - optional; default: True | True |

## Saving errors as CSV file

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| `save_errors` | (bool) | Activates saving errors as CSV file <br> - optional; default: False | False |

# Other remarks:

- Grid rotation does not work in angular coordinate systems because rotation is performed using a matrix and the number of data points per axis must remain constant.
- During rotation, gradient and curvature calculations do not work (PCA). NumPy functions require a regular grid.

# parameters for BLOCK 8: Kubo-Greenwood-Formalism

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| `calc_kubo` | (bool) | Calculating parts of the Kubo-Greenwood-Formula for each k-point <br> - optional; default: False | True |
| unit_cell_volume | (float) | Volume of the unit cell in (a.u.)³ <br> - required if calc_kubo=True | 151.5 |
| lambdaP | (int) | Multiplication factor due to symmetry (e.g., point 1 occurs 24 times in the BZ) <br> - required if calc_kubo=True | 24 |
| omega_list | (list) | List of Frequencies in (rad/s) <br> - required if calc_kubo=True  | np.linspace(1.88e12, 18.85e12, 9) |
| eta_list | (list) | List of positive Parameter $\eta$ in Kubo-Greenwood formula in (rad/s) <br> - required if calc_kubo=True | np.linspace(2.42e11, 8.95e12, 6) |
| t_list | (list) | List of temperatures in (K) <br> - required if calc_kubo=True | np.linspace(10, 293, 6) |
| spin_degeneracy | (int) | Spin degeneracy, depending on the DFT calculation <br> - optional; default: 2 | 2


