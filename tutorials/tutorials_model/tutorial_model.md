
# Tutorial for model

* The Quantum Espresso input files are located in the `examples/B2_uspp/B2_model` folder.
  To begin, we define the variables in the config.py file (`Masterarbeit-NiTi-Code/src/model/lib`).
  In this case:
```
prefix = "B2_model"
main_directory = "/home/chris/VS_code/Masterarbeit-NiTi-Code/examples/B2_uspp"
num_cores = 6
num_pool = 3
```

* This module is the most complex one. The configuration files are located in the src subfolders. 
  There is almost always a consistent pattern for naming the configuration files.

| Configuration file with ... | Usage | Example |
| --- | --- | --- |
| "calc" in the name | Calculation | example_model_calc.py |
| "plot" in the name | Plot | example_model_plot.py |
| only "path" in the name | Path calculation | example_path_01.py |
| "use" in the name | Application/Comparison | example_use.py |
| "kubo" in the name | Calculation of macroscopic values | example_model_kubo.py |

| Subfolder in `src/model` | Description | Uses ... |
| --- | --- | --- |
| sect | Calculation of the intersection points at the Fermi energy | calc, plot |
| path | Calculation of the path of nodal lines | calc, path |
| model | Calculation of the model or macroscopic values | calc, plot, kubo |
| use | Application and Plotting of the model | use |

## Tutorials for the different configuration files
* For each type of configuration there is a tutorial in the following subfolders.
  Descriptions of all parameters can also be found there.
  I recommend reading through the tutorial first.

| Configuration file with ... | Tutorial | Overview of all Parameters |
| --- | ---- | --- |
| "calc" in the name | `tutorials_model/calc/tutorial_calc.md` | parameters_calc.md |
| "kubo" in the name | `tutorials_model/calc/tutorial_kubo.md` | parameters_kubo.md |
| "plot" in the name | `tutorials_model/plot/tutorial_plot.md` | parameters_plot.md |
| "path" in the name | `tutorials_model/path/tutorial_path.md` | parameters_path.md |
| "use" in the name | `tutorials_model/use/tutorial_use.md` | parameters_use.md |