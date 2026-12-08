import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

import lib.config as config
import lib.qe_model_use as use
import lib.qe_model_calc as model
from lib.plot_config import PLOT_SETTINGS

# --------------------------------------------------------------------------------------

def run(cfg):
    # Laden der Plot-Einstellungen aus plot_config.py
    plt.rcParams.update(PLOT_SETTINGS)

    def get_cfg(parameter, default=None, required=False):
        if hasattr(cfg, parameter):
            return getattr(cfg, parameter)
        if required:
            raise ValueError(f"Pflicht-Parameter '{parameter}' fehlt in der Konfiguration!")
        print(f"Optionaler Parameter '{parameter}' fehlt: Setze Standard: {default}")
        return default

    # ###################################################################################

    # Parameter zur Gitterdefinition
    axis_1 = get_cfg("axis_1", required=True)
    axis_2 = get_cfg("axis_2", required=True)
    axis_3 = get_cfg("axis_3", required=True)
    a_coeffs = get_cfg("a_coeffs", None)
    b_coeffs = get_cfg("b_coeffs", None)
    modeltype_path = get_cfg("modeltype_path", None)
    grid_type = get_cfg("grid_type", required=True)

    # Parameter zur Berechnung der Modellenergien
    modeltype = get_cfg("modeltype", required=True)
    p_order = get_cfg("p_order", 0)
    f_order = get_cfg("f_order", 0)
    l_order = get_cfg("l_order", 0)
    k_order = get_cfg("k_order", 0)
    p1_order = get_cfg("p1_order", 0)
    p2_order = get_cfg("p2_order", 0)
    p3_order = get_cfg("p3_order", 0)
    symmetry = get_cfg("symmetry", 1)
    no_a0 = get_cfg("no_a0", False)

    # Sonstige Parameter
    load_coeffs_from_path = get_cfg("load_coeffs_from_path", False)
    save_dataframe = get_cfg("save_dataframe", False)
    plot_2Dplots = get_cfg("plot_2Dplots", False)
    plot_4Dplots = get_cfg("plot_4Dplots", False)

    # ###################################################################################

    # -----------------------------------------------------------------------------------
    # Erstellung des Gitters
    # -----------------------------------------------------------------------------------
    axis = [axis_1, axis_2, axis_3]

    # Definition des Gitters
    t_grid = None
    if grid_type == "regular":
        print("- regelmäßiges kartesisches Gitters")
        k_grid_center = use.regular_grid(axis)
        coord_system = "xyz"
    elif grid_type == "cylindrical":
        print("- regelmäßiges zylindrisches Gitter")
        k_grid_center = use.cylindrical_grid(axis)
        coord_system = "xyz"
    elif grid_type == "path":
        a_coeffs = get_cfg("a_coeffs", required=True)
        b_coeffs = get_cfg("a_coeffs", required=True)
        modeltype_path = get_cfg("modeltype_path", required=True)
        print("- regelmäßiges Polar-Gitter entlang des Pfades")
        k_grid_center, t_grid = use.path_grid(modeltype_path, axis, a_coeffs, b_coeffs)
        coord_system = "path"
    elif grid_type == "path_grid_2B":
        a_coeffs = get_cfg("a_coeffs", required=True)
        print("- regelmäßiges Polar-Gitter entlang des Pfades (Punkt 2)")
        k_grid_center, t_grid = use.path_grid_2B(axis, a_coeffs)
        coord_system = "path"
    else:
        raise ValueError(f"Folgende grid_type sind momentan möglich:\n regular\n cylindrical\n path\n path_grid_2B")
    
    # -----------------------------------------------------------------------------------
    # Berechnung der Modellenergien
    # -----------------------------------------------------------------------------------
    print(f"\nHauptpfad der Berechnung:\n main_directory={config.main_directory}\n")
    # Laden der Modell-Koeffizienten
    if load_coeffs_from_path:

        path_coeffs = get_cfg("path_coeffs", required=True)

        print(f"Lade Koeffizienten aus Pfad:\n {path_coeffs}\n")
        with open(path_coeffs, 'r') as txt_file:
            lines = [float(line.rstrip('\n')) for line in txt_file]
        coeffs = np.array(lines)
    else:

        n_cfg = get_cfg("n", required=True)
        p_cfg = get_cfg("p", required=True)
        datlabel = get_cfg("datlabel", required=True)
        energy = get_cfg("energy", required=True)

        n, n_str = model.change_parameter_pn(n_cfg)
        p, p_str = model.change_parameter_pn(p_cfg)
        print(f"Lade Koeffizienten aus zuvor berechnetem Gitter mit:\n p={p}\n n={n}\n datlabel={datlabel}\n energy={energy}\n modeltype={modeltype}\n")
        coeffs = np.array(model.model_load_txt(p_str, n_str, datlabel, f"coeffs_{energy}", modeltype))


    # Ordnungen des Modells
    orders = (p_order, f_order, l_order, k_order, p1_order, p2_order, p3_order)

    # Berechnung der Modell-Energien

    if coord_system == "xyz":
        energy_model = model.load_model(modeltype, orders, k_grid_center[:, 0], k_grid_center[:, 1], k_grid_center[:, 2], symmetry, coeffs, no_a0, a_coeffs, b_coeffs)
    elif coord_system == "path":
        energy_model = model.load_model(modeltype, orders, t_grid[:, 0], t_grid[:, 1], t_grid[:, 2], symmetry, coeffs, no_a0, a_coeffs, b_coeffs)
    else:
        raise ValueError(f"coord_system={coord_system}; Falsches Koordinatensystem zur Modellierung. Verfügbar:\n xyz,\n path")

    # ######################################################################################
    # Speichern der Modell-Energien
    # ######################################################################################

    if save_dataframe:

        k0 = get_cfg("k0", required=True)
        path_save = get_cfg("path_save", None)

        df = use.create_dataframe(k0, k_grid_center, t_grid, energy_model)
        if path_save is not None:
            print(f"Speichere Dataframe an folgendem Ort:\n{path_save}\n")
            df.to_csv(path_save, index=False)
        else:

            n_cfg = get_cfg("n", required=True)
            p_cfg = get_cfg("p", required=True)
            datlabel = get_cfg("datlabel", required=True)

            n, n_str = model.change_parameter_pn(n_cfg)
            p, p_str = model.change_parameter_pn(p_cfg)
            model.model_save_csv(df, p_str, n_str, datlabel, "df_model", modeltype)

    # ###################################################################################
    # -----------------------------------------------------------------------------------
    # Plot des Dataframes
    # -----------------------------------------------------------------------------------

    # -----------------------------------------------------------------------------------
    # 2D - Sliderpolts
    # -----------------------------------------------------------------------------------
    if plot_2Dplots:

        plot_axis = get_cfg("plot_axis", required=True)
        plot_QE_grid = get_cfg("plot_QE_grid", False)

        # Auswahl der Koordinatenachsen
        if coord_system == "xyz":
            ax = (k_grid_center[:, 0], k_grid_center[:, 1], k_grid_center[:, 2])
        elif coord_system == "path":
            ax = (t_grid[:, 0], t_grid[:, 1], t_grid[:, 2])
        else:
            raise ValueError(f"coord_system={coord_system}; Falsches Koordinatensystem zur Modellierung. Verfügbar:\n xyz,\n path")
        
        # Vergleich mit QE-Gitter
        if plot_QE_grid:

            path_QE = get_cfg("path_QE", required=True)
            nk_model = get_cfg("nk_model", required=True)

            df_QE = pd.read_csv(path_QE)
            use.model_2Dplots_xyz(plot_axis, energy, df_QE, modeltype, coeffs, nk_model, orders, True, symmetry, False, coord_system, no_a0, a_coeffs, b_coeffs)
        else:
            use.model_2Dplots(plot_axis, ax, energy_model, coord_system)
        
    # -----------------------------------------------------------------------------------
    # 4D-Plots: Plot in 3D + Farbachse
    # -----------------------------------------------------------------------------------
    if plot_4Dplots:
        use.model_4Dplots(k_grid_center, energy_model)    
    