# Calculation of the path along band crossings with "path"

In the `calc` part of this tutorial we have defined some parameters like `a_coeffs` or `b_coeffs`.
These coefficients define a path for the models through the Bruilloin zone where the bands cross.
This section shows an example of calculating these coefficients.

* Before calculating the path, an initial grid is calculated via "calc".
  This grid should be larger than the THz-active area to increase accuracy within the THz-active zone itself.
  The file used for this is labeled with `example_path_00_calc.py` in the `src\model\path`folder.
* The other file in this folder containing only "path" in their name (without calc) configures the calculation of the path along the band crossings(`example_path_01.py`).
  Please open this file.

The first path is calculated on the data of the initial grid and then iteratively refined.
The iteration proceeds in the following steps:
* Along a selected axis, the energy values ​​of the perpendicular plane are filtered to find the minimum.
  Then, the path is fitted along these filtered points.
  Afterwards, the data is saved and optionally plotted.
* In the next step, a new grid along the path is defined based on the first fit.
* In this new grid, DFT calculations are performed by QE and saved.
* Then, the data is loaded and fitted again along a chosen axis.
  These steps are repeated until the path has been modeled very precisely.

## Basic configuration

```
bandnumbers = (14, 15)
R=0.34547436
k0=(R, 0.11871832, 0.11871832)
p=0.012
n=11
datlabel="punkt1_000"
modeltype="out-data"
coord_system="xyz"
# ------------------------------------------------------------
point="punkt1"
model_energy="diff"
model_axis="x"
```

First, the basic parameters are set, mostly originating from the DFT calculation.
Additional parameters are:
* The parameter `point` determines which functions are loaded for filtering and fitting.
* `model_energy` defines the energy axis used to filter the data for a minimum search.
  Since the difference between the bands should be minimized, "diff" is used here.
* The parameter `model_axis` defines the coordinate axis along which the data is filtered, in this example "x". 
  For this example, this is the x-axis, as the path model is parameterized by x.

## Fits

### Step 1
```
x_order_0=None; y_order_0=4; z_order_0=4; no_a0_0=True
plot_nk_model_0=1000; plot_path_0=True; calc_path_0=True
# ------------------------------------------------------------
# delta=0.003; n_grid=(50, 10, 10); path_step=0     #->path1-folder (deactivated)
# delta=0.0005; n_grid=(50, 10, 10); path_step=1    #->path2-Ordner (deactivated)
```

Next, the steps of the iteration are defined.
* The maximum polynomial orders of the path model in x, y, and z directions are defined with `x_order_0`, `y_order_0`, and `z_order_0`.
* If the parameter `no_a0_0=True`, constant terms (the 0th-order) are omitted.
* The first path calculation is activated with the parameter `calc_path_0`.
* The parameter `plot_path_0` activates the plot of the result after the fit.
  Here, `plot_nk_model_0` defines the number of data points for plotting the path.
  Two figures are plotted. The first figure shows the minima where the path is fitted. The second figure plots the path itself.

### Step 2
```
plot_nk_model_0=1000; plot_path_0=False; calc_path_0=True
# ------------------------------------------------------------
delta=0.003; n_grid=(50, 10, 10); path_step=0      #->path1-folder (activated)
# delta=0.0005; n_grid=(50, 10, 10); path_step=1   #->path2-Ordner (deactivated)

alpha=0.3; plot_grid = True; path_grid = True 
calc_dft = False
load_new_csv = False
```
The parameter `plot_path_0` from the first step is set to `False`.
Now, the next grid is defined:
* The parameter `delta` symmetrically determines the grid boundaries of the new grid along the path.
  In this example (`point="punkt1"`), these are the grid boundaries along the y and z directions.
  * $y_{\text{path}} \pm \text{delta}$, $z_{\text{path}} \pm \text{delta}$
* The parameter `n_grid` defines the number of data points in the x, y, and z directions.
* The parameter `path_step` determines folder names to save the results.
  Since this is the first iteration, "0" applies here.
  A new folder is created in `<prefix>_out/<datlabel>_path1_p.../` to save the results there.
* The parameter `path_grid=True` activates the new grid, which is plotted using the parameter `plot_grid=True`.
* `alphas` defines the opacity of the grid points in the plot.
* After running the code the figure shows the new grid in blue.
  The old grid is displayed as gray data points.

### Step 3
```
alpha=0.3; plot_grid = False; path_grid = True 
calc_dft = True
```
* If the plot looks satisfactory, it can be deactivated (`plot_grid=False`) and the calculation of the new grid is started via the parameter `calc_dft=True`.

### Step 4
```
plot_nk_model_0=1000; plot_path_0=False; calc_path_0=False
# ------------------------------------------------------------
delta=0.003; n_grid=(50, 10, 10); path_step=0      #->path1-folder (activated)
# delta=0.0005; n_grid=(50, 10, 10); path_step=1   #->path2-Ordner (deactivated)

alpha=0.3; plot_grid = False; path_grid = False 
calc_dft = False
load_new_csv = True
# ------------------------------------------------------------
x_order_1=None; y_order_1=4; z_order_1=4; no_a0_1=True
plot_nk_model_1=1000; plot_path_1 = True; calc_path_1=True
```

* Once the calculation is complete, the parameters `calc_path_0`, `path_grid`, and `calc_dft` are set to `False`.
* The new DFT data is loaded with `load_new_csv=True`.
* A new fit to this data will now be performed.
  This is activated with the parameter `calc_path_1=True`. The new fit can be plotted with `plot_path_1=True`.

### Step 5 and more
```
plot_nk_model_0=1000; plot_path_0=False; calc_path_0=True
# ------------------------------------------------------------
# delta=0.003; n_grid=(50, 10, 10); path_step=0     #->path1-folder (deactivated)
delta=0.0005; n_grid=(50, 10, 10); path_step=1      #->path2-Ordner (activated)

alpha=0.3; plot_grid = True; path_grid = True 
calc_dft = False
load_new_csv = True
# ------------------------------------------------------------
x_order_1=None; y_order_1=4; z_order_1=4; no_a0_1=True
plot_nk_model_1=1000; plot_path_1 = False; calc_path_1=False
```

* Now it continues iteratively.
* The parameters `plot_path_1` and `calc_path_1` are set back to `False`.
* The next smaller grid is activated (line with `path_step=1`) and plotted.
* If the new grid looks satisfactory it can be calculated with `calc_dft = False`
* ...

In this iterative manner, increasingly accurate grids can be defined and more precise fits can be executed step by step.
* The results of the individual steps are saved in subfolders of `<prefix>_out`.
* The subfolders are labeled with "path1", "path2" in the name, etc.
* The model coefficients are then located in the folder `out-data`, because we defined the folder using the parameter `modeltype="out-data"`.
  * The CSV file `<prefix>_coeffs_0.csv` contains the coefficients of the first fit of the iteration step.
  * The csv file `<prefix>_coeffs_1.csv` contains the coefficients of the second (more precise) fit of the iteration.
  * The files `<prefix>_mins_0.csv` and `<prefix>_mins_1.csv` are the data containing the minima where the fits were performed.

The code further down in the configuration file is used to specially plot the most recently active data. For instance, paths within an iteration can be plotted simultaneously.
In addition, a final analysis can be started.
The parameters are explained in the tabular overview:
`parameters_path.md`