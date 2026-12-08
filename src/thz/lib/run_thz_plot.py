import matplotlib.pyplot as plt
# --------------------------------------------------------------------------------------
import lib.config as config
import lib.qe_thz_plot as plot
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

    a = get_cfg("a", required=True)
    r = get_cfg("r", required=True)
    nks_list = get_cfg("nks_list", required=True)
    R_list = get_cfg("R_list", required=True)
    phi_steps = get_cfg("phi_steps", required=True)
    datlabel = get_cfg("datlabel", required=True)
    
    contourplot = get_cfg("contourplot", False)
    plotbands = get_cfg("plotbands", False)
    plot_vs_phi = get_cfg("plot_vs_phi", False)
    plot_vs_R = get_cfg("plot_vs_R", False)
    plot_vs_phi_R = get_cfg("plot_vs_phi_R", False)
    thz_diff = get_cfg("thz_diff", False)
    thz_bands = get_cfg("thz_bands", False)

    total = len(nks_list) * len(R_list)
    count = 1

    for nks in nks_list:
        for R in R_list:
            #print(f"[{count}/{total}] nks={nks}, R={R}")
            
            path_out_directory = config.path_out_directory(datlabel, nks, phi_steps, R, r)

            # ###########################################################################
            # Tricontour und trisurf-Plots
            # ###########################################################################

            if contourplot:

                plottype_contourplot = get_cfg("plottype_contourplot", required=True)
                levels = get_cfg("levels", 30)
                peaks = get_cfg("peaks", True)
                xlim_values_contourplot = get_cfg("xlim_values_contourplot", None)
                ylim_values_contourplot = get_cfg("ylim_values_contourplot", None)

                df_all_df_for_plots = config.load_csv(path_out_directory, "all_df_for_plots")
                df_all_peaks = config.load_csv(path_out_directory, "all_peaks")
                plot.contourplots(a, r, df_all_df_for_plots, df_all_peaks, plottype_contourplot, thz_diff, levels, peaks, xlim_values_contourplot, ylim_values_contourplot)

            # ###########################################################################
            # Plot der Bänder entlang eines der Pfade
            # ###########################################################################
            
            if plotbands:

                deg = get_cfg("deg", required=True)
                sym = get_cfg("sym", required=True)
                xlim_values_plotbands = get_cfg("xlim_values_plotbands", None)
                ylim_values_plotbands = get_cfg("ylim_values_plotbands", None)

                df_all_df_for_plots = config.load_csv(path_out_directory, "all_df_for_plots")
                df_all_peaks = config.load_csv(path_out_directory, "all_peaks")
                plot.plot_bandsbands(df_all_df_for_plots, df_all_peaks, deg, sym, R, xlim_values_plotbands, ylim_values_plotbands)

            # ###########################################################################
            # Plot in Abhängigkeit des Rotationswinkels
            # ###########################################################################

            if plot_vs_phi:
                df_all_peaks = config.load_csv(path_out_directory, "all_peaks")
                df_phi_peaks = config.load_csv(path_out_directory, "phi_peaks")
                plot.plot_vs_phi(df_all_peaks, df_phi_peaks, R, thz_diff, thz_bands)

            #count += 1

        # ###############################################################################
        # Plot in Abhängigkeit von R
        # ###############################################################################

        if plot_vs_R:

            symmetry = get_cfg("symmetry", required=True)
            philabel = get_cfg("philabel", True)
            thz_area_R = get_cfg("thz_area_R", False)
            
            plot.plot_vs_R(R_list, r, phi_steps, nks, datlabel, symmetry, philabel, thz_area_R)

        # ###############################################################################
        # 3D - Plot in Abhängigkeit von R und phi
        # ###############################################################################

        if plot_vs_phi_R:

            plottype_phi_R = get_cfg("plottype_phi_R", required=True)
            thz_area_3D = get_cfg("thz_area_3D", True)

            plot.plot_vs_phi_R(R_list, r, phi_steps, nks, datlabel, plottype_phi_R, thz_area_3D)