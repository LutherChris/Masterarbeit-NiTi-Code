import os
import os.path
import numpy as np
import pandas as pd
from itertools import product
import matplotlib.pyplot as plt

import lib.qe_model_calc as model
import lib.config as config
from lib.plot_config import PLOT_SETTINGS

# --------------------------------------------------------------------------------------

def run(cfg):

    # Laden der Plot-Einstellungen aus plot_config.py
    plt.rcParams.update(PLOT_SETTINGS)
    df = None
    df_mme = None

    def get_cfg(parameter, default=None, required=False):
        if hasattr(cfg, parameter):
            return getattr(cfg, parameter)
        if required:
            raise ValueError(f"Pflicht-Parameter '{parameter}' fehlt in der Konfiguration!")
        print(f"Optionaler Parameter '{parameter}' fehlt: Setze Standard: {default}")
        return default

    # ###################################################################################
    # Einige Pflichtparameter
    # ###################################################################################

    # Hauptparameter
    plot_grid = get_cfg("plot_grid", False)
    calc_dft = get_cfg("calc_dft", False)
    calc_mme = get_cfg("calc_mme", False)
    analysis = get_cfg("analysis", False)
    load_csv = get_cfg("load_csv", False)
    calc_model = get_cfg("calc_model", False)
    calc_kubo = get_cfg("calc_kubo", False)

    # Gitter und Ordner - Pflichtparameter
    k0 = get_cfg("k0", required=True)
    p_cfg = get_cfg("p", required=True)
    n_cfg = get_cfg("n", required=True)
    datlabel = get_cfg("datlabel", required=True)
    grid_type = get_cfg("grid_type", required=True)
    coord_system = get_cfg("coord_system", required=True)
    modeltype = get_cfg("modeltype", "out-data") # Ordner, wenn keine Modellierung stattfindet
    
    # Sonstige Optionalen Parameter
    decimals = get_cfg("decimals", 12)

    # Sonstige Parameter
   
    a_coeffs = get_cfg("a_coeffs", None)
    b_coeffs = get_cfg("b_coeffs", None)
    
    # ###################################################################################
    # Hilfsfunktionen
    # ###################################################################################

    def make_grid(p, n):
        """
        - Generierung der Gitter, je nachdem welche Form und ob es rotiert wird
        - Rotation des Gitters für bestimmte Gittertypen (optional)
        - Plotten des Gitters (optional)
        """
        print(f"Generierung des Gitters: grid_type={grid_type}")

        rotation = get_cfg("rotation", False)

        if rotation:
            u_axis = get_cfg("u_axis", required=True)
            a_axis = get_cfg("a_axis", required=True)

        # -------------------------------------------------------------------------------
        # Festlegung des Gitters durch Parameter grid_type und entsprechende Funktionsvariablen; optionale Rotation für bestimmte Gittertypen
        # -------------------------------------------------------------------------------
        if grid_type == "regular":
            print("----> kartesisches Gitters")
            k_grid, k_grid_center, coords, dV_list = model.regular_grid(k0, p, n, decimals=decimals)
            t_grid, v_grid = None, None
            if rotation:
                print("----> Rotation des Gitters:")
                k_grid, coords = model.rotation_grid(k_grid_center, k0, u_axis, a_axis, decimals=decimals)

        elif grid_type == "cylindrical":
            print("----> zylindrisches Gitter")

            z_axis = get_cfg("z_axis", required=True)
            phi_sym = get_cfg("phi_sym", 1)
            n_phi_min = get_cfg("n_phi_min", 2)
            R_dense = get_cfg("R_dense", None)
            r_sigma = get_cfg("r_sigma", None)
            base_weight = get_cfg("base_weight", 0.25)

            k_grid, k_grid_center, coords, dV_list = model.cylindrical_grid(k0, z_axis, p, n, phi_sym, n_phi_min, R_dense, r_sigma, base_weight, decimals=decimals)
            t_grid, v_grid = None, None
            if rotation:
                raise ValueError(f"Achtung: Rotation funktioniert nicht in diesem Gitter!")
            
        elif grid_type == "path":
            print("----> Polar-Gitter entlang des Pfades")

            modeltype_path = get_cfg("modeltype_path", required=True)
            a_coeffs = get_cfg("a_coeffs", required=True)
            b_coeffs = get_cfg("b_coeffs", required=True)
            path_phi_sym = get_cfg("path_phi_sym", 1)
            path_n_phi_min = get_cfg("path_n_phi_min", None)
            non_equidistant = get_cfg("non_equidistant", None)
            path_rho_dense = get_cfg("path_rho_dense", None)
            path_rho_sigma = get_cfg("path_rho_sigma", None)
            path_base_weight = get_cfg("path_base_weight", 0.25)
            path_no_rho0 = get_cfg("path_no_rho0", False)

            k_grid, k_grid_center, coords, t_grid, dV_list = model.path_grid(modeltype_path, k0, p, n, a_coeffs, b_coeffs, path_phi_sym, path_n_phi_min, non_equidistant, path_rho_dense, path_rho_sigma, path_base_weight, path_no_rho0, decimals=decimals)
            v_grid = None
            if rotation:
                raise ValueError(f"Achtung: Rotation funktioniert nicht in diesem Gitter!")
            
        elif grid_type == "path_grid_semi_regular":
            print("----> Gitter entlang des Pfades aus verschobenen Pfaden")

            modeltype_path = get_cfg("modeltype_path", required=True)
            a_coeffs = get_cfg("a_coeffs", required=True)
            b_coeffs = get_cfg("b_coeffs", required=True)

            k_grid, k_grid_center, coords, t_grid, v_grid, dV_list = model.path_grid_semi_regular(modeltype_path, k0, p, n, a_coeffs, b_coeffs, decimals=decimals)
            if rotation:
                raise ValueError(f"Achtung: Rotation funktioniert nicht in diesem Gitter!")
            
        elif grid_type == "path_grid_2B":
            print("----> Gitter für Punkt 2B")

            a_coeffs = get_cfg("a_coeffs", required=True)
            path_phi_sym = get_cfg("path_phi_sym", 1)
            path_phi_sigma = get_cfg("path_phi_sigma", None)
            path_rho_sigma = get_cfg("path_rho_sigma", None)
            path_rho_sigmaB = get_cfg("path_rho_sigmaB", None)
            path_no_rho0 = get_cfg("path_no_rho0", False)

            k_grid, k_grid_center, coords, t_grid, dV_list = model.path_grid_2B(k0, p, n, a_coeffs, path_phi_sym, path_phi_sigma, path_rho_sigma, path_rho_sigmaB, path_no_rho0, decimals=decimals)
            v_grid = None
            if rotation:
                raise ValueError(f"Achtung: Rotation funktioniert nicht in diesem Gitter!")
            
        else:
            raise ValueError(f"Folgende grid_type sind momentan möglich:\n regular\n cylindrical\n path\n path_grid_semi_regular\n path_grid_2B")
        
        # -------------------------------------------------------------------------------
        # Plot des Gitters
        # -------------------------------------------------------------------------------
        if plot_grid:

            plot_u = get_cfg("u", None)
            plot_a = get_cfg("a", None)
            plot_v = get_cfg("v", None)
            plot_R = get_cfg("R", None)
            plot_r = get_cfg("r", None)
            plot_phi_steps = get_cfg("phi_steps", None)

            # Unterscheidung für verschiedene Titel
            if rotation:
                model.plot_grid(k_grid, k0, "k-Gitter (skaliert); gedreht", plot_u, plot_R, plot_a, plot_r, plot_v, plot_phi_steps)
            else:
                model.plot_grid(k_grid, k0, "k-Gitter für QE (skaliert)", plot_u, plot_R, plot_a, plot_r, plot_v, plot_phi_steps)
            model.plot_grid(k_grid_center, k0, "k-Gitter im Koordinatenursprung \{x,y,z\} (skaliert)", plot_u, plot_R, plot_a, plot_r, plot_v, plot_phi_steps, center_grid=True)
        print(f"Gitter erfolgreich definiert!")
        return k_grid, k_grid_center, coords, t_grid, v_grid, dV_list

    def make_analysis_energy(p, p_str, n_str, k_grid_center, t_grid, v_grid, dV_list, bandnumbers, pca, find_intersection):
        """
        - Lade Daten aus der Ausgabe-Dateie der QE-Berechnung 
            df:     xml-file für die Energieberechnung
        - Koordinatentransformationen (optional)
            Skalierung des Gitters
            Transformation des Gitters in Pfadvektoren
        - Hauptkomponentenanalyse der Energie (optional)
        - Entfernung von 0-Werten aus den Daten (optional)
        - Zuschneiden der Daten auf den THz-aktiven Bereich (optional)
        """
        print("----> Analyse der Energien")
        # -------------------------------------------------------------------------------
        # Lade Daten aus der Ausgabe-Dateie der QE-Berechnung + Speicherung
        # -------------------------------------------------------------------------------
        print("----> Lade Daten aus xml-File und speichere als Dataframe (Energie)")
        df_original, df = model.model_xml_to_df(k0, p_str, n_str, k_grid_center, datlabel, bandnumbers, t_grid, v_grid, dV_list)
    
        # Speichern
        model.model_save_csv(df_original, p_str, n_str, datlabel, "df_original", modeltype)

        # -------------------------------------------------------------------------------
        # Koordinatentransformationen (automatisch)
        # -------------------------------------------------------------------------------
        # Skalierung des Gitters
        if coord_system == "xyz_scaled":
            print("----> Skalierung des Gitters im Koordinatenursprung auf [-1,1]")
            df = model.scale_grid(df, k_grid_center, p, grid_type)

        # Transformation des Gitters in Pfadvektoren, wenn grid_type kein Pfadgitter ist.
        if (coord_system == "path") and (grid_type != "path") and (grid_type != "path_grid_semi_regular") and (grid_type != "path_grid_2B"):
            print("----> Transformation des Gitters in Pfadkoordinaten")

            coord_basis_path_transformation = get_cfg("coord_basis_path_transformation", required=True)

            if coord_basis_path_transformation == "xyz_scaled":
                df = model.scale_grid(df, k_grid_center, p, grid_type)

            modeltype_path = get_cfg("modeltype_path", required=True)
            a_coeffs = get_cfg("a_coeffs", required=True)
            b_coeffs = get_cfg("b_coeffs", required=True)
            bounds = get_cfg("bounds", (-2, 2))
            tol = get_cfg("tol", 1e-7)
            xatol = get_cfg("xatol", 1e-8)

            df = model.path_transformation(df, a_coeffs, b_coeffs, modeltype_path, coord_basis_path_transformation, bounds, tol, xatol)

        # -------------------------------------------------------------------------------
        # Hauptkomponentenanalyse (optional) ; funktioniert nur im regular-Gitter
        # -------------------------------------------------------------------------------
        if pca:
            energy_pca = get_cfg("energy_pca", required=True)
 
            if grid_type == "regular":
                print(f"----> Hauptkomponentenanalyse von {energy_pca}")
                # Berechnung des Gradienten und Krümmung
                df = model.model_gradient(df, energy_pca)
                df = model.model_gradient(df, f"grad_{energy_pca}")
                # Hauptkomponentenanalyse
                model.model_PCA(df, energy_pca)
                model.model_mean_curv(df, energy_pca)
            else:
                raise ValueError("Hauptkomponentenanalyse kann nur in karteschen Gittern berechnet werden.")
                               
        # -------------------------------------------------------------------------------
        # Berechnung des Schnittpunktes (optional)
        # -------------------------------------------------------------------------------
        if find_intersection:
            print("----> Berechnung des Schnittpunktes")
            intersect_point = get_cfg("intersect_point", required=True)
            model.model_find_intersect(df, intersect_point)

        # -------------------------------------------------------------------------------
        # Speichern
        # -------------------------------------------------------------------------------
        model.model_save_csv(df, p_str, n_str, datlabel, "df", modeltype)
        return df
        
    def make_analysis_mme(p_str, n_str, bandnumbers):
        """
         - Lade Daten aus den Ausgabe-Dateien der QE-Berechnung 
            df_mme: p_avg.dat-file der Impulselemente-Berechnung
        - Berechnung statistischer Größen für die Matrix-Elemente (optional)
        """
        # -------------------------------------------------------------------------------
        # Lade Daten aus den Ausgabe-Dateie der QE-Berechnung + Speicherung
        # -------------------------------------------------------------------------------
        print("----> Analyse der MME")
        # Prüfe, ob Daten der Matrix-Elemente vorliegen und falls ja, werden sie gelesen
        if os.path.exists(config.path_p_avg_copy(datlabel, p_str, n_str)):
            print("----> Lade Daten aus p_avg.dat und speichere als Dataframe (Matrix-Impuls-Elemente)")
            df_mme = model.mme_to_df(p_str, n_str, datlabel, bandnumbers=bandnumbers)
            # Speichern
            model.model_save_csv(df_mme, p_str, n_str, datlabel, "df_mme", modeltype)
        else:
            print("----> Es liegen keine Matrix-Impuls-Elemente als p_avg.dat vor!")
            df_mme = None

        return df_mme

    def make_merge_and_cut(df, p_str, n_str, df_mme, coord_system, cut_df_for_fit, no_000, mme_statistics):
        # -------------------------------------------------------------------------------
        # Matrix Elemente dem Dataframe der Energie hinzufügen
        # -------------------------------------------------------------------------------
        print("----> Hinzufügen der Matrix Elemente zum Dataframe der Energie")
        # Dataframe der Energie zur Sicherheit vorher speichern
        model.model_save_csv(df, p_str, n_str, datlabel, "df_energy", modeltype)
        df = model.merge_df_dfmme(df, df_mme)

        # -------------------------------------------------------------------------------
        # Entfernung von 0-Werten aus den Daten (optional)
        # -------------------------------------------------------------------------------
        if no_000:
            print(f"----> Entfernung von 0-Werte aus den Daten")
            df = model.model_cut_000(df, coord_system)

        # -------------------------------------------------------------------------------
        # Zuschneiden der Daten auf den THz-aktiven Bereich (optional)
        # -------------------------------------------------------------------------------
        if cut_df_for_fit: 
            print("----> Zuschneiden der Daten auf den THz-aktiven Bereich")

            cut_value_diff = get_cfg("cut_value_diff", required=True)
            cut_value_bands = get_cfg("cut_value_bands", required=True)
            complete_cut = get_cfg("complete_cut", required=True)

            df = model.model_cut_df_to_thz_range(df, cut_value_diff, cut_value_bands, coord_system, complete_cut)

        # -------------------------------------------------------------------------------
        # Berechnung statistischer Größen für die Matrix-Elemente (optional)
        # -------------------------------------------------------------------------------
        if mme_statistics:
            print("----> Berechnung statistische Größen der Matrix-Impuls-Elemente")

            df_key = get_cfg("df_key", required=True)

            model.mme_statistics(df, df_key)

        # -------------------------------------------------------------------------------
        # Speichern
        # -------------------------------------------------------------------------------
        model.model_save_csv(df, p_str, n_str, datlabel, "df", modeltype)

        return df

    def make_model(p_str, n_str, df, orders, energy_model, model_params):
        """       
        - Anpassung des (einzigen!) konstanten Koeffizienten (optional)
        - Speichern der Koeffizienten und deren Indizes
        - Auswertung des Modells auf dem Gitter
        - Berechnung der maximalen Fehler an den Gitterpunkten 
        """
        # -------------------------------------------------------------------------------
        # Modellierung
        # -------------------------------------------------------------------------------
        """
        Ist die Anzahl der Koeffizieten > max_coeffs, wird kein Modell berechnet. Der Parameter stop_loop wird von der Funktion model_solve_LS auf True gesetzt und np.nan wird zurückgegeben. Gilt Anzahl der Koeffizieten < max_coeffs,, wird die Loop-Schleife innerhalb model_solve_LS durchgeführt.
        """
        max_coeffs, no_a0, symmetry, ridgeCV, ridge_alphas, col_weighting, a0_correction, cut_value_diff, cut_value_bands = model_params

        coeffs, stop_loop = model.model_solve_LS(df, modeltype, energy_model, orders, symmetry, coord_system, no_a0, max_coeffs, ridgeCV=ridgeCV, ridge_alphas=ridge_alphas, col_weighting=col_weighting, a_coeffs=a_coeffs, b_coeffs=b_coeffs)

        if stop_loop:
            if (cut_value_diff is not None) and (cut_value_bands is not None):
                return np.nan, np.nan
            else:
                return np.nan, None
        else:
            # ---------------------------------------------------------------------------
            # Anpassung des (einzigen!) konstanten Koeffizienten (optional)
            # ---------------------------------------------------------------------------
            if a0_correction:
                coeffs = model.model_a0_correction(df, modeltype, energy_model, coeffs, orders, symmetry, no_a0, a_coeffs, b_coeffs)

            # ---------------------------------------------------------------------------
            # Speichern der Koeffizienten und deren Indizes
            # ---------------------------------------------------------------------------
            model.model_save_array(coeffs, p_str, n_str, datlabel, f"coeffs_{energy_model}", modeltype)
            
            # ---------------------------------------------------------------------------
            # Auswertung des Modells auf dem Gitter
            # ---------------------------------------------------------------------------
            df = model.model_use_on_grid(df, energy_model, modeltype, orders, coeffs, coord_system, symmetry, no_a0, a_coeffs, b_coeffs)
            model.model_save_csv(df, p_str, n_str, datlabel, "df", modeltype)
            
            # ---------------------------------------------------------------------------
            # Berechnung der maximalen Fehler an den Gitterpunkten
            # ---------------------------------------------------------------------------
            err = float(max(df[f"error_{energy_model}"]))

            if (cut_value_diff is not None) and (cut_value_bands is not None):
                # THz-Bedingung
                df_thz = df.copy()
                df_thz = df_thz.loc[(df_thz["diff"] < cut_value_diff) & (df_thz["band1"] < cut_value_bands) & (df_thz["band0"] > -cut_value_bands)]
                err_thz = float(df_thz[f"error_{energy_model}"].max()) if not df_thz.empty else np.nan
            else:
                err_thz = None
            
            return err, err_thz

    def make_kubo(df_mme, df_original, kubo_params, spin_degeneracy, bandnumbers, unit_cell_volume, lambdaP):

        # Dataframes der Energien und MME zusammenfügen
        df_merged = model.merge_df_dfmme(df_original, df_mme, bandnumbers)

        # Entfernung der \rho=0 Werte!
        if coord_system=="path":
            print(f"----> Entfernung von rho=0 aus den Daten")
            df_merged = model.model_cut_000(df_merged, "path")

        # Gewichte dem Dataframe hinzufügen
        df_merged = model.sigma_weights(df_merged, lambdaP=lambdaP, unit_cell_volume=unit_cell_volume)
        print(f"----> Gewichte dem Dataframe hinzugefügt")

        rows = []
        axis = ["px", "py", "pz"]

        # verschachtelte Schleifen über alle Parameter
        for omega, eta, temperature in product(*kubo_params):

            # Berechnung der Inter und Intrabandbeiträge zur Leitfähigkeit pro k-Punkt
            df_k = model.sigma_k_inter(omega, temperature, eta, df_merged, bandnumbers, unit_cell_volume, spin_degeneracy)   
            df_k = model.sigma_k_intra(omega, temperature, eta, df_k, bandnumbers, unit_cell_volume, spin_degeneracy)

            ## Leitfähigkeit pro Gitter, Anwendung der Gewichte
            sigma_inter, sigma_intra, sigma_inter_trace, sigma_intra_trace = model.sigma(df_k)
            
            ## Leitfähigkeit in Abhängigkeit der äußeren Parameter in einem DataFrame
            row = {"omega": omega, "eta": eta, "T": temperature, "sigma_inter_trace": sigma_inter_trace, "sigma_intra_trace": sigma_intra_trace}
            tensors = {"sigma_inter": sigma_inter, "sigma_intra": sigma_intra}
            for name, tensor in tensors.items():
                for i, a1 in enumerate(axis):
                    for j, a2 in enumerate(axis):
                        val = tensor[i, j]
                        row[f"{name}_{a1}{a2}_real"] = np.real(val)
                        row[f"{name}_{a1}{a2}_imag"] = np.imag(val)
            rows.append(row)
        df_sigma = pd.DataFrame(rows)

        # Wenn genau eine Kombination berechnet wurde, wird df_k ebendfalls zurückgegeben
        if len(rows) == 1:
            return df_sigma, df_k

        return df_sigma, None
    
    # ###################################################################################
    # Hauptteil
    # ###################################################################################
    print(f"Hauptpfad der Berechnung: main_directory={config.main_directory}")
      
    # Umrechnung der Parameter n und p in arrays und strings

    n, n_str = model.change_parameter_pn(n_cfg)
    p, p_str = model.change_parameter_pn(p_cfg)

    # -----------------------------------------------------------------------------------
    # Berechnung des Gitters
    # -----------------------------------------------------------------------------------

    k_grid, k_grid_center, coords, t_grid, v_grid, dV_list = make_grid(p, n)

    # -----------------------------------------------------------------------------------
    # Berechnung durch Quantum Espresso
    # -----------------------------------------------------------------------------------
    if calc_dft:
        print("scf und nscf-Berechnungen durch Quantum Espresso")
        model.model_calc(coords, p_str, n_str, datlabel, enable_logging=True)
        print("Alle scf und nscf-Berechnungen abgeschlossen!")
    
    if calc_mme:
        print("Berechnung der Matrix-Elemente")
        model.calc_mme(p_str, n_str, datlabel, enable_logging=True)
        print("Alle Berechnungen der Matrix-Elemente abgeschlossen!")

    # -----------------------------------------------------------------------------------
    # Analyse und Anpassung
    # -----------------------------------------------------------------------------------
    if analysis:
        print("Analyse und Anpassung")
        no_000 = get_cfg("no_000", False)
        cut_df_for_fit = get_cfg("cut_df_for_fit", False)
        pca = get_cfg("pca", False)
        mme_statistics = get_cfg("mme_statistics", False)
        find_intersection = get_cfg("find_intersection", False)
        bandnumbers = get_cfg("bandnumbers", required=True)
        
        df = make_analysis_energy(p, p_str, n_str, k_grid_center, t_grid, v_grid, dV_list, bandnumbers, pca, find_intersection)
        df_mme = make_analysis_mme(p_str, n_str, bandnumbers)
        if df_mme is not None:
            df = make_merge_and_cut(df, p_str, n_str, df_mme, coord_system, cut_df_for_fit, no_000, mme_statistics)
        print("Analyse und Anpassungen abgeschlossen!")

    # -----------------------------------------------------------------------------------
    # Laden der pandas-Dataframes
    # -----------------------------------------------------------------------------------
    if load_csv:
        print("Laden der Pandas Dataframes")
        df = model.model_load_df(p_str, n_str, datlabel, "df", modeltype)
        #print(df)

        path_p_avg = config.path_p_avg_copy(datlabel, p_str, n_str)
        if os.path.exists(path_p_avg):
            df_mme = model.model_load_df(p_str, n_str, datlabel, "df_mme", modeltype)
        else:
            print("----> Es liegt kein Dataframe mit den Matrixelementen vor!")
        print()
        print("Laden abgeschlossen!")

    # -----------------------------------------------------------------------------------
    # Modellierung
    # -----------------------------------------------------------------------------------
    if calc_model:
        print(f"Modellierung")

        if df is None: 
                    raise ValueError("Weder 'analysis' noch 'load_csv' ist aktiv – es liegt kein DataFrame 'df' vor!")

        modeltype = get_cfg("modeltype", required=True)
        symmetry = get_cfg("symmetry", 1)
        energy_model = get_cfg("energy_model", required=True)

        p_order_list = get_cfg("p_order_list", [0])
        f_order_list = get_cfg("f_order_list", [0])
        l_order_list = get_cfg("l_order_list", [0])
        k_order_list = get_cfg("k_order_list", [0])
        p1_order_list = get_cfg("p1_order_list", [0])
        p2_order_list = get_cfg("p2_order_list", [0])
        p3_order_list = get_cfg("p3_order_list", [0])

        no_a0 = get_cfg("no_a0", False)
        max_coeffs = get_cfg("max_coeffs", 3000)
        a0_correction = get_cfg("a0_correction", False)
        ridgeCV = get_cfg("ridgeCV", False)
        ridge_alphas = get_cfg("ridge_alphas", np.logspace(-6, 2, 9))
        col_weighting = get_cfg("col_weighting", True)
        save_errors = get_cfg("save_errors", False)

        cut_value_diff = get_cfg("cut_value_diff", None)
        cut_value_bands = get_cfg("cut_value_bands", None)
        
        print(f"----> Modeltyp: {modeltype} für Achse: {energy_model}")
        print(f"----> maximale Anzahl an Koeffizienten: {max_coeffs}")
        if (cut_value_diff is None) or (cut_value_bands is None):
            print("----> Die Parameter 'cut_value_diff', 'cut_value_bands' und 'complete_cut' zur Definition des THz-aktiven Bereichs sind nicht definiert: keine Auswertung der Fehler in diesem Bereich!")
        else:
            print("----> Definition des THz-aktiven Bereichs: diff<{cut_value_diff}, E0>-{cut_value_bands}, E1<{cut_value_bands}")

        orders_lists = [p_order_list, f_order_list, l_order_list, k_order_list, p1_order_list, p2_order_list, p3_order_list]

        params_model = [max_coeffs, no_a0, symmetry, ridgeCV, ridge_alphas, col_weighting, a0_correction, cut_value_diff, cut_value_bands]

        rows = []
        rows_thz = []
        # verschachtelte Schleifen über alle Ordnungen
        for p_order, f_order, l_order, k_order, p1_order, p2_order, p3_order in product(*orders_lists):
            orders = (p_order, f_order, l_order, k_order, p1_order, p2_order, p3_order)
            print(f"----> Ordnung = {orders}")
            err, err_thz = make_model(p_str, n_str, df, orders, energy_model, params_model)
            rows.append({
                "p_order": p_order,
                "f_order": f_order,
                "l_order": l_order,
                "k_order": k_order,
                "p1_order": p1_order,
                "p2_order": p2_order,
                "p3_order": p3_order,
                f"error_{energy_model}": err,
            })
            if err_thz is not None:
                rows_thz.append({
                    "p_order": p_order,
                    "f_order": f_order,
                    "l_order": l_order,
                    "k_order": k_order,
                    "p1_order": p1_order,
                    "p2_order": p2_order,
                    "p3_order": p3_order,
                    f"error_{energy_model}": err_thz,
                })

        # Anzahl der Koeffizienten
        len_coeffs = []
        for p_order, f_order, l_order, k_order, p1_order, p2_order, p3_order in product(*orders_lists):
            orders = (p_order, f_order, l_order, k_order, p1_order, p2_order, p3_order)
            A = model.load_model(modeltype, orders, [1], [1], [1], symmetry=symmetry, no_a0=no_a0, a_coeffs=a_coeffs, b_coeffs=b_coeffs)
            len_coeffs.append(np.shape(A)[1])

        # Erstelle pandas Dataframes
        df_errors = pd.DataFrame(rows)
        df_errors["len_coeffs"] = len_coeffs
        # Minima der Maximalfehler der Dataframes
        min_error = np.nanmin(np.array(df_errors[f"error_{energy_model}"]))
        print("Fehler an den Datenpunkten. Warnung: Die Fehler zwischen den Datenpunkten können größer sein!")
        print(f"Bester maximaler Fehler [eV]:\n{min_error:.4e}")
        if rows_thz:
            df_errors_thz = pd.DataFrame(rows_thz)
            df_errors_thz["len_coeffs"] = len_coeffs
            min_error_thz = np.nanmin(np.array(df_errors_thz[f"error_{energy_model}"]))
            print(f"Bester maximaler Fehler im THz-Bereich [eV]:\n{min_error_thz:.4e}")   
        else:
            df_errors_thz = None

        # -------------------------------------------------------------------------------
        # Speichern der Fehler als csv-Datei und Berechnung der Minima
        # -------------------------------------------------------------------------------

        if save_errors:
            model.model_save_csv(df_errors, p_str, n_str, datlabel, f"errors_{energy_model}", modeltype)
            if df_errors_thz is not None:
                model.model_save_csv(df_errors_thz, p_str, n_str, datlabel, f"errors_thz_{energy_model}", modeltype)
        print("Modellierung abgeschlossen!")
  
    # -----------------------------------------------------------------------------------
    # Berechnungen zur Kubo-Greenwood-Formel
    # -----------------------------------------------------------------------------------
    if calc_kubo:
        print("Berechnungen zur Kubo-Greenwood-Formel an jedem k-Punkt")

        if (df_mme is None): 
            raise ValueError("Weder 'analysis' noch 'load_csv' ist aktiv – es liegt kein DataFrame 'df_mme' vor!")
        # Energie-Daten in Hartree
        df_original = model.model_load_df(p_str, n_str, datlabel, "df_original", modeltype) 

        bandnumbers = get_cfg("bandnumbers", required=True)
        lambdaP = get_cfg("lambdaP", required=True)
        spin_degeneracy = get_cfg("spin_degeneracy", 2)
        unit_cell_volume = get_cfg("unit_cell_volume", required=True)
        omega_list = get_cfg("omega_list", required=True)
        eta_list = get_cfg("eta_list", required=True)
        t_list = get_cfg("t_list", required=True)

        kubo_params = [omega_list, eta_list, t_list]
        df_sigma, df_k = make_kubo(df_mme, df_original, kubo_params, spin_degeneracy, bandnumbers, unit_cell_volume, lambdaP)
        # Dataframe als csv-Datei speichern
        model.model_save_csv(df_sigma, p_str, n_str, datlabel, "df_sigma", modeltype)
        # Dataframe df_k als csv-Datei speicher, falls nur eine Kombination eta, omega, temperature berechnet wurde
        if df_k is not None:
            model.model_save_csv(df_k, p_str, n_str, datlabel, "df_sigma_k", modeltype)

        print("Berechnung zur Kubo-Greenwood-Formel abgeschlossen!")