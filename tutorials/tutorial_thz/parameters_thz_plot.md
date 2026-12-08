# Parameters for thz -- plot

Main parameters for activating the code blocks are `highlighted`

## Parameters from the calculation

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| a | (list) | (ax, ay, az) - unit vector for the initial path, which lies orthogonal to u <br> - allways required | (0, 1, 0); a / np.linalg.norm(a) |
| r | (float) | Radius for the unit vector a <br> - allways required| 0.2 |
| nks_list | (list) | List of different nks values<br>nks: (int) number of data points per path <br> - allways required | [100] |
| R_list | (list) | List of different R values<br>R: (float) radius for the unit vector u <br> - allways required | np.arange(0.33, 0.3725, 0.0025) |
| phi_steps | (int) | Number of intermediate paths between 0° and 180° <br> - allways required | 48 |
| datlabel | (str) | Extra label in the file name to distinguish calculations <br> - allways required | "point1" |

## Tricontour and trisurf plots

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| `contourplot` | (bool) | Activates tricontour or trisurf plots <br> - optional: default: False | False |
| plottype_contourplot | (str) | To distinguish the plot type; possible choices are:<br>"tricontour_diff"<br>"tricontour_band0"<br>"tricontour_band1"<br>"tricontour_limit_diff"<br>"trisurf_diff"<br>"trisurf_band0"<br>"trisurf_band1"<br>"trisurf_all_bands" <br> - required if contourplot=True | "tricontour_limit_diff" |
| levels | (int) | Number of contour lines in the plot <br> - optional; default: 30 | 30 |
| peaks | (bool) | Should the peaks also be plotted as points? <br> - optional; default: True | True |
| xlim_values_contourplot | (tuple) | Restriction of the plots to a specific range of the x-axis <br> - optional; default: None | None |
| ylim_values_contourplot | (tuple) | Restriction of the plots to a specific range of the y-axis <br> - optional; default: None | None |

## Plot of bands along one of the paths

| Parameter | Data type | Description | Example  |
| --- | --- | --- | --- |
| `plotbands` | (bool) | Activates the plot along the paths <br> - optional: default: False | False |
| deg | (float) | Plots the path in the kx-plane that is closest to the angle deg (in °) <br> - required if plotbands=True | 45 |
| sym | (bool) | With sym=True, the opposite path rotated by 180° is also plotted <br> - required if plotbands=True | True |
| xlim_values_plotbands | (tuple) | Restriction of the plots to a specific range of the x-axis <br> - optional; default: None | None |
| ylim_values_plotband  | (tuple) | Restriction of the plots to a specific range of the y-axis <br> - optional; default: None | None |

## Plot depending on the rotation angle

| Parameter | Data type | Description | Example  |
| --- | --- | --- | --- |
| `plot_vs_phi` | (bool) | Activates the plot depending on the rotation angle <br> - optional: default: False | False |

## Plot depending on R

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| `plot_vs_R` | (bool) | Activates the plot depending on R <br> - optional: default: False | False |
| philabel | (bool) | Should the global minima be plotted in color in the legend? <br> - optional; default: True | True |
| symmetry | (int) | Symmetry of the data (for the global minima labels) <br> - required if plot_vs_R=True  | 4 |
| thz_area_R | (bool) | Data points are filtered according to the THz condition <br> - optional; default: False | False |

## 3D plot depending on R and phi

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| `plot_vs_phi_R` | (bool) | Activates the 3D plot <br> - optional: default: False | False |
| plottype_phi_R | (str) | To distinguish the plot type; possible choices are:<br>"diff"<br>"bands"<br>"R" <br> - required if plot_vs_phi_R=True | "diff" |
| thz_area_3D | (bool) | Data points are filtered according to the THz condition <br> - optional; default: True | True |

## Settings for the THz-active area

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| thz_diff | (float),(False) | THz filter criterion of band difference in eV <br> - optional; default: False | 0.01241 |
| thz_bands | (float),(False) | THz filter criterion of band energies in eV <br> - optional; default: False | 0.05 |