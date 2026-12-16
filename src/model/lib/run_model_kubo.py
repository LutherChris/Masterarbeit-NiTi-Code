import numpy as np
import pandas as pd

import lib.qe_model_calc as model
import lib.qe_model_plot as plot

def run(cfg):

    def get_cfg(parameter, default=None, required=False):
        if hasattr(cfg, parameter):
            return getattr(cfg, parameter)
        if required:
            raise ValueError(f"Pflicht-Parameter '{parameter}' fehlt in der Konfiguration!")
        print(f"Optionaler Parameter '{parameter}' fehlt: Setze Standard: {default}")
        return default

    # Hauptparameter
    calc_kubo_macro = get_cfg("calc_kubo_macro", False)
    plot_kubo_macro = get_cfg("plot_kubo_macro", False)

    if calc_kubo_macro:
        print("Berechnung der makroskopischen Leitfähigkeit")

        p_list = get_cfg("p_list", required=True)
        n_list = get_cfg("n_list", required=True)
        datlabel_list = get_cfg("datlabel_list", required=True)
        epsilon_r = get_cfg("epsilon_r", required=True)
        drude_weight = get_cfg("drude_weight", None)
        calc_with_summed_sigma_tensor = get_cfg("calc_with_summed_sigma_tensor", False)
        N_points = len(p_list)
        modeltype_list = get_cfg("modeltype_list", ["out-data"] * N_points)

        # Laden der Sigma-DataFrames
        print("----> Lade Sigma-Dataframes")
        df_sigma_list = []
        for i in range(N_points):
            n, n_str = model.change_parameter_pn(n_list[i])
            p, p_str = model.change_parameter_pn(p_list[i])

            # Laden der Dataframes
            df_sigma = model.model_load_df(p_str, n_str, datlabel_list[i], "df_sigma", modeltype_list[i])
            for col in df_sigma.select_dtypes(include=["object", "string"]).columns:
                df_sigma[col] = df_sigma[col].apply(complex)
            df_sigma_list.append(df_sigma)

        # Parameter-Spalten
        param_cols = ["omega", "eta", "T"]
        # Sigma-Spalten
        sigma_cols = [c for c in df_sigma_list[0].columns if c not in param_cols]
        # Anzahl der Zeilen (Parameter-Kombinationen)
        N_params = len(df_sigma_list[0])

        print("----> Konsistenzcheck der Dataframes")
        # Prüfe, ob alle Dataframes gleich lang sind.
        for i in range(1, N_points):
            if N_params != len(df_sigma_list[i]):
                raise ValueError("Länge der Dataframes stimmen nicht überein!")

        # Prüfe, ob alle Parameter-Spalten der Dataframes identisch sind
        for i in range(1, N_points):
            if not np.allclose(df_sigma_list[0][param_cols], df_sigma_list[i][param_cols], rtol=1e-9, atol=1e-9):
                raise ValueError(f"Parameter (omega, eta, T) von Punkt {i+1} stimmten nicht mit Punkt 1 überein!")

        # Summe über alle sigma-Spalten
        print("----> Summe über alle Spalten")
        df_sigma_ges = df_sigma_list[0][param_cols].copy()
        df_sigma_ges[sigma_cols] = sum(df[sigma_cols] for df in df_sigma_list)

        omegas = df_sigma_ges["omega"].to_numpy()
        etas = df_sigma_ges["eta"].to_numpy()
        temps = df_sigma_ges["T"].to_numpy()
        
        # In (N, 3, 3)-Tensoren umwandeln
        if calc_with_summed_sigma_tensor:
            print("----> Berechnung der Spur nach Summe über alle Spalten")
            print(f"----> ACHTUNG: Bei der Multiplizität von Umgebungen aufgrund der Symmetrie müssten Symmetrie-Operationen berücksichtigt werden!")
            print(f"====> Beispiel der ersten Summe:")
            sigma_inters, sigma_intras = model.df_to_sigma_tensors(df_sigma_ges)
            print(f"Am Beispiel von: eta={etas[0]}, omega={omegas[0]}, T={temps[0]}")
            print("----> Sigma | Intra")
            print(f"      Realteil:\n{sigma_intras[0].real}")
            print(f"      Imaginärteil:\n{sigma_intras[0].imag}")
            print("----> Sigma | Inter")
            print(f"      Realteil:\n{sigma_inters[0].real}")
            print(f"      Imaginärteil:\n{sigma_inters[0].imag}")
        else:
            sigma_inters = df_sigma_ges["sigma_inter_trace"].to_numpy()
            sigma_intras = df_sigma_ges["sigma_intra_trace"].to_numpy()

        print("----> Berechnung makroskopischer Größen (Annahme: keine Transmission)")

        results_grid = []
        results_drude = []

        for i in range(N_params):
            sigma_inter = sigma_inters[i]
            sigma_intra = sigma_intras[i]
            omega = omegas[i]
            eta = etas[i]
            temperature = temps[i] 

            sigma_inter_trace, sigma_intra_trace, sigma_trace_grid, sigma_trace_drude = model.sigma_trace(sigma_inter, sigma_intra, drude_weight, eta, omega, calc_with_summed_sigma_tensor)

            # ----------------------------------------------------------------------------
            # Berücksichtigung des reinen Gitters
            # ----------------------------------------------------------------------------

            # Prozentualer Anteil der Interband-Beiträge im Gitter
            sigma_perc_grid = 100 * np.real(sigma_inter_trace) / np.real(sigma_trace_grid)
            
            n_complex_grid = model.n_complex(sigma_trace_grid, omega, epsilon_r)
            alpha_grid, delta_alpha_grid = model.alpha(sigma_trace_grid, n_complex_grid)
            reflection_R_grid, absorption_A_grid = model.reflection_R(n_complex_grid)

            results_grid.append({
            "omega": omega,
            "eta": eta,
            "T": temperature,
            "sigma_inter_trace_real": np.real(sigma_inter_trace),
            "sigma_inter_trace_imag": np.imag(sigma_inter_trace),
            "sigma_trace_real": np.real(sigma_trace_grid),
            "sigma_trace_imag": np.imag(sigma_trace_grid),
            "perc_inter": sigma_perc_grid,
            "n_real": np.real(n_complex_grid),
            "n_imag": np.imag(n_complex_grid),
            "alpha": alpha_grid,
            "delta_alpha": delta_alpha_grid,
            "R": reflection_R_grid,
            "A": absorption_A_grid,
            })

            if sigma_trace_drude is not None:
                # ----------------------------------------------------------------------------
                # Berücksichtigung des Drude-Terms
                # ----------------------------------------------------------------------------

                # Prozentualer Anteil der Interband-Beiträge im Gitter
                sigma_perc_drude = 100 * np.real(sigma_inter_trace) / np.real(sigma_trace_drude)
                
                n_complex_drude = model.n_complex(sigma_trace_drude, omega, epsilon_r)
                alpha_drude, delta_alpha_drude = model.alpha(sigma_trace_drude, n_complex_drude)
                reflection_R_drude, absorption_A_drude = model.reflection_R(n_complex_drude)

                results_drude.append({
                "omega": omega,
                "eta": eta,
                "T": temperature,
                "sigma_inter_trace_real": np.real(sigma_inter_trace),
                "sigma_inter_trace_imag": np.imag(sigma_inter_trace),
                "sigma_trace_real": np.real(sigma_trace_drude),
                "sigma_trace_imag": np.imag(sigma_trace_drude),
                "perc_inter": sigma_perc_drude,
                "n_real": np.real(n_complex_drude),
                "n_imag": np.imag(n_complex_drude),
                "alpha": alpha_drude,
                "delta_alpha": delta_alpha_drude,
                "R": reflection_R_drude,
                "A": absorption_A_drude,
                })
        print("----> Berechnung makroskopischer Größen abgeschlossen!")
        df_optics_grid = pd.DataFrame(results_grid)
        model.save_kubo_csv(df_optics_grid, "df_optics_grid")
        model.save_kubo_csv(df_sigma_ges, "df_sigma_ges")

        if results_drude:
            df_optics_drude = pd.DataFrame(results_drude)
            model.save_kubo_csv(df_optics_drude, "df_optics_drude")
        else:
            model.delete_kubo_csv("df_optics_drude")

    if plot_kubo_macro:

        kubo_2d = get_cfg("kubo_2d", False)
        kubo_3d = get_cfg("kubo_3d", False)
        
        axis1 = get_cfg("axis1", required=True)
        axis2 = get_cfg("axis2", required=True)
        z_axis = get_cfg("z_axis", required=True)
        max_z = get_cfg("max_z", required=True)
        fixed_axis = get_cfg("fixed_axis", required=True)
        fixed_value = get_cfg("fixed_value", required=True)
        plot_optics_drude = get_cfg("plot_optics_drude", required=True)

        df_optics_grid = model.load_kubo_csv("df_optics_grid")
        df_sigma_ges = model.load_kubo_csv("df_sigma_ges")
        df_optics_drude = model.load_kubo_csv("df_optics_drude")
            
        if kubo_2d:
            if plot_optics_drude:
                plot.model_kubo_2D(axis1, df_optics_drude, z_axis, fixed_axis, fixed_value, axis2, max_z, plot_optics_drude)
            else:
                plot.model_kubo_2D(axis1, df_optics_grid, z_axis, fixed_axis, fixed_value, axis2, max_z, plot_optics_drude)

        if kubo_3d:
            if plot_optics_drude:
                plot.model_kubo_3D(axis1, axis2, df_optics_drude,  z_axis, fixed_axis, fixed_value, max_z, plot_optics_drude)
            else:
                plot.model_kubo_3D(axis1, axis2, df_optics_grid,  z_axis, fixed_axis, fixed_value, max_z, plot_optics_drude)
