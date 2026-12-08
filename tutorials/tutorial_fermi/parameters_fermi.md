> Note on type hints (list): In function signatures and descriptions, (list) is historically used as a general label for various container like or table like data. Depending on the function, this may be a list, nested lists, tuple, np.ndarray, or pandas.DataFrame. Please follow the examples and default values in the code.

| Parameter | Data Type | Description | Example |
| --- | --- | --- | --- |
| gnufile | (str) | Filename of the gnuplot file from QE <br> - allways required | "B2_fermi.dat.gnu" |
| fermi_energy | (float) | Fermi energy from QE <br> - allways required | 16.8868 |
| plot_fermilevel | (bool) | Should the Fermi level be plotted? <br> - optional; default: True | True |
| x_coordinates | (list) | Path coordinates of the high-symmetry-points <br> - allways required | [0, 0.5000, 1.0000, 1.7071, 2.5731] |
| x_labels | (list)  | Path coordinate labels <br> - allways required | ["\$\\Gamma\$", "X", "M", "\$\\Gamma\$", "R"] |
| y_lim | (list)  | Y-axis is only plotted within the range of y_lim[0] and y_lim[1] (in eV) <br> - optional; default: False | [-2.0, 2.0] |