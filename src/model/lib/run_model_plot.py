import os
import os.path
import numpy as np
import matplotlib.pyplot as plt

import lib.qe_model_calc as model
import lib.qe_model_plot as plot
import lib.config as config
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

    # Hauptparameter
    plot_2Dplots = get_cfg("plot_2Dplots", False)
    plot_3Dplots = get_cfg("plot_3Dplots", False)
    plot_4Dplots = get_cfg("plot_4Dplots", False)
    plot_gradient = get_cfg("plot_gradient", False)
    plot_curv = get_cfg("plot_curv", False)
    plot_errors_2D = get_cfg("plot_errors_2D", False)
    plot_errors_3D = get_cfg("plot_errors_3D", False)

    # Pflichtparameter für Ordnerstrukturen
    n_cfg = get_cfg("n", required=True)
    p_cfg = get_cfg("p", required=True)
    datlabel = get_cfg("datlabel", required=True)
    modeltype = get_cfg("modeltype", "out-data")
    
    # Parameter für Zuschnitt des Dataframes
    thz_cut_diff = get_cfg("thz_cut_diff", False)
    thz_cut_band0 = get_cfg("thz_cut_band0", False)
    thz_cut_band1 = get_cfg("thz_cut_band1", False)
    if thz_cut_diff:
        cut_value_diff = get_cfg("cut_value_diff", required=True)
    if thz_cut_band0 or thz_cut_band1:
        cut_value_bands = get_cfg("cut_value_bands", required=True)
    # Dataframe nach allgemeinen Kriterien Filtern
    filter_df = get_cfg("filter_df", False)

    # Pflichtparameter für allgemeine Ploteinstellungen
    coord_system = get_cfg("coord_system", required=True)
    plot_energy_axis = get_cfg("plot_energy_axis", required=True)
    
    print(f"\nHauptpfad der Berechnung:\n main_directory={config.main_directory}\n")
    
    # Umrechnung der Parameter n und p in arrays und strings
    n, n_str = model.change_parameter_pn(n_cfg)
    p, p_str = model.change_parameter_pn(p_cfg)

    # Wahl des Koordinatensystems
    if coord_system == "kxyz":
        axes = ("kx", "ky", "kz")
    elif coord_system == "xyz":
        axes = ("x", "y", "z")
    elif coord_system == "xyz_scaled":
        axes = ("x_scaled", "y_scaled", "z_scaled")
    elif coord_system == "path":
        axes = ("t", "rho", "phi")
    elif coord_system == "tNB":
        axes = ("t", "vN", "vB")
    else:
        raise ValueError(f"coord_system={coord_system}; Falsches Koordinatensystem für Plots. Verfügbar:\n kxyz,\n xyz,\n xyz_scaled,\n path,\n tNB")

    # Laden des Dataframes der Energie
    df = model.model_load_df(p_str, n_str, datlabel, "df", modeltype)
    #print(len(df))
    # Laden des Dataframes der Matrix-Impuls-Elemente
    path_p_avg = config.path_p_avg_copy(datlabel, p_str, n_str)
    if os.path.exists(path_p_avg):
        df_mme = model.model_load_df(p_str, n_str, datlabel, "df_mme", modeltype)
    else:
        print("Es liegt kein Dataframe mit den Matrixelementen vor!")
    print()

    
    # Zuschnitt des Dataframes df
    if thz_cut_diff:
        df = df.loc[(df["diff"] < cut_value_diff)]
        print(f"Filterung des Datagrames: diff<{cut_value_diff}")
    if thz_cut_band0:
        df = df.loc[(df["band0"] < cut_value_bands) & (df["band0"] > -cut_value_bands)]
        print(f"Filterung des Datagrames: band0 < {cut_value_bands} & band0 > -{cut_value_bands}")
    if thz_cut_band1:
        df = df.loc[(df["band1"] < cut_value_bands) & (df["band1"] > -cut_value_bands)]
        print(f"Filterung des Datagrames: band1 < {cut_value_bands} & band1 > -{cut_value_bands}")

    # print der Gittergrenzen von df
    x_range = np.unique(df["x"].to_numpy())
    y_range = np.unique(df["y"].to_numpy())
    z_range = np.unique(df["z"].to_numpy())
    x_min, x_max = float(min(x_range)), float(max(x_range))
    y_min, y_max = float(min(y_range)), float(max(y_range))
    z_min, z_max = float(min(z_range)), float(max(z_range))

    print(f"----(min(x), max(x), Kantenlänge) = {(x_min, x_max, float(abs((x_range[1]-x_range[0]))))}")
    print(f"----(min(y), max(y), Kantenlänge) = {(y_min, y_max, float(abs((y_range[1]-y_range[0]))))}")
    print(f"----(min(z), max(z), Kantenlänge) = {(z_min, z_max, float(abs((z_range[1]-z_range[0]))))}")
    print()

    if "t" and "rho" in df.columns:
        if np.unique(df["t"].to_numpy()).any() != 1:
            t_range = np.unique(df["t"].to_numpy())
            rho_range = np.unique(df["rho"].to_numpy())
            if len(t_range) > 1 and len(rho_range) > 1:
                t_min, t_max = float(min(t_range)), float(max(t_range))
                rho_min, rho_max = float(min(rho_range)), float(max(rho_range))
                print(f"----(min(t), max(t), Kantenlänge) = {(t_min, t_max, float(abs((t_range[1]-t_range[0]))))}")
                print(f"----(min(rho), max(rho), Kantenlänge) = {(rho_min, rho_max, float(abs((rho_range[1]-rho_range[0]))))}")
                print()
        
    # ###################################################################################
    # Plots
    # ###################################################################################

    # Auswahl des richtigen Dataframes für den Plot
    if plot_energy_axis in ["px", "py", "pz"]:
        df_plots = df_mme
    else:
        df_plots = df

    # --------------------------------------------------------------------------------------
    # Filterung des Dataframes
    # --------------------------------------------------------------------------------------
    if filter_df:

        filter_col = get_cfg("filter_col", required=True)
        filter_values = get_cfg("filter_values", None)
        filter_min = get_cfg("filter_min", None)
        filter_max = get_cfg("filter_max", None)
        filter_atol = get_cfg("filter_atol", 1e-8)

        df_plots = plot.filter_df(df_plots, filter_col, filter_values, filter_min, filter_max, filter_atol)


    # -----------------------------------------------------------------------------------
    # 2D - Sliderpolts
    # -----------------------------------------------------------------------------------
    if plot_2Dplots:

        # Benötigt bei Pfad-Gittern
        a_coeffs = get_cfg("a_coeffs", None)
        b_coeffs = get_cfg("b_coeffs", None)
        modeltype_path = get_cfg("modeltype_path", None)
        symmetry = get_cfg("symmetry", 1)
        no_a0 = get_cfg("no_a0", False)
        p_order = get_cfg("p_order", 0)
        f_order = get_cfg("f_order", 0)
        l_order = get_cfg("l_order", 0)
        k_order = get_cfg("k_order", 0)
        p1_order = get_cfg("p1_order", 0)
        p2_order = get_cfg("p2_order", 0)
        p3_order = get_cfg("p3_order", 0)

        plot_model = get_cfg("plot_model", False)
        axis_2D = get_cfg("axis_2D", required=True)
        nk_model = get_cfg("nk_model", required=True)
        error = get_cfg("error", False)
        
        orders = (p_order, f_order, l_order, k_order, p1_order, p2_order, p3_order)
        print(f"-- Ordnung = {orders}")

        # Laden der Coeffs
        try:
            coeffs = np.array(model.model_load_txt(p_str, n_str, datlabel, f"coeffs_{plot_energy_axis}", modeltype))
        except:
            coeffs = None
        # Plot
        plot.model_2Dplots_xyz(axis_2D, plot_energy_axis, df_plots, modeltype, coeffs, nk_model, orders, plot_model, symmetry, error, coord_system, modeltype_path, no_a0, a_coeffs, b_coeffs)
    
    # -----------------------------------------------------------------------------------
    # 3D - Sliderpolts
    # -----------------------------------------------------------------------------------
    if plot_3Dplots:

        grid_type = get_cfg("grid_type", required=True)
        axis_3D = get_cfg("axis_3D", required=True)
        

        plot.model_3Dsurface(axis_3D, df_plots, plot_energy_axis, coord_system, grid_type)

    # -----------------------------------------------------------------------------------
    # 4D-Plots: Plot in 3D + Farbachse
    # -----------------------------------------------------------------------------------
    if plot_4Dplots:

        plot_titel = get_cfg("plot_titel", "")
        black_plot = get_cfg("black_plot", False)
        plot_cube = get_cfg("plot_cube", False)

        plot.model_4Dplots(p, df_plots, (axes[0], axes[1], axes[2], plot_energy_axis), plot_titel, black=black_plot, activate_plot_cube=plot_cube)

    # -----------------------------------------------------------------------------------
    # Gradienten
    # -----------------------------------------------------------------------------------
    # Plot des Gradienten und der Krümmung
    if plot_gradient:

        step = get_cfg("step", required=True)

        plot.model_plot_gradient(df, (axes[0], axes[1], axes[2], plot_energy_axis), step)
    if plot_curv:

        step = get_cfg("step", required=True)

        plot.model_plot_gradient(df, (axes[0], axes[1], axes[2], f"grad_{plot_energy_axis}"), step)

    # -----------------------------------------------------------------------------------
    # Plot der Fehler für verschiedene Ordnungen
    # -----------------------------------------------------------------------------------
    # 2D-Plot
    if plot_errors_2D:

        axis1 = get_cfg("axis1", required=True)
        max_error_2D = get_cfg("max_error_2D", None)
        thz_range_2D = get_cfg("thz_range_2D", required=True)
        
        if thz_range_2D:
            df_errors_thz = model.model_load_df(p_str, n_str, datlabel, f"errors_thz_{plot_energy_axis}", modeltype)
            plot.model_errors(axis1, df_errors_thz, f"{plot_energy_axis}", modeltype, max_error=max_error_2D, thz_range=thz_range_2D)
        else:
            df_errors = model.model_load_df(p_str, n_str, datlabel, f"errors_{plot_energy_axis}", modeltype)
            plot.model_errors(axis1, df_errors, f"{plot_energy_axis}", modeltype, max_error=max_error_2D, thz_range=thz_range_2D)
    
    # 3D-Plot
    if plot_errors_3D:

        axis1_3D = get_cfg("axis1_3D", required=True)
        axis2_3D = get_cfg("axis2_3D", required=True)
        max_error_3D = get_cfg("max_error_3D", None)
        thz_range_3D = get_cfg("thz_range_3D", required=True)

        if thz_range_3D:
            df_errors_thz = model.model_load_df(p_str, n_str, datlabel, f"errors_thz_{plot_energy_axis}", modeltype)
            plot.model_errors_3D(axis1_3D, axis2_3D, df_errors_thz, f"{plot_energy_axis}", modeltype, max_error=max_error_3D, thz_range=thz_range_3D)
        else:
            df_errors = model.model_load_df(p_str, n_str, datlabel, f"errors_{plot_energy_axis}", modeltype)
            plot.model_errors_3D(axis1_3D, axis2_3D, df_errors, f"{plot_energy_axis}", modeltype, max_error=max_error_3D, thz_range=thz_range_3D)
