
# Tutorial for conv

* This tutorial uses a NiTi calculation as an example.
  The Quantum Espresso input files are located in the `examples/B2_uspp/B2_conv` folder.
  To begin, we define the variables in the `config.py` file (`Masterarbeit-NiTi-Code/src/conv/lib`).
  In this case:
```
prefix = "B2_conv"
main_directory = f"/home/chris/VS_code/Masterarbeit-NiTi-Code/examples/B2_uspp"
num_cores = 6
num_pool = 3
```

* This module is used to perform the convergence of the self-consistency calculation.
  The total energy is calculated based on the following QE parameters:
  * the namelist parameter `ecutwfc`
  * the card parameter `nk` in `K_POINTS automatic: (nk nk nk 1 1 1)`
  * the namelist parameter `celldm(1)`
  * the namelist parameter `degauss` for various `smearing methods` and `nk`

* Please open the Python file `Masterarbeit-NiTi-Code/src/conv/example_conv.py`.

```
ecutwfc = True
cutoff_list = np.arange(20,51,1)
```

* The calculations are activated by setting the main variables like `ecutwfc` into `True`.
  The variation of the QE parameters is defined via lists like `cutoff_list`.

> Example\
> The main variable `ecutwfc=True` activates the convergence calculation with respect to `ecutwfc`.\
> The variable `cutoff_list=...` defines the variation of the parameter.\
>`np.arange(20,51,1)` varies the parameter between 20 and 50 in increments of 1.

* When the program is executed, the QE input file is modified for each list entry.
  The QE calculation is then performed, and the total converged energy is extracted from the output file.
  The energies, along with the list entries, are saved as a CSV file in the subfolder `conv_results` inside the `B2_conv`-Folder (`<prefix>`-Folder).

* Convergence with respect to other parameters occurs analogously. 
  Only with `smearing` must the respective smearing type be manually defined beforehand in the QE input file. 
  The Python program will warn if this has been forgotten.

```
plot = True
key_plot = "ecutwfc"
```

* After the calculation, the respective convergence curve can be plotted by setting the main variable `plot=True`.
  The variable `key_plot` defines the x-axis of the plot.

```
diff_value = 2
```

* The plot tests a defined convergence criterion.
  For an accuracy of `2 meV/cell`, `diff_value=2` is set. Then the following conditions are fulfilled:
  * $\text{max}( |E_{n-2} - E_{n-1}| , |E_{n} - E_{n-1}| ) < 2 \text{meV}$
  * $\text{max}( |E_{n-1} - E_{n}| , |E_{n+1} - E_{n}| ) < 2 \text{meV}$
  * $\text{max}( |E_{n} - E_{n+1}| , |E_{n+2} - E_{n}| ) < 2 \text{meV}$
