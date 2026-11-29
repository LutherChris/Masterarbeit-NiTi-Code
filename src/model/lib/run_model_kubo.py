import numpy as np
import pandas as pd

import lib.qe_model_calc as model
import lib.qe_model_plot as plot

def run(cfg):

    if cfg.calc_kubo_macro:
        p_list = cfg.p_list
        n_list = cfg.n_list
        datlabel_list = cfg.datlabel_list
        N_points = len(p_list)
        modeltype_list = cfg.modeltype_list if hasattr(cfg, "modeltype_list") else (print("Achtung: 'modeltype_list' fehlt - setze Standard mit 'out-Dateien'"), ["out-Dateien"]*N_points)[1]

        # Laden der Sigma-DataFrames
        df_sigma_list = []
        for i in range(N_points):
            n, n_str = model.change_parameter_pn(n_list[i])
            p, p_str = model.change_parameter_pn(p_list[i])

            # Laden der Dataframes
            df_sigma = model.model_load_df(p_str, n_str, datlabel_list[i], "df_sigma", modeltype_list[i])
            df_sigma_list.append(df_sigma)

        # Parameter-Spalten
        param_cols = ["omega", "eta", "T"]
        # Sigma-Spalten
        sigma_cols = [c for c in df_sigma_list[0].columns if c not in param_cols]
        # Anzahl der Zeilen (Parameter-Kombinationen)
        N_params = len(df_sigma_list[0])

        # Prüfe, ob alle Dataframes gleich lang sind.
        for i in range(1, N_points):
            if N_params != len(df_sigma_list[i]):
                raise ValueError("Länge der Dataframes stimmen nicht überein!")

        # Prüfe, ob alle Parameter-Spalten der Dataframes identisch sind
        for i in range(1, N_points):
            if not np.allclose(df_sigma_list[0][param_cols], df_sigma_list[i][param_cols], rtol=1e-9, atol=1e-9):
                raise ValueError(f"Parameter (omega, eta, T) von Punkt {i+1} stimmten nicht mit Punkt 1 überein!")

        # Summe über alle sigma-Spalten
        df_sigma_ges = df_sigma_list[0][param_cols].copy()
        df_sigma_ges[sigma_cols] = sum(df[sigma_cols] for df in df_sigma_list)

        # In (N, 3, 3)-Tensoren umwandeln
        sigmas, sigma_inters, sigma_intras = model.df_to_sigma_tensors(df_sigma_ges)
        omegas = df_sigma_ges["omega"].to_numpy()
        etas = df_sigma_ges["eta"].to_numpy()
        temps = df_sigma_ges["T"].to_numpy()

        print("=======================================")
        print(f"Am Beispiel von: eta={etas[0]}, omega={omegas[0]}, T={temps[0]}")
        print("----> Sigma Gesamt | Inter + Intra")
        print(f"      Realteil:\n{sigmas[0].real}")
        print(f"      Imaginärteil:\n{sigmas[0].imag}")

        print("")
        print("Berechnung makroskopischer Größen")
        print("Annahme: keine Transmission")

        results = []
        for i in range(N_params):
            sigma = sigmas[i]
            sigma_inter = sigma_inters[i]
            sigma_intra = sigma_intras[i]
            omega = omegas[i]
            eta = etas[i]
            temperature = temps[i] 
            
            sigma_trace = np.trace(sigma) / 3
            sigma_inter_trace = np.trace(sigma_inter) / 3
            sigma_intra_trace = np.trace(sigma_intra) / 3
            sigma_percentage_of_inter = 100 * np.real(sigma_inter_trace) / np.real(sigma_trace)
            sigma_percentage_of_intra = 100 * np.real(sigma_intra_trace) / np.real(sigma_trace)

            n_complex = model.n_complex(sigma_trace, omega, cfg.epsilon_r)
            alpha, delta_alpha = model.alpha(sigma_trace, n_complex)
            reflection_R, absorption_A = model.reflection_R(n_complex)

            results.append({
            "omega": omega,
            "eta": eta,
            "T": temperature,
            "sigma_trace_real": np.real(sigma_trace),
            "sigma_trace_imag": np.imag(sigma_trace),
            "perc_inter": sigma_percentage_of_inter,
            "perc_intra": sigma_percentage_of_intra,
            "n_real": np.real(n_complex),
            "n_imag": np.imag(n_complex),
            "alpha": alpha,
            "delta_alpha": delta_alpha,
            "R": reflection_R,
            "A": absorption_A,
            })
            
        df_optics = pd.DataFrame(results)

        model.save_kubo_csv(df_optics, "df_optics")
        model.save_kubo_csv(df_sigma_ges, "df_sigma_ges")

    if cfg.plot_kubo_macro:
        df_optics = model.load_kubo_csv("df_optics")
        df_sigma_ges = model.load_kubo_csv("df_sigma_ges")

        if cfg.kubo_2d:
            plot.model_kubo_2D(cfg.axis1, df_optics, cfg.z_axis, cfg.fixed_axis, cfg.fixed_value, cfg.axis2, cfg.max_z)

        if cfg.kubo_3d:
            plot.model_kubo_3D(cfg.axis1, cfg.axis2, df_optics,  cfg.z_axis, cfg.fixed_axis, cfg.fixed_value, cfg.max_z)



