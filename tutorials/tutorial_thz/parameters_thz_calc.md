# Parameters of thz - calc

Main parameters for activating the code blocks are `highlighted`.

> Note on type hints (list): In function signatures and descriptions, (list) is historically used as a general label for various container like or table like data. Depending on the function, this may be a list, nested lists, tuple, np.ndarray, or pandas.DataFrame. Please follow the examples and default values in the code.
  
## Definition of paths

| Parameter | Data type | Description                                                                | Example    |
| --- | --- | --- | --- |
| nks_list | (list) | List of different nks values<br>nks: (int) number of data points per path <br> - allways required | [100] |
| R_list | (list) | List of different R values<br>R: (float) radius for the unit vector u <br> - allways required | np.arange(0.33, 0.3725, 0.0025) |
| u | (list) | (ux, uy, uz) - unit vector of the original line around which the rotation occurs <br> - allways required | (1, 0, 0); u = u / np.linalg.norm(u) |
| a | (list) | (ax, ay, az) - unit vector for the initial path, which lies orthogonal to u  <br> - allways required | (0, 1, 0); a = a / np.linalg.norm(a) |
| r | (float) | Radius for the unit vector a <br> - allways required | 0.2 |
| v | (list) | (vx, vy, vz) - displacement vector for the initial path <br> - allways required | (0, 0, 0) |
| phi_steps | (int) | Number of intermediate paths between 0° and 180° <br> - allways required | 48 |
| minangle | (float) | In deg, minimum angle of calculations (for the plot) <br> - optional; default: 0 | 0 |
| maxangle | (float) | In deg, maximum angle of calculations (for the plot) <br> - optional; default: 360 | 360 |
| datlabel | (str) | Extra label in the file name to distinguish calculations <br> - allways required | "point1" |
| decimals | (int) | Determines how many decimal places the path vectors are rounded to <br> - optional;  default: 12 | 12 |

## Plot of paths

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| `plot_coords` | (bool) | Activates the plot of the paths <br> - optional; default: False| False, True |

## Calculation of paths

| Parameter | Data type | Description | Example |
| --- | --- | --- | --- |
| `calc` | (bool) | Activates the calculation of the paths by QE <br> - optional; default: False | False |

## Loading and analysis of data

| Parameter | Data type | Description | Example |
| ---------------- | --------- | ----------------------------------------------- | -------- |
| `analysis` | (bool) | Activates the loading and analysis of the data <br> - optional; default: False | False |
| bandnumbers | (list) | List of bands selected for the plot<br>- If exactly two bands are chosen, the difference is calculated.<br>- Note: counting starts at 0. <br> - required of analysis=True | [14, 15] |