import numpy as np
import matplotlib.pyplot as plt

import lib.qe_model_calc as model
import lib.qe_model_path as path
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

    # Parameter der Gitter- und Ordnerdefinition
    k0 = get_cfg("k0", required=True)
    n_cfg = get_cfg("n", required=True)
    p_cfg = get_cfg("p", required=True)
    datlabel = get_cfg("datlabel", required=True)
    modeltype = get_cfg("modeltype", required=True)
    coord_system = get_cfg("coord_system", required=True)
    point = get_cfg("point", required=True)
    model_energy = get_cfg("model_energy", required=True)
    model_axis = get_cfg("model_axis", required=True)

    # Parameter der Iteration
    x_order_0 = get_cfg("x_order_0", required=True)
    y_order_0 = get_cfg("y_order_0", required=True)
    z_order_0 = get_cfg("z_order_0", required=True)
    no_a0_0 = get_cfg("no_a0_0", required=True)
    plot_nk_model_0 = get_cfg("plot_nk_model_0", required=True)
    plot_path_0 = get_cfg("plot_path_0", required=True)
    calc_path_0 = get_cfg("calc_path_0", required=True)

    delta = get_cfg("delta", required=True)
    n_grid = get_cfg("n_grid", required=True)
    path_step = get_cfg("path_step", 0)
    
    alpha = get_cfg("alpha", 0.1)
    plot_grid = get_cfg("plot_grid", required=True)
    path_grid = get_cfg("path_grid", required=True)
    calc_dft = get_cfg("calc_dft", required=True)
    load_new_csv = get_cfg("load_new_csv", required=True)

    x_order_1 = get_cfg("x_order_1", required=True)
    y_order_1 = get_cfg("y_order_1", required=True)
    z_order_1 = get_cfg("z_order_1", required=True)
    no_a0_1 = get_cfg("no_a0_1", required=True)
    plot_nk_model_1 = get_cfg("plot_nk_model_1", required=True)
    plot_path_1 = get_cfg("plot_path_1", required=True)
    calc_path_1 = get_cfg("calc_path_1", required=True)

    # Parameter für weitere Plots
    plot_data = get_cfg("plot_data", False)
    energy_4D = get_cfg("energy_4D", required=True)
    plot_titel = get_cfg("plot_titel", "")
    black_plot = get_cfg("black_plot", False)
    plot_path_both = get_cfg("plot_path_both", False)
    
    # Parameter zur finalen Analyse
    final_analysis_point1= get_cfg("final_analysis_point1", False)
    final_analysis_point2 = get_cfg("final_analysis_point2", False)
    calc_point_2A_2B = get_cfg("calc_point_2A_2B", False)
    
    # Umrechnung der Parameter n und p in arrays und strings
    n, n_str = model.change_parameter_pn(n_cfg)
    p, p_str = model.change_parameter_pn(p_cfg)

    # Wahl des Koordinatensystems
    if coord_system == "xyz":
        axes = ("x", "y", "z")
    elif coord_system == "xyz_scaled":
        axes = ("x_scaled", "y_scaled", "z_scaled")
    elif coord_system == "path":
        axes = ("t", "rho", "phi")
    else:
        raise ValueError(f"Falsche Wahl des Koordinatensystems: {coord_system}. Verfügbar:\n xyz\n xyz_scaled\n path")
    
    # Definition für Dateien- und Ordernamen
    if path_step == 0:
        datlabel_0 = datlabel
        datlabel_1 = datlabel + f"_path1"
    else:
        datlabel_0 = datlabel + f"_path{path_step}"
        datlabel_1 = datlabel + f"_path{path_step+1}"
    
    # Laden des Dataframes datlabel_0
    df = model.model_load_df(p_str, n_str, datlabel_0, "df", modeltype)
    
    # ###################################################################################
    # 1. Fit entlang des Minimums des Gitters aus datlabel_0
    # ###################################################################################

    if calc_path_0:

        filter_intersection_0 = get_cfg("filter_intersection_0", False)
        filter_tol_0 = get_cfg("filter_tol_0", 1e-6)
        cut_energy_0 = get_cfg("cut_energy_0", None)
        
        print()
        print(f"Fit im Gitter datlabel={datlabel_0}:")

        # -------------------------------------------------------------------------------
        # Zuschnitt des Dataframes auf das Minimum entlang der Achse model_axis
        # -------------------------------------------------------------------------------
        df_mins_0 = path.load_cut_df_to_min(point, df, model_axis, model_energy, filter_intersection_0, filter_tol_0, cut_energy_0)

        # -------------------------------------------------------------------------------
        # Fit: Lösung der linearen Gleichungssysteme
        # -------------------------------------------------------------------------------
        coeffs_0 = path.path_solve_LS(df_mins_0, point, model_axis, x_order_0, y_order_0, z_order_0, coord_system, no_a0=no_a0_0)
        # -------------------------------------------------------------------------------
        # Speichern der Koeffizienten und der Minima
        # -------------------------------------------------------------------------------
        # Speichern der Koeffizienten und deren Indizes in Ordner von datlabel_1
        df_coeffs = path.coeffs_to_df(coeffs_0, x_order_0, y_order_0, z_order_0)
        print(f"Koeffizieten:\n {df_coeffs}")
        model.model_save_csv(df_coeffs, p_str, n_str, datlabel_1, f"coeffs_{path_step}", modeltype, index=False)

        # Speichern des Minima-Dataframes in Ordner von datlabel_1
        model.model_save_csv(df_mins_0, p_str, n_str, datlabel_1, f"mins_{path_step}", modeltype, index=False)

        # -------------------------------------------------------------------------------
        # Plot des Fits
        # -------------------------------------------------------------------------------
        if plot_path_0:
            # Plot der Datenpunkte
            path.path_4Dplots(p, df_mins_0, (axes[0], axes[1], axes[2], energy_4D), plot_titel, black=black_plot)

            # Plot des Pfad-Modells
            pmax = np.max(p[0])
            if coord_system == "xyz_scaled":
                plot_min = -1
                plot_max = 1
            else:
                plot_min = -pmax
                plot_max = pmax
            plot_range = np.linspace(plot_min, plot_max, plot_nk_model_0)
            xyz = path.load_curve_model(point, x_order_0, y_order_0, z_order_0, plot_range, coeffs_0, no_a0=no_a0_0)
            
            path.path_4Dplots(p, df_mins_0, (axes[0], axes[1], axes[2], energy_4D), plot_titel, black=True, path=xyz)

    # ###################################################################################
    # 2. Definition des neuen Gitters entlang des Pfades
    # ###################################################################################

    if path_grid:
        if not calc_path_0:
            raise ValueError(f"calc_path_0={calc_path_0} - Zur Definition des neuen Gitters wird der Fit entlang des Minimums des Gitters aus calc_path_0 benötigt. - benötige calc_path_0=True")
        k_grid, k_grid_center, coords, t_grid = path.load_grid_for_fit(point, model_axis, df, delta, n_grid, x_order_0, y_order_0, z_order_0, coeffs_0, no_a0_0, k0)
        print(f"Anzahl der Datenpunkte: {np.shape(coords)[0]}")

        # Plot der Gitter
        if plot_grid:
            path.plot_path_kgrid(k_grid_center, df, plot_titel, alpha=alpha)
    
    # ###################################################################################
    # 3. Berechnung des neuen Gitters in QE
    # ###################################################################################
    if calc_dft:

        bandnumbers = get_cfg("bandnumbers", required=True)

        if not path_grid:
            raise ValueError(f"path_grid={path_grid} - Die Definition des neuen Gitters entlang des Pfades muss aktiv sein. - benötige path_grid=True")
        model.model_calc(coords, p_str, n_str, datlabel_1, enable_logging=True)
        # Auslesen der xml-Datei und speichern als Pandas-Dataframe
        df_original, df = model.model_xml_to_df(k0, p_str, n_str, k_grid_center, datlabel_1, bandnumbers=bandnumbers, t_grid=t_grid)
        # Dataframe speichern
        model.model_save_csv(df_original, p_str, n_str, datlabel_1, "df_original", modeltype)
        model.model_save_csv(df, p_str, n_str, datlabel_1, "df", modeltype)

    # ###################################################################################
    # 4. Laden des Dataframes
    # ###################################################################################
    if load_new_csv:
        df = model.model_load_df(p_str, n_str, datlabel_1, "df", modeltype)

    # ###################################################################################
    # 5. Fit entlang der Minima des Gitters aus datlabel_1
    # ###################################################################################
    
    if calc_path_1:

        filter_intersection_1 = get_cfg("filter_intersection_1", False)
        filter_tol_1 = get_cfg("filter_tol_1", 1e-6)
        cut_energy_1 = get_cfg("cut_energy_1", None)
        
        print()
        print(f"Fit im Gitter datlabel={datlabel_1}:")

        # -------------------------------------------------------------------------------
        # Zuschnitt des Dataframes auf das Minimum entlang der Achse model_axis
        # -------------------------------------------------------------------------------
        df_mins_1 = path.load_cut_df_to_min(point, df, model_axis, model_energy, filter_intersection_1, filter_tol_1, cut_energy_1)

        # -------------------------------------------------------------------------------
        # Fit: Lösung der linearen Gleichungssysteme
        # -------------------------------------------------------------------------------
        coeffs_1 = path.path_solve_LS(df_mins_1, point, model_axis, x_order_1, y_order_1, z_order_1, coord_system, no_a0=no_a0_1)

        # -------------------------------------------------------------------------------
        # Speichern der Koeffizienten und der Minima
        # -------------------------------------------------------------------------------
        # Speichern der Koeffizienten und deren Indizes in Ordner von datlabel_1
        df_coeffs = path.coeffs_to_df(coeffs_1, x_order_1, y_order_1, z_order_1)
        print("Koeffizieten:")
        print(df_coeffs)
        model.model_save_csv(df_coeffs, p_str, n_str, datlabel_1, f"coeffs_{path_step+1}", modeltype, index=False)

        # Speichern des Minima-Dataframes in Ordner von datlabel_1
        model.model_save_csv(df_mins_1, p_str, n_str, datlabel_1, f"mins_{path_step+1}", modeltype, index=False)

        # -------------------------------------------------------------------------------
        # Plot des Fits
        # -------------------------------------------------------------------------------
        if plot_path_1:

            # Plot der Datenpunkte
            path.path_4Dplots(p, df_mins_1, (axes[0], axes[1], axes[2], energy_4D), plot_titel, black=black_plot)

            # Plot des Pfad-Modells
            pmax = np.max(p[0])
            if coord_system == "xyz_scaled":
                plot_min = -1
                plot_max = 1
            else:
                plot_min = -pmax
                plot_max = pmax
            plot_range = np.linspace(plot_min, plot_max, plot_nk_model_1)
            xyz = path.load_curve_model(point, x_order_1, y_order_1, z_order_1, plot_range, coeffs_1, no_a0=no_a0_1)
            
            path.path_4Dplots(p, df_mins_1, (axes[0], axes[1], axes[2], energy_4D), plot_titel, black=True, path=xyz)

    # ###################################################################################
    # weitere Plots
    # ###################################################################################
    
    # -----------------------------------------------------------------------------------
    # Plot der Daten zusammen mit einem Plot des Pfades
    # -----------------------------------------------------------------------------------
    if plot_data:

        plot_thz_cut_diff = get_cfg("plot_thz_cut_diff", False)
        
        if plot_thz_cut_diff:

            plot_cut_value = get_cfg("plot_cut_value", required=True)

            df_plot = df[(df[f"{energy_4D}"] < plot_cut_value)]
        else:
            df_plot = df
        path.path_4Dplots(p, df_plot, (axes[0], axes[1], axes[2], energy_4D), plot_titel, black=black_plot)
    
    # -----------------------------------------------------------------------------------
    # Plot der Pfade
    # -----------------------------------------------------------------------------------
    if plot_path_both:
        # Laden der Koeffizienten
        df_coeffs_0 = model.model_load_df(p_str, n_str, datlabel_1, f"coeffs_{path_step}", modeltype)
        df_coeffs_1 = model.model_load_df(p_str, n_str, datlabel_1, f"coeffs_{path_step+1}", modeltype)

        coeffs_0 = [np.array(df_coeffs_0["coeffs_x"]), np.array(df_coeffs_0["coeffs_y"]), np.array(df_coeffs_0["coeffs_z"])]
        if no_a0_0:
            coeffs_0 = [arr[:-1] for arr in coeffs_0]

        coeffs_1 = [np.array(df_coeffs_1["coeffs_x"]), np.array(df_coeffs_1["coeffs_y"]), np.array(df_coeffs_1["coeffs_z"])]
        if no_a0_1:
            coeffs_1 = [arr[:-1] for arr in coeffs_1]

        # Laden der Dataframes
        df_mins_0 = model.model_load_df(p_str, n_str, datlabel_1,  f"mins_{path_step}", modeltype)
        df_mins_1 = model.model_load_df(p_str, n_str, datlabel_1,  f"mins_{path_step+1}", modeltype)

        # Plot der Pfad-Modelle
        pmax = np.max(p[0])
        if coord_system == "xyz_scaled":
            plot_min = -1
            plot_max = 1
        else:
            plot_min = -pmax
            plot_max = pmax
        plot_range = np.linspace(plot_min, plot_max, plot_nk_model_0)

        xyz_0 = path.load_curve_model(point, x_order_0, y_order_0, z_order_0, plot_range, coeffs_0, no_a0=no_a0_0)
        xyz_1 = path.load_curve_model(point, x_order_1, y_order_1, z_order_1, plot_range, coeffs_1, no_a0=no_a0_1)
        
        path.path_4Dplots_both(p, df_mins_0, df_mins_1, (axes[0], axes[1], axes[2], energy_4D), plot_titel, path_0=xyz_0, path_1=xyz_1)

    # -----------------------------------------------------------------------------------
    # Energien im THz-aktiven Bereich
    # -----------------------------------------------------------------------------------
    
    if final_analysis_point2:

        plot_analysis_point2 = get_cfg("plot_analysis_point2", required=True)
        cut_value_diff = get_cfg("cut_value_diff", required=True)
        cut_value_bands = get_cfg("cut_value_bands", required=True)

        df_thz_32, p_neu = path.path_final_analysis_point2(df, cut_value_diff, cut_value_bands, plot_analysis_point2)
        datlabel_2 = datlabel + f"_path{path_step+2}"
        # Speichern des um 3/2 erweiterten THz-aktiven Bereichs
        if p_neu is not None and df_thz_32 is not None:
            n_neu = (1,2,3) # nur für Ordner-Bezeichnung; irrelevant für das Gitter
            n_neu, n_str_neu = model.change_parameter_pn(n_neu)
            p_neu, p_neu_str = model.change_parameter_pn(p_neu)
            model.model_save_csv(df_thz_32, p_neu_str, n_str_neu, datlabel_2, "df", modeltype)
            print(" n=(1,2,3)")

    if calc_point_2A_2B:
        if not calc_path_0:
            raise ValueError(f"calc_path_0={calc_path_0} - Zur numerischen Berechnung des Schnittpunktes von Punkt 2A und 2B werden die Koeffizienten des Pfades aus calc_path_0 benötigt. - benötige calc_path_0=True")
        
        plot_2A_2B = get_cfg("plot_2A_2B", required=True)
        
        # Numerische Berechnung und Plot des Schnittpunktes
        path.calc_point_2A_2B(coeffs_0, point, x_order_0, y_order_0, z_order_0, no_a0_0, k0, plot_2A_2B)

    if final_analysis_point1:

        plot_analysis_point1 = get_cfg("plot_analysis_point1", required=True)
        cut_value_diff = get_cfg("cut_value_diff", required=True)
        cut_value_bands = get_cfg("cut_value_bands", required=True)

        df_thz_32, p_neu = path.path_final_analysis_point1(df, cut_value_diff, cut_value_bands, plot_analysis_point1)