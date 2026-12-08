


# General information about configuration files with "use"

In the subfolder `src/model/use` there is an example for the configuration of this submodule.
First, the band crossing near the Fermi energy is specified:

## Basic configuration
```
k0 = (0.34547436, 0.11871832, 0.11871832) # Punkt 1
# ------------------------------------------------------------
axis_1 = np.linspace(-0.009, 0.009, 20)
axis_2 = np.linspace(0, 0.033, 20)
axis_3 = np.linspace(0, 2*np.pi, 300, endpoint=False)
```

* The application of the model functions is carried out on regular grids.
  This means, that there is no Gaussian compression of the grid.
  The grids along the coordinate axes are determined using the parameters `axis_1`, `axis_2`, and `axis_3`.
  These parameters must be NumPy arrays.
  (Individual data points can also be defined as NumPy arrays.)


> Example 1:\
> axis_1 = np.linspace(-0.009, 0.009, 20)\
> axis_2 = np.linspace(0, 0.033, 20)\
> axis_3 = np.linspace(0, 2*np.pi, 300, endpoint=False)
> * Data points along coordinate axis 1: 20 data points between -0.009 and 0.009
> * Data points along coordinate axis 2: 20 data points between 0 and 0.033
> * Data points along coordinate axis 3: 300 data points between 0 and $2\pi$

> Example 2:\
> axis_1 = an.array([0])\
> axis_2 = an.array([0])\
> axis_3 = an.array([0])
> Only one point is calculated, at the coordinate origin (0,0,0)

```
grid_type="path"
a_coeffs=[-0.7332429642612501, 1.7826111869586354, -8.391775184580466, 99.06024644165981]
b_coeffs=[-0.7332557473726407, 1.7698517082611422, -8.400680635383303, 222.30588634644334]
modeltype_path="path_point1"
```
* Subsequently, the grid type is defined via the parameter `grid_type`.
  In this example, a regular `"path"` grid is used.
  For this, it is necessary to specify the coefficients of the paths and the parameter `modeltype_path`.
  Since no coefficients are needed for the path of Point 3, a_coeffs and b_coeffs are set to None in this example.
  The following types are available:
  * Regular Cartesian grid: `grid_type="regular"`
  * Regular cylindrical grid: `grid_type="cylindrical"`
  * Regular path grid: `grid_type="path"`
  * (Regular path grid for point 2A and 2B: `grid_type="path_grid_2B"`)

```
modeltype= "model_path_abs_4"
p_order = 5
f_order = 27
l_order = 29
k_order = 5
p1_order = 0
p2_order = 0
p3_order = 0
# ------------------------------------------------------------
symmetry=1
```
* Then, the model type and the orders of the model must be defined. This is done via the parameter `modeltype` and `order` parameters.
* Next, additional model properties like `symmetry` are selected.
  We already know these parameters from the model calculation.

```
# OPTION 1:
p=(0.009, 0.04, 0); n=(19,34,60); datlabel="punkt1"; energy="diff" 

# OPTION 2:
load_coeffs_from_path = False
path_coeffs = "..."
```
* Afterwards, the coefficients of the model calculation are loaded. This can be done via two possible options:
  * Option A:
    The model coefficients are loaded from the folder structure of the modeling (`"calc"`).
    The following parameters defined there are required for this: `p`, `n`, `datlabel` and `energy`
  * Option B:
	  Alternatively, the model coefficients can be integrated directly via the file path by setting the parameter `load_coeffs_from_path` to `True`.
		The file path can be defined via `path_coeffs` as a string.

```
save_dataframe = True
path_save = "/home/chris/Schreibtisch/save.csv"
```
* When executing the program, the model energies are calculated at the data points defined in the grid.
  The results can optionally be saved as a csv file.
  To do this, the parameter `save_dataframe` must be set to `True`.
  The CSV file path is defined via the parameter `path_save`.
  If no file path is specified (`path_save=None`), a file named "df_model" is created in the folder previously defined via `p`, `n`, `datlabel` and `energy`.
  
## Plots

In addition to calculating the model energies, they can be plotted directly in the previously defined grid.
2D slider plots and 4D plots (3D + color axis) are available:
* 2D slider plots
	* The parameter `plot_2Dplots` activates the plots with `True`.
    The coordinate axis is specified via `plot_axis`.
	* The parameter `nk_model` determines how many data points are plotted along the coordinate axis.
	* A comparison to QE data can be activated via the parameter `plot_QE_grid`.
    The QE data must be specified via a path using the `parameter path_QE`.
	* Note: In the configuration file `plot_config.py`, the global setting for the parameter `figure.constrained_layout.use` should be set to `False` for slider plots (line 81). Additionally, `PLOT3D = False` should be set.
* 4D plots are activated via the parameter `plot_4Dplots`.

An overview of all parameters can be found here in:
`parameters_use.md`

