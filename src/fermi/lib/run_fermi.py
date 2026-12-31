import matplotlib.pyplot as plt
import lib.config as config
# --------------------------------------------------------------------------------------
import lib.qe_fermi as bands
from lib.plot_config import FIGWIDTH, HFACTOR, DATEIENNAME, SHOW, SAVE, PLOT_SETTINGS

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


    # Pflichtparameter
    gnufile = get_cfg("gnufile", required=True)
    fermi_energy = get_cfg("fermi_energy", required=True)
    x_coordinates = get_cfg("x_coordinates", required=True)
    x_labels = get_cfg("x_labels", required=True)
    # Optionale Parameter
    plot_fermilevel = get_cfg("plot_fermilevel", True)
    y_lim = get_cfg("y_lim", False)

    # Erstellung eines Padas-Dataframes aus dem gnufile
    gnufile = config.path_gnufile(gnufile)
    df_list = bands.open_bands_and_split(gnufile)

    # Plot der Energiebänder
    plt.figure(figsize=(FIGWIDTH,FIGWIDTH*HFACTOR))
    bands.plot_bands(df_list, fermi_energy, fermi=plot_fermilevel)

    # Plot der Koordinaten
    for i in x_coordinates:
        plt.axvline(i, color="grey", linestyle="--")

    plt.axhline(0, color="black")
    plt.ylabel(f"$E-E_f$ [eV]")
    plt.xlabel(r"$\vec{k}$-Werte")

    if x_labels:
        plt.xticks(x_coordinates, x_labels)
        plt.tick_params(axis='both',which='both',bottom=False,left=True,top=False)

    if y_lim is not False and y_lim is not None:
        plt.ylim(y_lim[0], y_lim[1])

    if SAVE:
        plt.savefig(f"{DATEIENNAME}.jpg")
        plt.savefig(f"{DATEIENNAME}.png")
        plt.savefig(f"{DATEIENNAME}.pdf")
    if SHOW:
        plt.show()