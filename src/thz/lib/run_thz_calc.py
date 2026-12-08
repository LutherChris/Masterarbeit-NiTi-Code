import numpy as np
from multiprocessing import Process
import matplotlib.pyplot as plt
# --------------------------------------------------------------------------------------
import lib.qe_thz_calc as thz
from lib.plot_config import PLOT_SETTINGS

# --------------------------------------------------------------------------------------

def run_single(coords, R, r, phi_steps, nks, datlabel):
    thz.thz_calc(coords, R, r, phi_steps, nks, datlabel)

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

    # Parameter der Pfade und Dateienname
    u = get_cfg("u", required=True)
    a = get_cfg("a", required=True)
    v = get_cfg("v", required=True)
    r = get_cfg("r", required=True)
    R_list = get_cfg("R_list", required=True)
    nks_list = get_cfg("nks_list", required=True)
    phi_steps = get_cfg("phi_steps", required=True)
    minangle = get_cfg("minangle", 0)
    maxangle = get_cfg("maxangle", 360)
    datlabel = get_cfg("datlabel", required=True)
    
    # Hauptparameter
    plot_coords = get_cfg("plot_coords", False)
    calc = get_cfg("calc", False)
    analysis = get_cfg("analysis", False)

    # Sonstige Parameter
    decimals = get_cfg("decimals", 12)
    
    total = len(nks_list) * len(R_list)
    count = 1
    phi_lin = np.linspace(0, 2*np.pi, phi_steps, endpoint=False)
    print(f"Winkeleinteilung ohne minangle und maxangle :\n{phi_lin*180/np.pi}")
    print()
    print(f"R_list:\n{R_list}")
    print()
    print(f"nks_list:\n{nks_list}")
    print()

    for nks in nks_list:
        for R in R_list:
            print(f"[{count}/{total}] nks={nks}, R={R}")
            # ###########################################################################
            # Definition der Pfade
            # ###########################################################################

            vecs, coords, uvec, vvec, phi_lin = thz.calc_coords(u, R, a, r, v, phi_steps, nks, minangle, maxangle, decimals)

            # ###########################################################################
            # Plot der Pfade
            # ###########################################################################

            if plot_coords:
                thz.plot_coords(uvec, vvec, vecs)

            # ###########################################################################
            # Berechnung der Pfade
            # ###########################################################################

            if calc:
                p = Process(target=run_single, args= (coords, R, r, phi_steps, nks, datlabel))
                p.start()
                p.join()
                print(f"[{count}/{total}] Berechnung abgeschlossen.")
                

            # ###########################################################################
            # Laden und Analyse der Daten
            # ###########################################################################

            if analysis:

                bandnumbers = get_cfg("bandnumbers", required=True)

                # Laden der Daten und speichern
                df_list = thz.xml_to_df(u, R, a, r, v, nks, datlabel, phi_lin, bandnumbers=bandnumbers)
                # Berechnung lokaler Minima der einzelnen Pfade
                df_all_peaks = thz.df_to_peaks(df_list, R, r, phi_steps, nks, datlabel)
                # Berechnung lokaler und globaler Minima aller Pfade
                if phi_steps >= 2:
                    thz.peaks_to_mins(df_all_peaks, R, r, phi_steps, nks, datlabel)
            
            count += 1
