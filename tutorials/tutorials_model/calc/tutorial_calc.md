# General information about configuration files with "calc"

With this type of file, the following sections can be configured:
* Definition of a grid in the Brillouin zone
* Plotting of this grid
* Calculation of band energies via Quantum ESPRESSO (QE)
* Calculation of momentum matrix elements (MME) via QE and dft2kp-patch
* Reading the QE XML files, p_avg.dat files, analyzing, and saving it as CSV files
* Loading the CSV file
* Modeling the band energies or momentum matrix elements
* Numerical calculation of macroscopic quantities such as conductivity weighted by volume elements of the grid 

## Definition of fixed parameters

```
# from Intersection calculation (sect)
u = (1, 0, 0)
u = u / np.linalg.norm(u)
a = (0,1,0)
a = a / np.linalg.norm(a)
v = (0, 0, 0)
R = 0.34547436
r = 0.2
phi_steps = 48
bandnumbers = (14, 15) # Attention: Counting starts at 0

# from path_calculations (path)
coord_basis="xyz"
a_coeffs=[-0.7332429642612501, 1.7826111869586354, -8.391775184580466, 99.06024644165981]
b_coeffs=[-0.7332557473726407, 1.7698517082611422, -8.400680635383303, 222.30588634644334]
modeltype_path="path_point1"
```

* First, some fixed parameters must be assigned. 
  These include the parameters `u`, `a`, `v`, `r`, `R`, `phi_steps`, and `bandnumbers` from the (`thz`) module
* Important: The parameter `bandnumbers` should contain exactly 2 entries to calculate the band difference $\Delta E=|E_1 -E_0|$.
* The next parameters originate from the calculation of the crossing paths of the bands (`path`).
  If the path calculation has not yet been performed, these parameters can be omitted.
  The parameter `coord_basis` defines which coordinate system was used in the path calculation.
  The model of the path is defined via `modeltype_path`, along with the coefficients defined by `a_coeffs` and `b_coeffs`.

## Main parameters 

```
plot_grid = False   # BLOCK 2
calc_dft = False    # BLOCK 3
calc_mme = False    # BLOCK 4
analysis = False    # BLOCK 5
load_csv = False    # BLOCK 6
# -------------------
calc_model = False  # BLOCK 7
calc_kubo = False   # BLOCK 8
```

* This next part of the configuration file contains the `main parameters` to activate sections with `True` or deactivate them with `False`. 
The `Code Execution` section in this tutorial (below) details what happens when the main parameters are enabled. Please ensure that the configuration is fully set up before proceeding. 

| Block | Activation of |
| --- | --- |
| 1 | Definition of the grid (Permanently active) |
| 2 | Plotting of the grid |
| 3 | Calculation of band energies via Quantum ESPRESSO |
| 4 | Calculation of momentum matrix elements via Quantum ESPRESSO |
| 5 | Calculation, analysis, and alignment of DataFrames |
| 6 | Loading the DataFrames |
| 7 | Modeling of the band energies or momentum matrix elements|
| 8 | Calculations within the Kubo-Greenwood formalism |

* Note: The MME calculation supports the unofficial Quantum Espresso patch `dft2kp`, which can be found at: https://gitlab.com/dft2kp/dft2kp. (see install instructions `ìnstallation.md`)

## Configuration of BLOCK 1: the grid

```
k0=(0.34547436, 0.11871832, 0.11871832) # Point 1
p=(0.009, 0.04, 0)
n=(19,34,60)
datlabel="point1"
grid_type="path"
rotation=False
path_phi_sym=1; path_no_rho0=False; path_rho_dense=0; path_rho_sigma=0.006; path_base_weight=0.2
```

The grid configuration block is active during every execution of the code.
Many grids have been tested over time. All grids use the parameters `k0`, `p`, `n`, `grid_type`, and `datlabel`.
These parameters are also used as a `"suffix"` to save results in subfolders.
* The parameter `grid_type` defines the type of grid. In this example, `"path"` selects a polar grid along the defined path..
* The center of the grid is defined by the parameter `k0`, set here to the intersection point of the bands near the Fermi energy. 
* `p` defines the size of the grid and `n` specifies the number of data points. 
* The parameter `datlabel` is used to distinguish between different calculations. It is used in folder and file names. 

```
/home/chris/VS_code/Masterarbeit-NiTi-Code/examples/B2_uspp   <---- <main_cirectory> folder
├── B2_model/                                                 <---- <prefix> folder
|   ├── B2_model.scf.in
|   └── ...
├── B2_model_out/                                             <---- <prefix>_out folder
|   ├── point1_p0009-004-00_n19-34-60/                        <---- <suffix> folder
|   |   └── ...
... ...
```

Attention: The parameters `p` and `n` are defined differently for different grid types! This can be read in the parameter overview table `parameters_calc.md`.

* The grid can be rotated via the parameter `rotation`, which is not done in this example.
  For more information please look at the overview table.
  Grid rotation only works for regular grids, because the grid is rotated using a matrix multiplication. 

The remaining parameters are grid-specific:
* The parameter `path_phi_sym=1` defines that no specific grid symmetry is enforced with respect to the angle $\phi$.
* `path_no_rho0=False` defines that the data point $\rho=0$ is included in the grid. 
  (This point can also be removed later via the option `no_000=True`)
* `path_rho_dense=0` defines that there is an increased density of radial data points at rho=0.
  The density decreases in a Gaussian manner towards the outside.
  The parameter `path_rho_sigma=0.006`  defines the intensity of this radial Gaussian density, and `path_base_weight=0.2` influences the base value of the radial data point density outside of this Gaussian distribution.

## Configuration of parameters used in BLOCK 5 and BLOCK 7

```
coord_system="path"
```

* The parameter `coord_system` determines whether a coordinate transformation takes place. The logic works as follows:
  * If the grid is **not** defined via path coordinates $\{t, \rho, \phi\}$ and `coord_system="path"` is set, then the coordinate transformation $\{x,y,z\}$ -> $\{t,\rho,\phi\}$ is calculated numerically (if the coefficients `a_coeffs` and `b_coeffs` are available).
  * If `coord_system="xyz_scaled"`, the coordinate system $\{x,y,z\}$ is scaled to the interval [-1,1].
    This is only possible in regular grids. 
    The coord systems of the code are explained in `parameters_of_calc.md`

## Configuration of BLOCK 5: analysis and adjustment of the data frames

```
no_000=True
# ------------------------------------------------------------
cut_df_for_fit=False
cut_value_diff=0.0124; cut_value_bands=0.05; complete_cut=True
# ------------------------------------------------------------
pca=False
energy_pca="diff"
# ------------------------------------------------------------
mme_statistics=False
df_key = "px_abs2_14-15"
# ------------------------------------------------------------
find_intersection=False
intersect_point="point_1"
```
* The parameter `no_000` removes 0-values from the data. 
  This can be useful if the model function is singular at the origin.
  * In the case of `coord_system="xyz"` or `coord_system="xyz_scaled"`, the value x=y=z=0 is removed from the data.
  * In the case of `coord_system="path"`, the value $\rho=0$ is removed from the data.

* The parameter `cut_df_for_fit` crops the data to the THz-active region.
  The THz condition is defined in eV using `cut_value_diff` and `cut_value_bands`. 
  In this case, with the selected values, the following applies:
  *  $\Delta E < 0.0124eV$;  $E0 > -0.05eV$;  $E1 < 0.05eV$ 
  * Here, E0 is the lower band, E1 is the upper band, and $\Delta E=|E0-E1|$ is the band difference.

* The parameter `complete_cut` determines whether the data should be cropped exactly to the definition of the THz-active region:
  * If `complete_cut=True`, the data is simply filtered according to the above criteria. 
  * If `complete_cut=False`, cropping also takes place, but the original grid shape is preserved. 
    For example, a cylindrical grid that is larger than the THz-active area is adjusted so that the THz-active area just fits within the surface of its cylinder.
	The fundamental shape of the grid is retained. 

* The parameter `pca` enables a Principal Component Analysis at the energy specified by the `energy_pca` parameter. 
  It can be used to find out in which direction the grid can be optimally rotated.
  However, this is only possible in Cartesian grids, as the Python functions require a regular grid (`grid_type == "regular"`).
  For this example `grid_type="path"`is set.
  Therefore, `pca` is set to `False`. 
* The parameter `mme_statistics` activates the calculation of statistical quantities for the momentum matrix elements.
  The parameter `df_key` defines the set in which the statistical calculation is performed.

* The calculation of the nearest intersection point is activated by the parameter `find_intersection`.
  It triggers the function `model_find_intersect()` in `qe_model_calc.py`.
  The function minimizes the absolute value of the sum of the energies and the band difference.
  * The parameter `intersect_point` defines which intersection area is under consideration. 
    The program enforces the alignment of the coordinate axes to avoid numerical errors and was specifically designed for different points.
	  For example, for `point_1`, ky=kz is set equal, because it is known that the intersection point at the Fermi energy lies in the 45° direction.

## Configuration of BLOCK 7: model calculations

```
# ------------------------------------------------------------
modeltype="model_path_abs_4"; coord_system="path"; symmetry=1; energy_model="diff"

p_order_list = [5]
f_order_list = [27]
l_order_list = [29]
k_order_list = [5]
p1_order_list = [0]
p2_order_list = [0]
p3_order_list = [0]
```

This section configures the modeling.
The calculation is performed for different combinations of maximum orders via loops.

* First, the model type is configured. It is recommended to define all parameters for the model definition in a single line, even if it overwrites the parameter `coord_system` from above. This allows you to activate or deactivate different models by commenting them out with `#`. 
  * In this section, the parameter `energy_model` indicates which quantity the model is fitted to! In principle, any quantity that appears as a column in the CSV file from the analysis BLOCK can be fitted here.
  * The parameter `symmetry` is used in some models to exploit data symmetry.
    This is usually a factor inside trigonometric functions.
  * The parameters with `order_list` define the model orders whose combinations are calculated with the model. 
    In this example, only one combination (5,27,29,5) is calculated.
    It's also possible to define many combinations of these orders using the lists.. 
    Different model types require different orders.
    In this example, the orders p1, p2, and p3 are not required.
  * The parameter `modeltype` selects the type of model. 
    A large number of models have been tested.
  * A list of all models can be found in file `list_of_models.md`.



```
no_a0=True
# ------------------------------------------------------------
max_coeffs=3000
# ------------------------------------------------------------
a0_correction = False
# ------------------------------------------------------------
ridgeCV = False 
ridge_alphas = np.logspace(-6, 2, 9) 
# ------------------------------------------------------------
col_weighting = True
# ------------------------------------------------------------
save_errors = False
```
This configuration parameters do the following:

* The parameter `no_a0` is used optionally only for certain models and is not important in this example.
  It removes the constant order in some polynomial models.
* The maximum number of coefficients is defined via `max_coeffs`.
* The parameter `a0_correction` allows shifting the model curve to the the exact value of `k0` by adjusting the first coefficient. 
  This is not useful for all models, but only when the first coefficient is the only constant term (e.g., in polynomial models). 
  The adjustment shifts the model so that at the center of the grid, the energy of the data matches the energy of the model. 
  This option is not always a good choice if it introduces larger errors outside the center.
* The parameter `ridgeCV` activates the Ridge regression method instead of linear regression. 
  `ridge_alphas` defines a list of alphas to be tested in the Ridge process.
* The parameter `col_weighting` activates column scaling of the data matrix according to GOLUB & VAN LOAN. 
  This improves the condition number of the linear system of equations and is usually recommended.
* The code calculates the model for different orders in the lists. 
  For each combination, the maximum error at the grid points is calculated from the difference between the model and the data.
  These maximum errors are saved as a csv file if `save_errors=True`.
  If this option is deactivated, the errors are still calculated and printed in the terminal, but they are not saved.
  Deactivating the save function is useful, if you do not want to overwrite a previously long calculation.


## Configuration of BLOCK 8: Kubo-Greenwood formalism on each k-point

* A detailed description of the calculations performed by this block can be found in the document `kubo_formalism.md`.

```
lambdaP = 24
spin_degeneracy = 2
unit_cell_volume = 176.8135 #(a.u.)^3
omega_list = np.linspace(1.88e12, 18.85e12, 9)
eta_list = np.linspace(2.42e11, 8.95e12, 6)
t_list = np.linspace(10, 293, 6)
```

* The parameter `lambdaP` describes the multiplication factor of the grid in the Brillouin zone due to symmetry. For example, the calculated band crossing in the area of the calculated grid occurs 24 times in the Brillouin zone in exactly the same way.
* `spin_degeneracy`describes the Spin degeneracy. This depends on the configuration of the the DFT calculation. For default dft-calculatons spin_degeneracy is set to 2.
* `unit_cell_volume` is the unit cell volume, taken from the output file of the SCF calculation
*  `omega_list`, `eta_list` and `t_list` are lists of the quantities for which the calculations are performed. The calculations are carried out for each combination of these lists.

## What happens during Code execution ?

### Plotting of the grid (plot_grid=True)
* Using the main parameter `plot_grid=True`, the defined grid can be plotted within the Brillouin zone before the calculation.
  Two figures are plotted. The first figure shows at which data points Quantum Espresso will perform the calculations.
  The second figure shows the shift to the coordinate origin (defined as ${x,y,z}$). 
  Model calculations are usually not performed in the {$k_{x}, k_{y}, k_{z}$} coordinate system.
* Is everything ok, you can deactive the plot for further steps: `plot_grid=False`

### Calculation of band energies (calc_dft=True)
* Once the grid fits properly, the calculation via Quantum Espresso can be activated by setting `calc_dft=True`
  The calculation starts the function `model_calc` from the file `qe_model_calc.py`, which performs the following steps:
  * If the SCF calculation has not yet been performed, it is executed using the Quantum Espresso input file located in the `<prefix>` folder.
    The location of this folder is defined in the `config.py` file.
  * Then, the SCF calculation data is copied from the `tmp_<prefix>` output directory to the `tmp_<prefix>_COPY` folder.
  * Subsequently, the XML file from the SCF calculation is copied from the `tmp_<prefix>_COPY` folder to the `<prefix>_out/<suffix>/scf` folder. 
    The name of the `<suffix>` subfolder is determined by the lattice definition specified earlier.
  * Next, the $\vec{k0}$-points from the lattice definition are written into the QE input file for the NSCF calculation (located in the `<prefix>` folder).
  * Then, the NSCF calculation is executed. 
    This may take some time.
  * Afterward, the NSCF calculation data is copied from the `tmp_<prefix>` output directory to the `<prefix>_tmp/<suffix>` folder.
    Additionally, all files from the configuration folder `<prefix>` are copied to `<prefix>_out/<suffix>`.
  * Finally, the XML file from the NSCF calculation is copied from the `<prefix>_tmp/<suffix>` folder to `<prefix>_out/<suffix>/nscf`.
  * Subsequently, all files in the `tmp_<prefix>` folder are deleted, and the SCF calculation from the `tmp_<prefix>_COPY` folder is copied into it.
    This ensures that the clean SCF calculation is used for a re-run or for a calculation involving a different grid, without the need to recalculate it.
* After the calculation the Parameter can be set to False: `calc_dft=False`.

### Calculation of momentum matrix elements (calc_mme=True)
* Analogous to the calculation of the band energies, the calculation of the momentum matrix elements can now be activated: `calc_mme=True`.
  It uses the input file prefix_bands_x.in in the folder prefix to calculate the matrix elements using the QE subprogram `bands.x`.
* IMPORTANT: The code in this section assumes that `calc_dft` was performed before, as `bands.x` requires the correct SCF and NSCF calculation.
  This is verified by a check.
* The Python code performs the following steps:
  * First, it checks if the XML files of the SCF and NSCF calculations are present in the corresponding folders to ensure that the code block `calc_dft` has already been executed.
  * Then, it checks if the SCF and NSCF files in the folders `<prefix>` and `<prefix>_out/<suffix>` are identical.
  * Next, the namelist parameters "outdir" and "filp" in `<prefix>_bands_x.in` are adjusted so that QE finds the data in the corresponding subfolders and saves the result as `<prefix>_p_avg.dat`.
  * Afterwards, the `bands.x` calculation is performed, and the files of the configuration folder `<prefix>` are copied to `<prefix>_out/<suffix>`.
* After the calculation the Parameter can be set to False: `calc_mme=False`.

### Reading QE XML files, analyzing, and saving as CSV Files (analysis=True)

* After the DFT calculation, the analysis block (`analysis=True`) reads the Quantum Espresso XML files and saves the relevant information as a CSV file.
  Calculations like PCA-Analysis or coordinte transformations are written as new columns into the csv file.
  If a calculation of the momentum matrix elements was performed, the information from the QE `<prefix>_p_avg.dat` file is also read and relevant information is saved as `df_mme.csv`
* After the momentum matrix elements are saved as `df_mme.csv`, the momentum matrix elements are added to the energy data frame as new columns.

### Loading the csv file (load_csv=True)
* With `load_csv=True`, the previously calculated csv file can now be loaded.
  This is useful if you want to test different models afterwards without having to run the analysis again.

### Modeling of the band difference and the bands (calc_model=True)

* With `calc_model=True` the model block is activated.
* The csv files for this module are saved in the subfolder named after the `modeltype` parameter.
  If the parameter `modeltype` was not set, the data is saved to the subfolder `out-data`
  The model coefficients for the energy are also saved there using the energy parameter.
* IMPORTANT: Only the model coefficients and energy data of the last combination of orders (i.e., the last loop) are saved! 

The files contain the following:

| File | Contnt |
| --- | --- |
| prefix_df_originl.csv | Original QE data from the xml file, all bands |
| prefix_df.csv | Data on which the calculations and modeling were performed. Selected bands only, energies in eV |
| prefix_df_mme.csv | Data of momentum matrix elements |
| prefix_errors_energy.csv | Maximum errors at the data points of the entire grid for different combinations of orders. |
| prefix_errors_thz_energy.csv | Maximum errors at the data points in the THz-active region for different combinations of orders.|
| prefix_coeffs_energy.txt | Coefficients of the model calculation |

## Calculating parts of the Kubo-Greenwood-Formula (calc_kubo=True)

* For each combination of the parameters in `omega_list`, `eta_list`, and `t_list`, the contributions to the Kubo formula are evaluated at each $\vec{k}$-point. The weights are calculated based on the volume elements of the grid using the Jacobi-Determinant.
* In the case of path grids, all data points with $\rho=0$ are removed before the calculation.
* For more details see: `kubo/kubo_formalism.md`

Calculated formulas at each $\vec{k}$-point:

$$
\sigma^{\text{inter}}_{\alpha\beta}(\vec{k}, \omega, T, \eta) 
= - s \cdot \frac{i e^2}{V \hbar a_0}
\sum_{n \neq m} 
\left( \frac{f_{n\vec{k}} -f_{m\vec{k}}}{\Delta_{nm}(\vec{k})} \right)
\frac{P^{\alpha}_{nm}(\vec{k}) P^{\beta}_{mn}(\vec{k})}{\frac{\hbar(\omega+i\eta)}{(2R_{y})}+\Delta_{nm}(\vec{k})}
$$

$$
\sigma^{\text{intra}}_{\alpha\beta}(\vec{k}, \omega, T, \eta) 
= s \cdot \frac{i e^2 \cdot (2 R_y)}{V \hbar^2 a_0 (\omega + i \eta) k_B T}
\sum_{n} 
\left( f_{n\vec{k}} ( 1 -f_{n\vec{k}} ) \right)
P^{\alpha}_{nn}(\vec{k}) P^{\beta}_{nn}(\vec{k})
$$

with

$$
f_{n\vec{k}}=\frac{1}{\exp\left(\frac{E_{n}(\vec{k})-E_{f}}{k_{B}T}\right)+1}
$$

$$
\Delta_{nm}(\vec{k})=E_n(\vec{k})-E_{m}(\vec{k})
$$

$$
P^{\alpha}_{nm}(\vec{k})=\langle n\vec{k} | \hat{P}_{\alpha}| m\vec{k} \rangle
$$

$$
w_{\vec{k}}=\frac{\lambda \Delta V_{\vec{k}}}{V_{BZ}}
$$

$$
V_{BZ} = \frac{(2\pi)^{3}}{V}
$$

$$
\Delta V_{\vec{k}} = \det J \cdot \Delta t \Delta \rho \Delta \phi
$$

* For each $\vec{k}$ point, the results are stored in a Pandas dataframe. 
  This DataFrame is saved as `df_sigma_k.csv` in the directory `main_directory/prefix_out/suffix/modeltype/` if only a single parameter combination is defined via `omega_list`, `eta_list`, and `t_list`.
* This Pandas dataframe is then used to calculate the contribution of the entire grid $(P)$ to the macroscopic conductivity. The following quantities are calculated:

$$
\sigma_{\alpha \beta}^{(P),\text{inter}} =
\sum_{\vec{k}\in\Omega^{(P)}} w_{\vec{k}} \cdot \sigma^{\text{inter}}_{\alpha\beta}
$$

$$
\sigma_{\alpha \beta}^{(P),\text{intra}} =
\sum_{\vec{k}\in\Omega^{(P)}} w_{\vec{k}} \cdot \sigma^{\text{intra}}_{\alpha\beta}
$$

$$
\sigma^{(\text{TR}),\text{inter}} := \frac{\sigma_{xx}^{(P),\text{inter}}+\sigma_{yy}^{(P),\text{inter}}+\sigma_{zz}^{(P),\text{inter}}}{3}
$$

$$
\sigma^{(\text{TR}),\text{intra}} := \frac{\sigma_{xx}^{(P),\text{intra}}+\sigma_{yy}^{(P),\text{intra}}+\sigma_{zz}^{(P),\text{intra}}}{3}
$$

* These values ​​are transferred to a Pandas DataFrame and then saved as a CSV document `df_sigma.csv` in the folder `main_directory/prefix_out/suffix/modeltype/`.

