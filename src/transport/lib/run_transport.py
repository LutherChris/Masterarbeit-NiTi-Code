from multiprocessing import Process
# -----------------------------------------------------------------------------------
import lib.bt2_transport as bt2
import numpy as np

# --------------------------------------------------------------------------------------

######################################################################################

def run_single(m, bins, T_list, fermipm, erange, margin):
    bt2.bt2calculations(m, T_list, bins, fermipm=fermipm, erange=erange, margin=margin, curv=True, enable_logging=True)


def run(cfg):

    def get_cfg(parameter, default=None, required=False):
        if hasattr(cfg, parameter):
            return getattr(cfg, parameter)
        if required:
            raise ValueError(f"Pflicht-Parameter '{parameter}' fehlt in der Konfiguration!")
        print(f"Optionaler Parameter '{parameter}' fehlt: Setze Standard: {default}")
        return default

    # Hauptparameter
    calc = get_cfg("calc", False)
    plot = get_cfg("plot", False)

    # Pflichtparameter
    T_list = get_cfg("T_list", required=True)

    # Optionale Parameter
    fermipm = get_cfg("fermipm", None)
    erange = get_cfg("erange", None)
    margin = get_cfg("margin", None)
    
    # -----------------------------------------------------------------------------------
    # Interpolation(en) durch BoltzTrap2
    # -----------------------------------------------------------------------------------

    if calc:

        m_values = get_cfg("m_values", required=True)
        bins_values = get_cfg("bins_values", required=True)
        
        print()
        print("Interpolation(en) mit BoltzTrap2")
        print(f"T_list:\n{T_list}")

        # Gesamtzahl der Kombinationen:
        total = len(m_values) * len(bins_values)
        count = 1 # Startwert für Fortschrittszähler

        for m in m_values:
            for bins in bins_values:
                print(f"[{count}/{total}] m={m}, bins={bins}, Tmax={np.max(T_list)}")
                p = Process(target=run_single, args=(m, bins, T_list, fermipm, erange, margin))
                p.start()
                p.join()   # wartet → weiterhin seriell
                print(f"[{count}/{total}] Berechnung abgeschlossen.")
                count += 1

    # -----------------------------------------------------------------------------------
    # Plot der Transportgrößen
    # -----------------------------------------------------------------------------------
    
    if plot:

        bins = get_cfg("bins", required=True)
        Y_name = get_cfg("Y_name", required=True)
        X_name = get_cfg("X_name", required=True)
        plot_m_list = get_cfg("plot_m_list", required=True)

        cv_perT_vs_T = get_cfg("cv_perT_vs_T", False)
        
        # Wärmekapazität/Temperatur vs. Temperatur
        if cv_perT_vs_T:

            plot_m = get_cfg("plot_m", required=True)

            bt2.cv_perT_vs_T(plot_m, bins, T_list, fermipm, erange, margin)

        else:

            xlim_values = get_cfg("xlim_values", None)
            ylim_values = get_cfg("ylim_values", None)

            # Transportgrößen vs mu oder T
            if X_name in ["mu", "T"]:

                plot_mu_list = get_cfg("plot_mu_list", None)
                plot_T_list = get_cfg("plot_T_list", None)
                trace = get_cfg("trace", None)

                bt2.plot_Y_X(Y_name, X_name, plot_m_list, bins, T_list, plot_T_list, plot_mu_list, fermipm, erange, margin, xlim_values, ylim_values, trace)
            
            # Transportgrößen vs m
            elif X_name in ["m"]:

                plot_mu = get_cfg("plot_mu", None)
                plot_T = get_cfg("plot_T", None)

                bt2.plot_Y_input(Y_name, X_name, plot_m_list, bins, T_list, plot_T, plot_mu, fermipm, erange, margin, xlim_values, ylim_values)


