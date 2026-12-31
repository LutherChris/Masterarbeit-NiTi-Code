import os
import os.path
import shutil
import re
import subprocess
import time
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import xml.etree.ElementTree as ET
import filecmp
import math
import matplotlib
matplotlib.use("TkAgg")
from BoltzTraP2 import units
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from sklearn.decomposition import PCA
from sklearn.linear_model import RidgeCV
from scipy.special import expit

import lib.config as config
import lib.qe_model_models as models
import lib.qe_model_pathmodels as pathmodels
from lib.plot_config import FIGWIDTH, HFACTOR, SCATTER_CONFIG, BBOX, DATEIENNAME, SHOW, SAVE, TITEL

"""
Note on type hints (list): In function signatures and descriptions, (list) is historically used as a general label for various container like or table like data. Depending on the function, this may be a list, nested lists, tuple, np.ndarray, or pandas.DataFrame. Please follow the examples and default values in the code.
"""

# ######################################################################################
# --------------------------------------------------------------------------------------
# Hilfsfunktionen
# --------------------------------------------------------------------------------------

def change_parameter_pn(x):
    """
    - Hilfsfunktion für den Parameter p oder n
    - falls x ein float oder int -> x=(x, x, x)
    - erzeugt dann p_str oder n_str für die Dateien- und Ordnerbeschriftungen x_str
    """
    if isinstance(x, (float, int)):
        x = np.array([x,x,x])
    else:
        x = np.array(x)
    x_str = f"{x[0]}-{x[1]}-{x[2]}"
    return x, x_str

# --------------------------------------------------------------------------------------
# Funktion zum Berechnen der Pfad-Vektoren aus dem thz-Modul
# --------------------------------------------------------------------------------------

def calc_coords(u: list,
                R: float,
                a: list,
                r: float,
                v: list,
                phi_steps: int,
                nks: int,
                minangle: float=0,
                maxangle: float=360,
                decimals: int=12):
    """
    - Definiert lineare Pfade in einer Ebene orthogal zu einem Einheitsvektor u
    
        Anfangsvektor = R*u + v + r*a
    
    - weitere Pfade werden durch Drehung des Anfangsvektors in der Ebene orthogonal zum Einheitsvektor u berechnet
    - u und a müssen orthogonal sein

    Args:
        u:          (ux,uy,uz) - Einheitsvektor der Ursprungsgerade, um die gedreht wird
        R:          Radius für den Einheitsvektor u
        a:          (ax, ay, az) - Einheitsvektor für Anfangspfad, der orthogonal zu u liegt
        r:          Radius für den Einheitsvektor a
        v:          (vx, vy, vz) - Verschiebevektor für den Anfangspfad
        phi_steps:  Anzahl der Zwischenpfade zwischen 0° und 180°
        nks:        Anzahl der Datenpunkte pro Pfad
        minangle:   in deg, minimaler Winkel der Berechnungen (für den Plot)
        maxangle:   in deg, maximaler Winkel der Berechnungen (für den Plot)
        decimals:   legt fest, auf wie viele Nachkommastellen die Pfadvektoren gerundet werden, standart:12

    Return:
        vecs:       Liste der Anfangs und Endvektoren pro Pfad [[a1, a2], [b1, b2], ...]
        coords:     Liste der kpoints Coordinaten für Quantum Espresso (QE)
        uvec:       Vektor R*u als numpy-Array
        vvec:       Vektor v als numpy-Array
        phi_lin:    Winkel der Pfade als numpy-Array
    """
    # prüfe, ob u und a Einheitsvektoren und orthogonal zueinander sind
    if not np.isclose(np.linalg.norm(u),1):
        raise ValueError(f"Einheitsvektor u hat nicht die Länge 1: |{u}| = {np.linalg.norm(u)}")
    if not np.isclose(np.linalg.norm(a), 1):
        raise ValueError(f"Einheitsvektor a hat nicht die Länge 1: |{a}| = {np.linalg.norm(a)}")
    if not np.isclose(np.dot(a, u), 0):
        raise ValueError(f"a und u sind nicht orthogonal: <{a},{u}> = {np.dot(a, u)}")
    
    # Definition wichtiger Größen
    qe_nks = nks-1 # Bei nks=500 erstellt QE 501 Datenpunkte. Deshlab wird hier um 1 verringert.
    avec = np.multiply(np.array(a), r)
    uvec = np.multiply(np.array(u), R)
    vvec = np.array(v)

    #print()
    #print(f"Anfangsvektor:\n{R}*({u}) + {v} + {r}*({a})\n={uvec+vvec+avec}")
    #print()

   # allgemeine Drehmatrix 
    def Rmat(u, alpha):
        """
        - Drehmatrix für Drehung um Ursprungsgerade, die durch den Einheitsvektor u=(x,y,z) definiert ist
        """
        x = u[0]
        y = u[1]
        z = u[2]
        return [[(1-np.cos(alpha))*x*x+np.cos(alpha)  , (1-np.cos(alpha))*y*x-np.sin(alpha)*z, (1-np.cos(alpha))*z*x+np.sin(alpha)*y],
                [(1-np.cos(alpha))*x*y+np.sin(alpha)*z, (1-np.cos(alpha))*y*y+np.cos(alpha)  , (1-np.cos(alpha))*z*y-np.sin(alpha)*x],
                [(1-np.cos(alpha))*x*z-np.sin(alpha)*y, (1-np.cos(alpha))*y*z+np.sin(alpha)*x, (1-np.cos(alpha))*z*z+np.cos(alpha)]]
    
    # Winkel-Einteillung
    phi_lin = np.linspace(0, 2*np.pi, phi_steps, endpoint=False)
    phi0_index = np.abs(phi_lin - minangle*np.pi/180).argmin() # Index des minimalen Winkels
    phi1_index = np.abs(phi_lin - maxangle*np.pi/180).argmin() # Index des maximalen Winkels
    phi_lin = phi_lin[phi0_index : phi1_index+1] # Slicing

    # Berechne alle Pfade: cvec=Anfang des Pfades, dvec=Ende des Pfades; c,d: Strings für QE
    cvec = uvec + vvec
    c = str(cvec[0])+" "+str(cvec[1])+" "+str(cvec[2])+" "+str(qe_nks)
    vecs = []
    coords = []
    for phi in phi_lin:
        dvec = np.round(Rmat(u, phi) @ avec + uvec + vvec, decimals)
        d = str(dvec[0])+" "+str(dvec[1])+" "+str(dvec[2])+" "+str(qe_nks)
        vecs.append([cvec, dvec])
        coords.append([c, d])
   
    return vecs, coords, uvec, vvec, phi_lin

# ######################################################################################
# Definition des Gitters
# ######################################################################################

# --------------------------------------------------------------------------------------
# Hilfsfunktion für Volumenelemente
# --------------------------------------------------------------------------------------

def diffs_1d(arr: list,
             phi_2pi: float = False):
    """
    - Berechnung der Gitterabstände in einem 1D-Array 
    - Plausibilitätsprüfung bei Winkel
    - Prüfung ob Summe der Teilabstände die Gesamtlänge ergibt

    Args:
        arr:        1D - numpy array der Koordinaten entlang einer Achse
        phi_2pi:    Falls arr ein Winkel ist, fehlt der Abstand zwischen dem letzten und dem ersten Winkel. 
                    (wegen endpoint=False) Der Abstand zwischen dem letzten und ersten Punkt der Liste wird berechnet.
                    Dann wird eine Hälfte dem ersten und die andere dem letzten Punkt zugeordnet.
    Return:
        d:          numpy array mit den Gitterabständen
    """
    n = len(arr)
    if n==1:
        return np.array([0.0])
    d = np.empty(n, dtype=float)

    d[0] = 0.5 * np.abs(arr[1]-arr[0])
    d[-1] = 0.5 * np.abs(arr[-1] - arr[-2])
    for i in range(1, n-1):
        d[i] = 0.5 * (np.abs(arr[i] - arr[i-1]) + np.abs(arr[i+1] - arr[i]))

    if phi_2pi:
        # Plausibilitätsprüfung
        arr_sort = np.sort(arr)
        if not np.array_equal(arr, arr_sort):
            raise ValueError("ACHTUNG: phi-Liste ist nicht sortiert! Irgendo ist ein Code-Fehler.")
        if arr[-1] - arr[0] >= 2*np.pi:
            raise ValueError("arr[0] - arr[-1] >= 2*np.pi - Die Winkel liegen nicht innerhalb eines Kreises!")

        phi_gap = np.abs(arr[0] + 2*np.pi - arr[-1])
        d[0] = d[0] + 0.5*phi_gap
        d[-1] = d[-1] + 0.5*phi_gap
        expected_length = 2*np.pi
    else:
        expected_length = np.abs(arr[-1] - arr[0])

    # Prüfung für Summe der Teilabstände
    if not np.isclose(np.sum(d), expected_length, rtol=1e-12, atol=1e-12):
        raise ValueError(f"Summe der Gitterabstände ({np.sum(d)}) espricht nicht der erwarteten Gesamtlänge ({expected_length})!")

    return d

# --------------------------------------------------------------------------------------
# einfache Gitter
# --------------------------------------------------------------------------------------

def regular_grid(k0: list,
                 p: list,
                 n: list,
                 decimals: int=12):
    """
    - Funktion erzeugt ein kartesisches Gitter mit Punktsymmetriezentrum k0

    Args:
        k0:             Verschiebungsvektor auf Schnittpunkt der Bänder
        p:              halbe Kantenlängen des Gitters im Zentrum: [x_max, y_max, z_max]
        n:              Anzahl der Datenpunkte der Kantenlängen [N_x, N_y, N_z]
        decimals:       legt fest, auf wie viele Nachkommastellen die Pfadvektoren gerundet werden, standart:12
    Return:
        k_grid:         Vektoren des k-Gitters {kx_ky_kz}
        k_grid_center:  Vektoren des Gitters im Koordinatenursprung {x,y,z}
        coords:         Liste der kpoints Koordinaten für Quantum Espresso
        dV_list:        Liste der Volumenelemente
    """
    k0 = np.array(k0)

    # prüfe, ob Kantenlängen ungerade sind
    if n[0] % 2 == 0:
        raise ValueError("n[0] muss ungerade sein!")
    if n[1] % 2 == 0:
        raise ValueError("n[1] muss ungerade sein!")
    if n[2] % 2 == 0:
        raise ValueError("n[2] muss ungerade sein!")
    
    nkx = n[0]
    nky = n[1]
    nkz = n[2]

    kx_lin = np.linspace(-p[0], p[0], nkx)
    ky_lin = np.linspace(-p[1], p[1], nky)
    kz_lin = np.linspace(-p[2], p[2], nkz)

    if nkx > 1 and nky > 1 and nkz > 1:
        print(f"----> festgelegte Gittergrenzen:")
        print(f"----> (min(kx), max(kx), Punkteabstand) = {(float(-p[0]), float(p[0]), float(abs((kx_lin[1]-kx_lin[0]))))}")
        print(f"----> (min(ky), max(ky), Punkteabstand) = {(float(-p[1]), float(p[1]), float(abs((ky_lin[1]-ky_lin[0]))))}")
        print(f"----> (min(kz), max(kz), Punkteabstand) = {(float(-p[2]), float(p[2]), float(abs((kz_lin[1]-kz_lin[0]))))}")

    k_grid = []
    k_grid_center = [] # wird für die Rotation des Gitters benötigt
    dV_list = []

    dx_lin = diffs_1d(kx_lin)
    dy_lin = diffs_1d(ky_lin)
    dz_lin = diffs_1d(kz_lin)    
    jacobi = 1.0

    for ix, kx in enumerate(kx_lin):
        for iy, ky in enumerate(ky_lin):
            for iz, kz in enumerate(kz_lin):
                k_grid.append(np.array([kx, ky, kz]) + k0)
                k_grid_center.append(np.array([kx, ky, kz]))
                # Volumenelement
                dV = jacobi * dx_lin[ix] * dy_lin[iy] * dz_lin[iz]
                dV_list.append(dV)

    k_grid = np.vstack(k_grid)
    k_grid_center = np.vstack(k_grid_center)
    dV_list = np.array(dV_list)
    print(f"----> Anzahl der k-Punkte: {len(k_grid)}")
    #x_vals = np.unique(k_grid_center[:, 0])
    #print(f"----> Schritte der Datenpunkte im k_grid_center:\n{x_vals}")

    coords = []
    for k in k_grid:
        kvec = np.round(k, decimals)
        c = str(kvec[0])+" "+str(kvec[1])+" "+str(kvec[2])+" "+str(1.0) # 1.0: gleichmäßige Gewichtung in QE
        coords.append(c)  
    return k_grid, k_grid_center, coords, dV_list

def cylindrical_grid(k0: list,
                     z_axis: str,
                     p: list,
                     n: list,
                     phi_sym: int=1,
                     n_phi_min: int=2,
                     R_dense: float=None,
                     r_sigma: float=None,
                     base_weight: float=0.25,
                     decimals: int=12):
    """
    - Funktion erzeugt ein zylindrisches Gitter mit Symmetriezentrum k0
    - optionale n-fach-Symmetrie
    - optionale radiale Gauß-Dichte bei R_dense
    Args:
        k0:             Verschiebungsvektor auf Schnittpunkt der Bänder
        z_axis:         Achse des Zylinders ("x", "y", oder "z")
        p:              Kantenlängen des Gitters im Zentrum: [Radius, 0, halbe Höhe in Richtung z_axis]
        n:              Anzahl der Datenpunkte der Achsen: [N_Radius, N_phi, N_z]
        phi_sym:        Anzahl der Symmetrie-Sektoren (z.B. 4 bei 4-fach-Symmetrie)
        n_phi_min:      Minimale Anzahl an phi-Punkten pro Symmetrie-Sektor
                        None: gleichmäßige phi-Verteilung
        R_dense:        Radius der radialen Gaus-Dichte
        r_sigma:        Ausdehnung und Stärke der radialen Gaus-Dichte
        base_weight:    Basiswert für Dichte außerhalb des Gauß-Dichte-Bereichs
        decimals:       legt fest, auf wie viele Nachkommastellen die Pfadvektoren gerundet werden, standart:12
    Return:
        k_grid:         Vektoren des k-Gitters {kx_ky_kz}
        k_grid_center:  Vektoren des Gitters im Koordinatenursprung {x,y,z}
        coords:         Liste der kpoints Koordinaten für Quantum Espresso
        dV_list:        Liste der Volumenelemente
    """
    if z_axis is None:
        raise ValueError("Parameter 'z_axis' fehlt beim zylindrischen Gitter")
    
    # Maximum der Koordinatenachsen
    r_max = p[0]
    z_max = p[2]
    k0 = np.array(k0)
    n_r = n[0]
    n_phi_max = n[1]
    n_z = n[2]

    # Anzahl der Punkte pro Koordinatenachse
    #if n[1] % 2 == 0:
    #    raise ValueError("n[0]=n_phi muss ungerade sein!")
    if n[2] % 2 == 0:
        raise ValueError("n[0]=n_z muss ungerade sein!")

    # Richtung der z-Achse
    def kx_ky_kz(r, phi, z):
        if z_axis == "x":
            kx = z
            ky = r*np.cos(phi)
            kz = r*np.sin(phi)
        elif z_axis == "y":
            kx = r*np.cos(phi)
            ky = z
            kz = r*np.sin(phi)
        elif z_axis == "z":
            kx = r*np.cos(phi)
            ky = r*np.sin(phi)
            kz = z
        else:
            raise ValueError(f"Fehler: falsher z_axis-Parameter: {z_axis}! Verfügbare Parameter: ’x’, ’y’, ’z’")
        return kx, ky, kz
    
    # gleichmäßige Verteilung der Punkte in z-Richtung:
    z_lin = np.linspace(-z_max, z_max, n_z)

    # gleichmäßige Verteilung der Punkte in phi-Richtung:
    if n_phi_min == None:
        phi_lin = np.linspace(0, 2*np.pi, n_phi_max, endpoint=False)
        dphi_lin = diffs_1d(phi_lin, phi_2pi=True) # Abstände in phi-Richtung

    # (optional ungleiche) Verteilung der Punkte entlang des Radius:
    if (R_dense is not None) and (r_sigma is not None):
        # gleichverteilte Werte zwischen 0 und 1:
        u = np.linspace(0,1,n_r)
        # Hilfsraster
        r_dense = np.linspace(0, r_max, n_r*10)
        w = np.exp(-0.5 * ((r_dense - R_dense) / r_sigma) ** 2) + base_weight # Gauß ~ Wahrscheinlichkeitsdichte
        distrib = np.cumsum(w) # ~ Verteilung
        distrib = distrib / distrib[-1] # Normierung
        r_lin = np.interp(u, distrib, r_dense)
    else:
        r_lin = np.linspace(0, r_max, n_r)

    # Definition des Gitters und Verteilung der phi-Werte
    k_grid = []
    k_grid_center = []
    dV_list = []

    dr_lin = diffs_1d(r_lin) # Abstände in r-Richtung
    dz_lin = diffs_1d(z_lin) # Abstände in z-Richtung

    for ir, r in enumerate(r_lin):
        jacobi = r # Jakobi-Determinante
        if n_phi_min is not None:
            # Verteilung der phi in Abhängigkeit des Radius
            n_phi_r = max(int(n_phi_max*(r/r_max)), n_phi_min)
            phi_offset = np.pi/phi_sym
            phi_sector = np.linspace(0, 2*np.pi/phi_sym, n_phi_r, endpoint=False)
            phi_offsets = np.arange(phi_sym) * (2*np.pi/phi_sym)
            phi_lin = (phi_sector[None, :] + phi_offsets[:, None]+ phi_offset).ravel()
            phi_lin = np.sort(phi_lin) # Sortierung wichtig für QE
            dphi_lin = diffs_1d(phi_lin, phi_2pi=True) # Abstände in phi-Richtung
    
        for iz, z in enumerate(z_lin):
            for iphi, phi in enumerate(phi_lin):
                kx, ky, kz = kx_ky_kz(r, phi, z)
                k_grid.append(np.array([kx, ky, kz]) + k0)
                k_grid_center.append(np.array([kx, ky, kz]))
                # Volumenelement
                dV = jacobi * dr_lin[ir] * dphi_lin[iphi] * dz_lin[iz]
                dV_list.append(dV)

    k_grid = np.vstack(k_grid)
    k_grid_center = np.vstack(k_grid_center)
    dV_list = np.array(dV_list)

    print(f"----> Grenzwerte (letzte Iteration)")
    print(f"----> Anzahl der k-Punkte: {len(k_grid)}")
    print(f"----> Richtung     |       Mittel |     Punkte |          Min |          Max")
    print(f"----> t-Richtung   | {np.mean(np.abs(np.diff(z_lin))):>12.4e} | N_t  ={len(z_lin):>4} | {np.min(np.abs(np.diff(z_lin))):>12.4e} | {np.max(np.abs(np.diff(z_lin))):>12.4e}")
    print(f"----> rho-Richtung | {np.mean(np.abs(np.diff(r_lin))):>12.4e} | N_rho={len(r_lin):>4} | {np.min(np.abs(np.diff(r_lin))):>12.4e} | {np.max(np.abs(np.diff(r_lin))):>12.4e}")
    print(f"----> phi-Richtung | {(180/np.pi)*np.mean(np.abs(np.diff(phi_lin))):>11.4e}° | N_phi={len(phi_lin):>4} | {(180/np.pi)*np.min(np.abs(np.diff(phi_lin))):>11.4e}° | {(180/np.pi)*np.max(np.abs(np.diff(phi_lin))):>11.4e}°")
    #print(f"----> Gitter der letzten Iteration in t-Richtung:\n{z_lin}")
    #print(f"----> Gitter der letzten Iteration in rho-Richtung:\n{r_lin}")
    #print(f"----> Gitter der letzten Iteration in phi-Richtung:\n{(180/np.pi)*phi_lin}")

    coords = []
    for k in k_grid:
        kvec = np.round(k, decimals)
        c = str(kvec[0])+" "+str(kvec[1])+" "+str(kvec[2])+" "+str(1.0)
        coords.append(c)
    return k_grid, k_grid_center, coords, dV_list

# --------------------------------------------------------------------------------------
# Laden der Pfade an verschiedenen Punkten 1,2,3 für Pfad-Gitter
# --------------------------------------------------------------------------------------

def load_path(modeltype_path, t_lin, a_coeffs=None, b_coeffs=None):
    """
    - Hilfsfunktion zum Laden des richtigen Pfades
    - Return: Raumkurve r ; Binormalenvektor B ; Normalenvektor N
    """
    if modeltype_path=="path_point1":
        r = pathmodels.r_point1(t_lin, a_coeffs, b_coeffs)
        dr = pathmodels.dr_point1(t_lin, a_coeffs, b_coeffs)
        ddr = pathmodels.ddr_point1(t_lin, a_coeffs, b_coeffs)
        dddr = pathmodels.dddr_point1(t_lin, a_coeffs, b_coeffs)
        T, N, B, v, kappa, tau = pathmodels.frenet(dr, ddr, dddr)
    elif modeltype_path=="path_point2A":
        # Pfad r(t):
        r = pathmodels.r_point2A(t_lin) #shape(n,3)
        dr = pathmodels.dr_point2A(t_lin) #shape(n,3)
        v = np.linalg.norm(dr, axis=1)
        # Der Tangentenvektor liegt in 111-Richtung
        T = np.array([1.0, 1.0, 1.0])
        T = T / np.linalg.norm(T) # Normierung
        T = np.tile(T, (len(t_lin), 1))   # shape (n, 3)
        # Wahl von N und B ist nicht eindeutig
        # Definiere B über a aus der nitiB2_thz Untersuchung (müsste die Richtung eines Seitenarms sein):
        B = np.array([1.0, 1.0, -2.0])
        B = B / np.linalg.norm(B) # Normierung
        B = np.tile(B, (len(t_lin), 1))   # shape (n, 3)
        # Tangentenvekor liegt in 111-Richtung; Normalenvektor N=BxT:
        N = np.array([1.0, -1.0, 0.0])
        N = N / np.linalg.norm(N)
        N = np.tile(N, (len(t_lin), 1))   # shape (n, 3)
        # Die Krümmung ist Null
        kappa = np.tile(0, (len(t_lin), 1))
    elif modeltype_path=="path_point3":
        # Pfad r(t):
        r = pathmodels.r_point3(t_lin) #shape(n,3)
        dr = pathmodels.dr_point3(t_lin) #shape(n,3)
        v = np.linalg.norm(dr, axis=1)
        # Der Tangentenvektor liegt in 001-Richtung
        T = np.array([0, 0, 1.0])
        T = T / np.linalg.norm(T) # Normierung
        T = np.tile(T, (len(t_lin), 1))   # shape (n, 3)
        # Definiere B über a aus der nitiB2_thz Untersuchung
        B = np.array([1.0, 1.0, 0.0])
        B = B / np.linalg.norm(B) # Normierung
        B = np.tile(B, (len(t_lin), 1))   # shape (n, 3)
        # Tangentenvektor liegt in 001-Richtung; Normalenvektor N=BxT:
        N = np.array([1.0, -1.0, 0.0])
        N = N / np.linalg.norm(N)
        N = np.tile(N, (len(t_lin), 1))   # shape (n, 3)
        # Die Krümmung ist Null
        kappa = np.tile(0, (len(t_lin), 1))
    elif modeltype_path=="path_point1_center":
        # Pfad r(t):
        r = pathmodels.r_point1_center(t_lin) #shape(n,3)
        dr = pathmodels.dr_point1_center(t_lin) #shape(n,3)
        v = np.linalg.norm(dr, axis=1)
        # Der Tangentenvektor liegt in 001-Richtung
        T = np.array([1.0, 0, 0])
        T = T / np.linalg.norm(T) # Normierung
        T = np.tile(T, (len(t_lin), 1))   # shape (n, 3)
        # Definiere B über 011-Richtung aus der nitiB2_thz Untersuchung
        B = np.array([0, 1.0, 1.0])
        B = B / np.linalg.norm(B) # Normierung
        B = np.tile(B, (len(t_lin), 1))   # shape (n, 3)
        # Tangentenvektor liegt in 100-Richtung; Normalenvektor N=BxT:
        N = np.array([0, -1.0, 1.0])
        N = N / np.linalg.norm(N)
        N = np.tile(N, (len(t_lin), 1))   # shape (n, 3)
        # Die Krümmung ist Null
        kappa = np.tile(0, (len(t_lin), 1))
    else:
        raise ValueError(f"Falscher Parameter: modeltype_path={modeltype_path}; verfügbar:\n path_point1 \n path_point2A \n path_point3 \n path_point1_center")
    return r, T, B, N, kappa, v

def load_path_point2B(modeltype_path, t_lin, a_coeffs, phi):
    """
    - Hilfsfunktion zum Laden des Pfades 2B, der aus dem Pfad 2A berechnet wird
    - Return: Raumkurve r ; rho ; phi
    """
    if modeltype_path=="path_point2B":
        r, rho, phi = pathmodels.r_point2B(t_lin, a_coeffs, phi)
    else:
        raise ValueError(f"Falscher Parameter: modeltype_path={modeltype_path}; verfügbar:\n path_point2B")
    return r, rho, phi

# --------------------------------------------------------------------------------------
# Pfad-Gitter
# --------------------------------------------------------------------------------------

def path_grid(modeltype_path: str,
              k0: list,
              p: list,
              n: list,
              a_coeffs: list,
              b_coeffs: list,
              phi_sym: int=1,
              n_phi_min: int=None,
              non_equidistant: int=None,
              rho_dense: float=None,
              rho_sigma: float=None,
              base_weight: float=0.25,
              no_rho0: bool=False,
              decimals: int=12):
    """
    - verwendet Funktion load_path als Hilfsfunktion

    - Polarkoordinaten-Gitter entlang des Pfades
    - optionale n-fach-Symmetrie
    - optionale radiale Gauß-Dichte bei rho_dense

    Args: 
        modeltype_path:     Modell des Pfades der Schnittpunktumgebung
        k0:                 Verschiebungsvektor auf Schnittpunkt der Bänder
        p:                  Kantenlängen: [halbe Kantenlänge in t-Richtung, Radius in der Polarebene, 0]
        n:                  Anzahl der Datenpunkte: [N_t, N_rho, N_phi]
        a_coeffs:           a-Koeffizienten des Pfades
        b_coeffs:           b-Koeffizienten des Pfades
        phi_sym:            Anzahl der Symmetrie-Sektoren (z.B. 4 bei 4-fach-Symmetrie)
        n_phi_min:          Minimale Anzahl an phi-Punkten pro Symmetrie-Sektor
                            None: gleichmäßige phi-Verteilung
        non_equidistant:    Winkel sind um den Wert non_equidistant*np.sin(np.arange(n_phi)) nicht mehr äquidistant
        rho_dense:          Radius der radialen Gaus-Dichte
        rho_sigma:          Ausdehnung und Stärke der radialen Gaus-Dichte
        base_weight:        Basiswert für Dichte außerhalb des Gauß-Dichte-Bereichs
        no_rho0:            rho=0 wird entfernt
        decimals:           legt fest, auf wie viele Nachkommastellen die Pfadvektoren gerundet werden, standart:12
    Return:
        k_grid:         Vektoren des k-Gitters {kx_ky_kz}
        k_grid_center:  Vektoren des Gitters im Koordinatenursprung {x,y,z}
        coords:         Liste der kpoints Koordinaten für Quantum Espresso
        t_grid_center:  Vektoren des Gitters in Pfadkoordinaten {t, rho, phi}
        dV_list:        Liste der Volumenelemente
    """
    # Maximum der Koordinatenachsen
    t_max = p[0]
    rho_max = p[1]
    k0 = np.array(k0)

    # Anzahl der Punkte pro Koordinatenachse
    if n[0] % 2 == 0:
        raise ValueError("n[0]=n_t muss ungerade sein!")
    
    n_t = n[0]
    n_rho = n[1]
    n_phi_max = n[2]

    # gleichmäßige Verteilung der Punkte in t-Richtung
    t_lin = np.linspace(-t_max, t_max, n_t)

    # gleichmäßige Verteilung der Punkte in phi-Richtung:
    if n_phi_min == None:
        phi_lin = np.linspace(0, 2*np.pi, n_phi_max, endpoint=False)
        if non_equidistant is not None:
            phi_lin += non_equidistant*np.sin(np.arange(n_phi_max)) # macht Winkel nicht äquidistant

    #print(phi_lin*180/np.pi)

    # (optional ungleiche) Verteilung der Punkte in rho-Richtung
    if (rho_dense is not None) and (rho_sigma is not None):
        # gleichverteilte Werte zwischen 0 und 1
        u = np.linspace(0,1,n_rho)
        # Hilfsraster
        r_dense = np.linspace(0, rho_max, n_rho*10)
        w = np.exp(-0.5 * ((r_dense - rho_dense) / rho_sigma) ** 2) + base_weight # Gauß ~ Wahrscheinlichkeitsdichte
        distrib = np.cumsum(w) # ~ Verteilung
        distrib = distrib / distrib[-1] # Normierung
        rho_lin = np.interp(u, distrib, r_dense)
    else:
        rho_lin = np.linspace(0, rho_max, n_rho)
    if no_rho0:
        rho_lin = np.delete(rho_lin, 0)

    # Pfad und Frenetsches Dreibei
        
    r, T, B, N, kappa, v = load_path(modeltype_path, t_lin, a_coeffs, b_coeffs)

    # Definition des Gitters und Verteilung der phi-Werte
    k_grid = []
    k_grid_center = []
    t_grid_center = []
    dV_list = []
    dt_lin = diffs_1d(t_lin)
    drho_lin = diffs_1d(rho_lin)

    for i in range(len(t_lin)):
        for irho, rho in enumerate(rho_lin):
            if n_phi_min is not None:
                # Verteilung der phi in Abhängigkeit des Radius
                n_phi_rho = max(int(n_phi_max*(rho/rho_max)), n_phi_min)
                phi_offset = np.pi/phi_sym
                phi_sector = np.linspace(0, 2*np.pi/phi_sym, n_phi_rho, endpoint=False)
                phi_offsets = np.arange(phi_sym) * (2*np.pi/phi_sym)
                phi_lin = (phi_sector[None, :] + phi_offsets[:, None]+ phi_offset).ravel()
                phi_lin = np.sort(phi_lin) # Sortierung wichtig für QE
            if (n_phi_min is None) and (phi_sym != 1):
                n_phi = int(n_phi_max/phi_sym)
                phi_sector = np.linspace(0, 2*np.pi/phi_sym, n_phi, endpoint=False)
                phi_offsets = np.arange(phi_sym) * (2*np.pi/phi_sym)
                phi_lin = (phi_sector[None, :] + phi_offsets[:, None]).ravel()
                phi_lin = np.sort(phi_lin) # Sortierung wichtig für QE
            dphi_lin = diffs_1d(phi_lin, phi_2pi=True)
            for iphi, phi in enumerate(phi_lin):
                x = r[i, 0] + rho*np.sin(phi)*N[i,0] + rho*np.cos(phi)*B[i,0]
                y = r[i, 1] + rho*np.sin(phi)*N[i,1] + rho*np.cos(phi)*B[i,1]
                z = r[i, 2] + rho*np.sin(phi)*N[i,2] + rho*np.cos(phi)*B[i,2]
                k_grid_center.append(np.array([x,y,z]))
                k_grid.append(np.array([x,y,z])+k0)
                t_grid_center.append(np.array([t_lin[i], rho, phi]))
                jacobi = np.abs(v[i]*rho*(1-rho*np.sin(phi)*kappa[i]))
                dV = jacobi * dt_lin[i] * drho_lin[irho] * dphi_lin[iphi]
                dV_list.append(dV)
    
    k_grid = np.vstack(k_grid)
    k_grid_center = np.vstack(k_grid_center)
    t_grid_center = np.vstack(t_grid_center)
    dV_list = np.array(dV_list)

    print(f"----> Grenzwerte (letzte Iteration)")
    print(f"----> Anzahl der k-Punkte: {len(k_grid)}")
    print(f"----> Richtung     |       Mittel |     Punkte |          Min |          Max")
    print(f"----> t-Richtung   | {np.mean(np.abs(np.diff(t_lin))):>12.4e} | N_t  ={len(t_lin):>4} | {np.min(np.abs(np.diff(t_lin))):>12.4e} | {np.max(np.abs(np.diff(t_lin))):>12.4e}")
    print(f"----> rho-Richtung | {np.mean(np.abs(np.diff(rho_lin))):>12.4e} | N_rho={len(rho_lin):>4} | {np.min(np.abs(np.diff(rho_lin))):>12.4e} | {np.max(np.abs(np.diff(rho_lin))):>12.4e}")
    print(f"----> phi-Richtung | {(180/np.pi)*np.mean(np.abs(np.diff(phi_lin))):>11.4e}° | N_phi={len(phi_lin):>4} | {(180/np.pi)*np.min(np.abs(np.diff(phi_lin))):>11.4e}° | {(180/np.pi)*np.max(np.abs(np.diff(phi_lin))):>11.4e}°")
    #print(f"----> Gitter der letzten Iteration in t-Richtung:\n{t_lin}")
    #print(f"----> Gitter der letzten Iteration in rho-Richtung:\n{rho_lin}")
    #print(f"----> Gitter der letzten Iteration in phi-Richtung:\n{(180/np.pi)*phi_lin}")


    # Spezielle Untersuchung (deaktiviert)
    """fig, ax = plt.subplots(figsize=(6, 1))
    ax.plot(rho_lin, np.zeros_like(rho_lin), marker='o', markersize=2)
    ax.yaxis.set_visible(False)
    ax.margins(y=0.01)
    ax.spines["top"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_ylim(-0.01, 0.05)
    plt.xlabel('$\\rho$')
    plt.tight_layout()
    plt.show()"""
    
    coords = []
    for k in k_grid:
        kvec = np.round(k, decimals)
        c = str(kvec[0])+" "+str(kvec[1])+" "+str(kvec[2])+" "+str(1.0) # 1.0: gleichmäßige Gewichtung in QE
        coords.append(c) 
    return k_grid, k_grid_center, coords, t_grid_center, dV_list

def path_grid_semi_regular(modeltype_path:str,
                           k0: list,
                           p: list,
                           n: list,
                           a_coeffs: list,
                           b_coeffs: list,
                           decimals: int=12):
    """
    - verwendet Funktion load_path als Hilfsfunktion

    - Koordinatensystem durch Verschiebung des Pfades r(t) entlang der Vektoren:
                - N = Normalenvektor
                - B = Binormalenvektor
                - vN = Komponente in Richtung von N
                - vB = Komponente in Richtung von B
    Args:
        modeltype_path:     Modell des Pfades der Schnittpunktumgebung
        k0:                 Verschiebungsvektor auf Schnittpunkt der Bänder
        p:                  Kantenlängen: [halbe Kantenlänge in t-Richtung, halbe Kantenlänge in vN-Richtung, halbe Kantenlänge in vB-Richtung]
        n:                  beeinflusst Anzahl der Punkte: [N_t, N_vN, N_vB]
        a_coeffs:           a-Koeffizienten des Pfades
        b_coeffs:           b-Koeffizienten des Pfades
        decimals:           legt fest, auf wie viele Nachkommastellen die Pfadvektoren gerundet werden, standart:12
    Return:
        k_grid:             Vektoren des k-Gitters {kx_ky_kz}
        k_grid_center:      Vektoren des Gitters im Koordinatenursprung {x,y,z}
        coords:             Liste der kpoints Koordinaten für Quantum Espresso
        t_grid_center:      Vektoren des Gitters in Pfadkoordinaten {t, rho, phi}
        v_grid_center:      Vektoren der Komponenten {t, vN, vB}
        dV_list:            Liste der Volumenelemente
    """
    # Maximum der Koordinatenachsen
    t_max = p[0]
    vN_max = p[1]
    vB_max = p[2]
    k0 = np.array(k0)

    # Anzahl der Punkte pro Koordinatenachse
    n_t = 2*n[0]-1
    n_vN = 2*n[1]-1
    n_vB = 2*n[2]-1
    
    # gleichmäßige Verteilung der Punkte in t-Richtung
    t_lin = np.linspace(-t_max, t_max, n_t)
    vN_lin = np.linspace(-vN_max, vN_max, n_vN)
    vB_lin = np.linspace(-vB_max, vB_max, n_vB)

    r, T, B, N, kappa, v = load_path(modeltype_path, t_lin, a_coeffs, b_coeffs)
    k_grid = []
    k_grid_center = []
    t_grid_center = []
    v_grid_center = []
    dV_list = []
    dt_lin = diffs_1d(t_lin)
    dvN_lin = diffs_1d(vN_lin)
    dvB_lin = diffs_1d(vB_lin)

    for i in range(len(t_lin)):
        for ivN, vN in enumerate(vN_lin):
            jacobi = np.abs(v[i]*(1-vN*kappa[i]))
            for ivB, vB in enumerate(vB_lin):
                x = r[i,0] + vN*N[i,0] + vB*B[i,0]
                y = r[i,1] + vN*N[i,1] + vB*B[i,1]
                z = r[i,2] + vN*N[i,2] + vB*B[i,2]
                rho = np.sqrt(vN**2 + vB**2)
                phi = np.arctan2(vN, vB)
                k_grid_center.append(np.array([x,y,z]))
                k_grid.append(np.array([x,y,z])+k0)
                t_grid_center.append(np.array([t_lin[i], rho, phi]))
                v_grid_center.append(np.array([t_lin[i], vN, vB]))
                dV = jacobi * dt_lin[i] * dvN_lin[ivN] * dvB_lin[ivB]
                dV_list.append(dV)

    k_grid = np.vstack(k_grid)
    k_grid_center = np.vstack(k_grid_center)
    t_grid_center = np.vstack(t_grid_center)
    v_grid_center = np.vstack(v_grid_center)
    dV_list = np.array(dV_list)

    print(f"----> Anzahl der k-Punkte: {len(k_grid)}")
    print(f"----> mittlere Gitterabstände der letzen Iteration | Anzahl der Datenpunkte | kleinster Gitterabstand | größter Gitterabstand")
    print(f"----> in t-Richtung: {np.mean(np.abs(np.diff(t_lin)))} | N_t={len(t_lin)} | {np.min(np.abs(np.diff(t_lin)))} | {np.max(np.abs(np.diff(t_lin)))}")
    print(f"----> in vN-Richtung: {np.mean(np.abs(np.diff(vN_lin)))} | N_vN={len(vN_lin)} | {np.min(np.abs(np.diff(vN_lin)))} | {np.max(np.abs(np.diff(vN_lin)))}")
    print(f"----> in vB-Richtung: {np.mean(np.abs(np.diff(vB_lin)))} | N_vB={len(vB_lin)} | {np.min(np.abs(np.diff(vB_lin)))} | {np.max(np.abs(np.diff(vB_lin)))}\n")
    #print(f"----> Gitter der letzen Iteration in t-Richtung:\n{t_lin}")
    #print(f"----> Gitter der letzen Iteration in vN-Richtung:\n{vN_lin}")
    #print(f"----> Gitter der letzen Iteration in vB-Richtung:\n{vB_lin}")
    
    coords = []
    for k in k_grid:
        kvec = np.round(k, decimals)
        c = str(kvec[0])+" "+str(kvec[1])+" "+str(kvec[2])+" "+str(1.0) # 1.0: gleichmäßige Gewichtung in QE
        coords.append(c) 
    return k_grid, k_grid_center, coords, t_grid_center, v_grid_center, dV_list

# Speziell für Punkt 2 unter Berücksichtigung von Pfad 2B

def make_phi_grid(n_phi, phi_sym=1, phi_sigma=None):
    """
    - Hilffunktion zum Erzeugen des Winkelgitters für Funktion make_rho_phi_grid
    Fälle:
    - phi_sym = 1 ->  gleichmäßig
    - phi_sym > 1, phi_sigma  = None -> exakt symmetrisch
    - phi_sym > 1, phi_sigma != None -> exakt symmetrisch + Verdichtung an den Symmetrie-Winkeln
    """
    if phi_sym == 1:
        return np.linspace(0, 2*np.pi, n_phi, endpoint=False)

    if n_phi % phi_sym != 0:
        raise ValueError("n_phi muss durch phi_sym teilbar sein")

    n_sector = n_phi // phi_sym
    sector_width = 2*np.pi / phi_sym

    # exakt symmetrisch
    if phi_sigma is None:
        phi_sector = np.linspace(0, sector_width, n_sector, endpoint=False)

    # exakt symmetrisch + periodische Verdichtung
    else:
        phi_fine = np.linspace(0, sector_width, 6000, endpoint=False)

        centers = [0, sector_width]
        density = np.ones_like(phi_fine)

        for c in centers:
            for k in [-sector_width, 0, sector_width]:
                density += np.exp(-(phi_fine - (c + k))**2 / (2*phi_sigma**2))

        # Verteilung und Normierung
        distrib = np.cumsum(density)
        distrib /= distrib[-1]

        u = np.linspace(0, 1, n_sector, endpoint=False)
        phi_sector = np.interp(u, distrib, phi_fine)

    # Symmetrie anwenden
    phi_offsets = np.arange(phi_sym) * sector_width
    phi_lin = (phi_sector[None, :] + phi_offsets[:, None]).ravel()

    return np.sort(phi_lin)

def make_rho_phi_grid(n_rho, rhoA_max, rhoB, rho_sigma0, rho_sigmaB, n_phi, phi_sym, phi_sigma, no_rho0):
    """
    - Hilfsfunktion zum Erzeugen der Polarebenen für Funktion make_rho_phi_grid
    - radiale Gauß-Verdichtung bei rho_dense, aber nur in der Nähe der Symmetrie-Winkel 
    """
    # Erzeuge phi-Liste
    phi_lin = make_phi_grid(n_phi, phi_sym, phi_sigma)

    # Berechne Symmetrie-Winkel der phi_Liste
    centers_phi = np.arange(phi_sym) * (2*np.pi / phi_sym)

    rho_phi = np.empty((len(phi_lin), n_rho+1))

    if (phi_sigma is None) or (rho_sigmaB is None):

        # gleichmäßige rho-Verteilung
        for i, phi in enumerate(phi_lin):
            rho_lin = np.linspace(0, rhoA_max, n_rho, endpoint=True)
            # rhoB hinzufügen und Liste sortieren
            rho_lin = np.append(rho_lin, rhoB)
            rho_lin = np.sort(rho_lin)

            rho_phi[i, :] = rho_lin

    else:
        # radiale Gauß-Verdichtung
        rho_fine = np.linspace(0, rhoA_max, 6000, endpoint=True)
        
        for i, phi in enumerate(phi_lin):
            density = np.ones_like(rho_fine)
            # Verdichtung um rho=0
            if rho_sigma0 is not None:
                density += np.exp(-(rho_fine)**2 / (2 * rho_sigma0**2))

            # Verdichtung um rho=rhoB
            # phi-Abstand zu allen Peaks
            delta_phi = np.min(np.abs((phi - centers_phi + np.pi) % (2*np.pi) - np.pi))
                                
            # phi-abhängige Gauß-Breite
            rho_sigma = rho_sigmaB * np.exp(- (delta_phi**2) / (2*phi_sigma**2))

            # Nur hinzufügen, wenn Sigma groß genug
            if rho_sigma > 1e-6:
                density += np.exp(-(rho_fine - rhoB)**2 / (2*rho_sigma**2))

            # Verteilung und Normierung
            distrib = np.cumsum(density)
            distrib /= distrib[-1]

            # Gleichverteilte n_rho Punkte
            u = np.linspace(0, 1, n_rho, endpoint=True)

            rho_lin = np.interp(u, distrib, rho_fine)

            # rhoB hinzufügen und Liste sortieren
            rho_lin = np.append(rho_lin, rhoB)
            rho_lin = np.sort(rho_lin)

            if no_rho0:
                rho_lin = np.delete(rho_lin, 0)

            rho_phi[i, :] = rho_lin

    return rho_phi, phi_lin

def path_grid_2B(k0: list,
                 p: list,
                 n: list,
                 a_coeffs: list,
                 phi_sym: int=1,
                 phi_sigma: float=None,
                 rho_sigma0: float=None,
                 rho_sigmaB: float=None,
                 no_rho0: bool=False,
                 decimals: int=12):
    """
    - verwendet Funktionen make_rho_phi_grid und load_path als Hilfsfunktionen

    - Polarkoordinaten-Gitter entlang der Pfade von Punkt2A und Punkt2B
    - optionale n-fach-Symmetrie
    - optionale Verdichtung um Punkt2A und Punkt2B in Richtung von rho und phi

    Args:
        k0:                 Verschiebungsvektor auf Schnittpunkt der Bänder
        p:                  Kantenlängen: [halbe Kantenlänge in t-Richtung, Radius in der Polarebene, 0]
        n:                  Anzahl der Datenpunkte: [N_t, N_rhoA, N_phi]
        a_coeffs:           a-Koeffizienten des Pfades
        phi_sym:            Anzahl der Symmetrie-Sektoren, keine Symmetrie: {0,1}
        phi_sigma:          phi-abhängige Gauß-Verdichtung um Punkte 2B in Abhängigkeit von t
        rho_sigma0:         Stärke der radialen Gaus-Dichte um rho=0 (Punkt2A)
        rho_sigmaB:         Stärke der radialen Gaus-Dichte um rho=0 (Punkt2A) in Abhängigkeit von t
        no_rho0:            rho=0 wird entfernt
        decimals:           legt fest, auf wie viele Nachkommastellen die Pfadvektoren gerundet werden, standart:12
    Return:
        k_grid:             Vektoren des k-Gitters {kx_ky_kz}
        k_grid_center:      Vektoren des Gitters im Koordinatenursprung {x,y,z}
        coords:             Liste der kpoints Koordinaten für Quantum Espresso
        t_grid_center:      Vektoren des Gitters in Pfadkoordinaten {t, rho, phi}
        dV_list:            Liste der Volumenelemente
    """
    if n[0] % 2 == 0:
        raise ValueError("n[0]=n_t muss ungerade sein!")
    
    k0 = np.array(k0)

    # Maximum der Koordinatenachsen
    t_max = p[0]            # Punkt 2A
    rhoA_max = p[1]         # Punkt 2A

    # Anzahl der Punkte pro Koordinatenachse
    n_t = n[0]              # Punkt 2A (ungerade)
    n_rhoA = n[1]           # Punkt 2A
    n_phi = n[2]            # Punkt 2A und 2B

    # gleichmäßige Verteilung in t-Richtung
    t_lin = np.linspace(-t_max, t_max, n_t)
    
    # Pfade laden
    rA, T, B, N, kappa, v = load_path("path_point2A", t_lin)                  # shape: (n_t, 3)
    rB1, rhoB, _ = load_path_point2B("path_point2B", t_lin, a_coeffs, 0)           # shape: (n_t, 3)
    rB2, _ , _ = load_path_point2B("path_point2B", t_lin, a_coeffs, (2/3)*np.pi)   # shape: (n_t, 3)
    rB3, _, _ = load_path_point2B("path_point2B", t_lin, a_coeffs, (4/3)*np.pi)    # shape: (n_t, 3)
 
    # verwende nur t-Werte, bei denen rhoB >= 0 ist
    mask = rhoB >= 0
    rhoB = rhoB[mask]
    t_lin = t_lin[mask]
    rA, B, N = rA[mask,:], B[mask, :], N[mask, :]
    rB1, rB2, rB3 = rB1[mask,:], rB2[mask,:], rB3[mask,:]
    kappa = kappa[mask]
    v = v[mask]
        
    # Definition des Gitters
    k_grid = []
    k_grid_center = []
    t_grid_center = []
    rho_lin = []
    dV_list = [] # Volumenelemente

    dt_lin = diffs_1d(t_lin)
    for i_t, t in enumerate(t_lin):
        # Verteilung der rho und phi-Werte mit optionaler Symmetrie und Gauß-Dichte in Abhängigkeit von t
        rho_phi, phi_lin = make_rho_phi_grid(n_rhoA, rhoA_max, rhoB[i_t], rho_sigma0, rho_sigmaB, n_phi, phi_sym, phi_sigma, no_rho0)
        dphi_lin = diffs_1d(phi_lin, phi_2pi=True)
        for i_phi, phi in enumerate(phi_lin):
            drho_lin = diffs_1d(rho_phi[i_phi,:])
            for i_rho, rho in enumerate(rho_phi[i_phi,:]):
                x = rA[i_t, 0] + rho*np.sin(phi)*N[i_t,0] + rho*np.cos(phi)*B[i_t,0]
                y = rA[i_t, 1] + rho*np.sin(phi)*N[i_t,1] + rho*np.cos(phi)*B[i_t,1]
                z = rA[i_t, 2] + rho*np.sin(phi)*N[i_t,2] + rho*np.cos(phi)*B[i_t,2]
                k_grid_center.append(np.array([x,y,z]))
                k_grid.append(np.array([x,y,z])+k0)
                t_grid_center.append(np.array([t, rho, phi]))
                rho_lin.append(rho)
                jacobi = np.abs(v[i_t]*rho*(1-rho*np.sin(phi)*kappa[i_t]))
                dV = jacobi * dt_lin[i_t] * drho_lin[i_rho] * dphi_lin[i_phi]
                dV_list.append(dV)
    
    k_grid = np.vstack(k_grid)
    k_grid_center = np.vstack(k_grid_center)
    t_grid_center = np.vstack(t_grid_center)
    dV_list = np.array(dV_list)

    print(f"----> Grenzwerte")
    print(f"----> Anzahl der k-Punkte: {len(k_grid)}")
    print(f"----> Richtung     |       Mittel |     Punkte |          Min |          Max")
    print(f"----> t-Richtung   | {np.mean(np.abs(np.diff(t_lin))):>12.4e} | N_t  ={len(t_lin):>4} | {np.min(np.abs(np.diff(t_lin))):>12.4e} | {np.max(np.abs(np.diff(t_lin))):>12.4e}")
    print(f"----> rho-Richtung | {np.mean(np.abs(np.diff(rho_lin))):>12.4e} | N_rho={len(rho_phi[1,:]):>4} | {np.min(np.abs(np.diff(rho_lin))):>12.4e} | {np.max(np.abs(np.diff(rho_lin))):>12.4e}")
    print(f"----> phi-Richtung | {(180/np.pi)*np.mean(np.abs(np.diff(phi_lin))):>11.4e}° | N_phi={len(phi_lin):>4} | {(180/np.pi)*np.min(np.abs(np.diff(phi_lin))):>11.4e}° | {(180/np.pi)*np.max(np.abs(np.diff(phi_lin))):>11.4e}°")
    #print(f"----> Gitter der letzten Iteration in t-Richtung:\n{t_lin}")
    #print(f"----> Gitter der letzten Iteration in rho-Richtung:\n{rho_lin}")
    #print(f"----> Gitter der letzten Iteration in phi-Richtung:\n{(180/np.pi)*phi_lin}")

    """# Spezielle Untersuchung (deaktiviert)
    fig, ax = plt.subplots(figsize=(6, 1))
    ax.plot(phi_lin, np.zeros_like(phi_lin), marker='o', markersize=2)
    ax.yaxis.set_visible(False)
    ax.margins(y=0.01)
    ax.spines["top"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_ylim(-0.01, 0.05)
    plt.xlabel('$\\rho$')
    plt.tight_layout()
    plt.show()"""
    
    # Überprüfe, ob Pfad-Punkte im Gitter enthalten sind:
    def points_in_grid(k_grid_center, rB, tol=1e-9):
        """
        - prüft, ob alle Punkte in rB in k_grid_center enthalten sind.
        """     
        all_found = True
        for pt in rB:
            if not np.any(np.all(np.isclose(k_grid_center, pt, atol=tol), axis=1)):
                all_found = False
                break
        return all_found
    
    found_rB1 = points_in_grid(k_grid_center, rB1)
    found_rB2 = points_in_grid(k_grid_center, rB2)
    found_rB3 = points_in_grid(k_grid_center, rB3)

    if not (found_rB1 and found_rB2 and found_rB3):
        print("----> ACHTUNG!!! -- Mindestens ein Pfad ist nicht vollständig im Gitter enthalten!!")

    coords = []
    for k in k_grid:
        kvec = np.round(k, decimals)
        c = str(kvec[0])+" "+str(kvec[1])+" "+str(kvec[2])+" "+str(1.0) # 1.0: gleichmäßige Gewichtung in QE
        coords.append(c) 

    return k_grid, k_grid_center, coords, t_grid_center, dV_list

# --------------------------------------------------------------------------------------
# Rotation des Gitters
# --------------------------------------------------------------------------------------

def rotation_grid(k_grid_center: list,
                  k0: list,
                  u_axis: list,
                  a_axis: list,
                  decimals: int = 12):
    """
    - Funktion rotiert das Gitter k_grid {x,y,z} im Raum mittels Drehmatrix Rmat
    Args:
        k_grid_center:  Vektoren des Gitters im Koordinatenursprung {x,y,z}
        k0:             Verschiebungsvektor auf Schnittpunkt der Bänder
        u_axis          ursprüngliche Hauptachse des k-Gitters z.B. (0,0,1)
        a_axis:         Zielachse des neuen Gitters z.B. (0,1,1)
        decimals:       legt fest, auf wie viele Nachkommastellen die Pfadvektoren gerundet werden, standart:12
    Return:
        k_grid_rot:         Vektoren des rotierten k-Gitters am Ort der QE-Berechnungen {kx', ky', kz'}
        coords_rot          kpoints Koordinaten für QE des rotierten Gitters
    """
    if u_axis is None or a_axis is None:
        raise ValueError("Parameter 'u_axis' und 'a_axis' fehlen bei der Rotation") 
    
    print(f"----> ursprüngliche Hauptachse: {u_axis}")
    print(f"----> Zielachse des neuen Gitters: {a_axis}")

    def Rmat(axis, angle):
        """
        - Drehmatrix für Drehung um Achse axis um den Winkel angle
        """
        x = axis[0]
        y = axis[1]
        z = axis[2]
        return [[(1-np.cos(angle))*x*x+np.cos(angle)  , (1-np.cos(angle))*y*x-np.sin(angle)*z, (1-np.cos(angle))*z*x+np.sin(angle)*y],
                [(1-np.cos(angle))*x*y+np.sin(angle)*z, (1-np.cos(angle))*y*y+np.cos(angle)  , (1-np.cos(angle))*z*y-np.sin(angle)*x],
                [(1-np.cos(angle))*x*z-np.sin(angle)*y, (1-np.cos(angle))*y*z+np.sin(angle)*x, (1-np.cos(angle))*z*z+np.cos(angle)]]
    
    uvec = np.array(u_axis)
    avec = np.array(a_axis)
    uvec = uvec / np.linalg.norm(uvec) # Normierung
    avec = avec / np.linalg.norm(avec) # Normierung

    # Rotationsachse = Kreuzprodukt
    axis = np.cross(uvec, avec)
    axis = axis / np.linalg.norm(axis) # Normierung
    # Rotationswinkel
    """
    - für Einheitsvektoren gilt: u*v = cos(angle)
    - np.clip dient dazu, um numerische Rundungsfehler auszugleichen, damit es in np.arccos nicht zu nan kommt
    """
    angle = np.arccos(np.clip(np.dot(uvec, avec), -1.0, 1.0))
    # Rotationsmatrix
    R = np.array(Rmat(axis, angle))
    # Drehung des Gitters
    k_grid_rot = (R@k_grid_center.T).T
    k0 = np.array(k0)
    # Verschiebung auf k0
    k_grid_rot = k_grid_rot + k0

    coords_rot = []
    for k in k_grid_rot:
        kvec = np.round(k, decimals)
        c = str(kvec[0])+" "+str(kvec[1])+" "+str(kvec[2])+" "+str(1.0) # 1.0: gleichmäßige Gewichtung
        coords_rot.append(c)  
    return k_grid_rot, coords_rot

# --------------------------------------------------------------------------------------
# Plot des Gitters
# --------------------------------------------------------------------------------------

def plot_cube(ax,
              bounds=(-1, 1),
              alpha=0.1,
              face_color='cyan',
              edge_color='k',
              edge_width=1.5,
              edges=True):
    """
    Zeichnet einen 3D-Würfel mit optional transparenten Flächen und sichtbaren Kanten.

    Args:
        ax:             Achse aus Matplotblib
        bounds:         Grenzen des Würfels in allen drei Dimensionen (Standard: (-1, 1)).
        alpha:          Transparenz der Flächen (0 = durchsichtig, 1 = undurchsichtig).
        face_color:     Farbe der Würfelflächen.
        edge_color:     Farbe der Kanten.
        edge_width:     Linienstärke der Kanten.
        edges:          Sollen die Kanten gezeichnet werden?
    Return:
        ax
    """
    r = [bounds[0], bounds[1]]

    # Ecken
    v = [
        [r[0], r[0], r[0]], [r[1], r[0], r[0]],
        [r[1], r[1], r[0]], [r[0], r[1], r[0]],
        [r[0], r[0], r[1]], [r[1], r[0], r[1]],
        [r[1], r[1], r[1]], [r[0], r[1], r[1]],
    ]

    # Flächen
    faces = [
        [v[0], v[1], v[2], v[3]],
        [v[4], v[5], v[6], v[7]],
        [v[0], v[1], v[5], v[4]],
        [v[2], v[3], v[7], v[6]],
        [v[1], v[2], v[6], v[5]],
        [v[4], v[7], v[3], v[0]],
    ]

    # Flächen (wenn alpha > 0 oder face_color angegeben)
    if alpha > 0:
        cube = Poly3DCollection(
            faces,
            alpha=alpha,
            facecolor=face_color,
            edgecolor='none',  # Kanten separat zeichnen
        )
        ax.add_collection3d(cube)

    # Kanten separat zeichnen:
    if edges:
        edge_indices = [
            (0,1),(1,2),(2,3),(3,0),
            (4,5),(5,6),(6,7),(7,4),
            (0,4),(1,5),(2,6),(3,7)
        ]
        for s, e in edge_indices:
            ax.plot(
                [v[s][0], v[e][0]],
                [v[s][1], v[e][1]],
                [v[s][2], v[e][2]],
                color=edge_color,
                linewidth=edge_width, zorder=10
            )

    return ax

def plot_b19(ax,
             alpha=0.1,
             face_color='cyan',
             edge_color='k',
             edge_width=1.5,
             edges=True,
             labels=True,
             label_color='black'):
    """
    Zeichnet die 3D-Brillouin-Zone aus dem Bild mit optional transparenten
    Flächen, sichtbaren Kanten und Beschriftungen aller Symmetriepunkte.

    Args:
        ax:             Achse aus Matplotlib
        alpha:          Transparenz der Flächen (0 = durchsichtig, 1 = undurchsichtig)
        face_color:     Farbe der Flächen
        edge_color:     Farbe der Kanten
        edge_width:     Linienstärke der Kanten
        edges:          Sollen die Kanten gezeichnet werden?
        labels:         Sollen alle Symmetriepunkte beschriftet werden?
        label_color:    Farbe der Punktmarkierungen und Beschriftungen
    Return:
        ax
    """
    v = [
        [-0.4664256176, -0.3939746861,  0.5],  #  0: M4 (oben)
        [-0.5335743824,  0.3939746861,  0.5],  #  1: M2 (oben)
        [-0.4664256176,  0.6060253139,  0.5],  #  2: M  (oben)
        [ 0.4664256176,  0.3939746861,  0.5],  #  3: M4_rot
        [ 0.5335743824, -0.3939746861,  0.5],  #  4: M2_rot
        [ 0.4664256176, -0.6060253139,  0.5],  #  5: M_rot
        [-0.4664256176, -0.3939746861, -0.5],  #  6: M4 (unten)
        [-0.5335743824,  0.3939746861, -0.5],  #  7: M2 (unten)
        [-0.4664256176,  0.6060253139, -0.5],  #  8: M  (unten)
        [ 0.4664256176,  0.3939746861, -0.5],  #  9: M4_rot
        [ 0.5335743824, -0.3939746861, -0.5],  # 10: M2_rot
        [ 0.4664256176, -0.6060253139, -0.5],  # 11: M_rot
    ]

    faces = [
        [v[0], v[1], v[7], v[6]],
        [v[1], v[2], v[8], v[7]],
        [v[2], v[3], v[9], v[8]],
        [v[3], v[4], v[10], v[9]],
        [v[4], v[5], v[11], v[10]],
        [v[5], v[0], v[6], v[11]],
        [v[0], v[1], v[2], v[3], v[4], v[5]],
        [v[6], v[7], v[8], v[9], v[10], v[11]],
    ]

    # Flächen (wenn alpha > 0 oder face_color angegeben)
    if alpha > 0:
        cube = Poly3DCollection(
            faces,
            alpha=alpha,
            facecolor=face_color,
            edgecolor='none',  # Kanten separat zeichnen
        )
        ax.add_collection3d(cube)

    # Kanten zeichnen:
    if edges:
        edge_indices = [
            (0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0),
            (6, 7), (7, 8), (8, 9), (9, 10), (10, 11), (11, 6),
            (0, 6), (1, 7), (2, 8), (3, 9), (4, 10), (5, 11),
        ]
        for s, e in edge_indices:
            ax.plot(
                [v[s][0], v[e][0]],
                [v[s][1], v[e][1]],
                [v[s][2], v[e][2]],
                color=edge_color,
                linewidth=edge_width,
                zorder=10,
            )

    # Symmetriepunkte aus der Tabelle markieren und beschriften
    if labels:
        symmetry_points = {
            #r'$A$':      (-0.5000000000,  0.5000000000, 0.0000000000),
            #r'$B$':      ( 0.0000000000,  0.5000000000, 0.0000000000),
            #r'$B_2$':    ( 0.0000000000, -0.5000000000, 0.0000000000),
            r'$C$':      ( 0.5000000000,  0.0000000000, 0.5000000000),
            r'$C_2$':    (-0.5000000000,  0.0000000000, 0.5000000000),
            r'$D$':      ( 0.0000000000,  0.5000000000, 0.5000000000),
            r'$D_2$':    ( 0.0000000000, -0.5000000000, 0.5000000000),
            r'$E$':      (-0.5000000000,  0.5000000000, 0.5000000000),
            #r'$\Gamma$': ( 0.0000000000,  0.0000000000, 0.0000000000),
            r'$H$':      (-0.4664256176,  0.6060253139, 0.0000000000),
            r'$H_2$':    (-0.5335743824,  0.3939746861, 0.0000000000),
            r'$H_4$':    (-0.4664256176, -0.3939746861, 0.0000000000),
            r'$M$':      (-0.4664256176,  0.6060253139, 0.5000000000),
            r'$M_2$':    (-0.5335743824,  0.3939746861, 0.5000000000),
            r'$M_4$':    (-0.4664256176, -0.3939746861, 0.5000000000),
            #r'$Y$':      ( 0.5000000000,  0.0000000000, 0.0000000000),
            #r'$Y_2$':    (-0.5000000000,  0.0000000000, 0.0000000000),
            #r'$Z$':      ( 0.0000000000,  0.0000000000, 0.5000000000),
        }

        for name, (x, y, z) in symmetry_points.items():
            ax.scatter(x, y, z, color=label_color, s=25, zorder=15)
            ax.text(x, y, z + 0.03, f' {name}', color=label_color, fontsize=9, zorder=20)

    return ax

def plot_grid(grid: list,
              k0: list,
              title: str,
              u: list=None,
              R: float=None,
              a: list=None,
              r: float=None,
              v: list=None,
              phi_steps: int=None,
              center_grid: bool=False):
    """
    - verwendet die Funktionen calc_coords und plot_cube als Hilfsfunktionen
 
    - Funktion plottet das grid zusammen mit den Pfadvektoren.

    Args:
        grid:       Vektoren des k-Gitters
        k0:         Verschiebungsvektor auf Schnittpunkt der Bänder
        u:          (ux,uy,uz) Einheitsvektor der Ursprungsgerade, um die gedreht wird
        R:          Radius für den Einheitsvektor u
        a:          (ax, ay, az) - Einheitsvektor für Anfangspfad, der orthogonal zu u liegt
        r:          Radius für den Einheitsvektor a
        v:          (vx, vy, vz) - Verschiebevektor für den Anfangspfad
        phi_steps:  Anzahl der Zwischenpfade zwischen 0° und 180°
        title:      Titel der Abbildung
        center_grid: Wird aktiviert, wenn das Gitter im Koordinatenursprung {x,y,z} geplottet wird.
    """
    k0 = np.array(k0)
    

    fig = plt.figure(figsize=(FIGWIDTH,FIGWIDTH*HFACTOR))
    ax = fig.add_subplot(projection='3d')

    if all(param is not None for param in (u, R, a, r, v, phi_steps)) and not center_grid: 
        uvec = np.multiply(np.array(u), R)
        vvec = np.array(v)
        ax.plot([0,uvec[0]], [0,uvec[1]], [0,uvec[2]], "o", color="red")
        ax.plot([0,uvec[0]], [0,uvec[1]], [0,uvec[2]], "-", color="black")
        ax.plot([uvec[0]+vvec[0]], [uvec[1]+vvec[1]], [uvec[2]+vvec[2]], "o", color="red")
        ax.plot([uvec[0],uvec[0]+vvec[0]], [uvec[1],uvec[1]+vvec[1]], [uvec[2],uvec[2]+vvec[2]], "-", color="black")
        ax.plot([k0[0]], [k0[1]], [k0[2]], "o", color="lime")
        ax.plot([uvec[0]+vvec[0], k0[0]], [uvec[1]+vvec[1], k0[1]], [uvec[2]+vvec[2], k0[2]], "-", color="black")

        # Anfangspfad
        vecs, _, _, _, _ = calc_coords(u, R, a, r, v, phi_steps, 3, 0, 360)

        array = vecs[0]
        x_data = [array[0][0], array[1][0]]
        y_data = [array[0][1], array[1][1]]
        z_data = [array[0][2], array[1][2]]
        ax.plot(x_data, y_data, z_data, "o", color="blue")
        ax.plot(x_data, y_data, z_data, "-", color="blue")

        # gedrehte Pfade
        for array in vecs[1:]:
            x_data = [array[0][0], array[1][0]]
            y_data = [array[0][1], array[1][1]]
            z_data = [array[0][2], array[1][2]]
            ax.plot(x_data, y_data, z_data, "o", color="black")
            ax.plot(x_data, y_data, z_data, "-", color="black")

    # Würfel
    if not center_grid:
        #plot_cube(ax, (-0.5, 0.5), alpha=0.0, face_color='cyan', edge_color='black', edge_width=0.5)
        # B19'
        plot_b19(ax, alpha=0.0, face_color='cyan', edge_color='black', edge_width=0.5)

    # k_grid
    ax.scatter(grid[:, 0], grid[:, 1], grid[:, 2], **SCATTER_CONFIG)

    if center_grid:
        ax.set(xlabel="x", ylabel="y", zlabel="z")
    else:
        ax.set(xlabel=r"$\vec{k}_x$", ylabel=r"$\vec{k}_y$", zlabel=r"$\vec{k}_z$")
        ax.set_xlim(-0.6, 0.6)
        ax.set_ylim(-0.6, 0.6)
        ax.set_zlim(-0.6, 0.6)

    #ax.axis('off')
    #ax.set_box_aspect((1, 1, 1))
    #ax.view_init(elev=31, azim=144) # Punkt 1
    #ax.view_init(elev=35.26, azim=45) # Punkt 2

    if TITEL:
        plt.title(f"{title}")
    if SAVE:
        plt.savefig(f"{DATEIENNAME}.jpg", bbox_inches=BBOX)
        plt.savefig(f"{DATEIENNAME}.png", bbox_inches=BBOX)
        plt.savefig(f"{DATEIENNAME}.pdf", bbox_inches=BBOX)
    if SHOW:
        plt.show()

# ######################################################################################
# DFT Berechnungen durch Quantum Espresso
# ######################################################################################

# --------------------------------------------------------------------------------------
# Funktionen zum Ändern der Quantum Espresso (QE) config-Dateien
#   - ändern von namelist
#   - ändern der k-Punkte
# --------------------------------------------------------------------------------------

def change_config_namelist(path_in: str,
                           namelist: str,
                           new_value: int):
    """
    - verändert den Wert eines Namelist-Parameters auf einen neuen Wert und speichert die neue in-Datei

    Args:
        path_in:    Pfad der in-Datei von QE
        namelist:   Namelist-Parameter
                    z.B."ecutwfc"
        new_value:  neuer Wert des Namelist-Parameters
                    z.B. 12
    """
    filename = path_in.split("/")[-1]
    file = open(path_in, "r")
    file_lines = file.readlines()
    file.close()

    new_lines = []
    for line in file_lines:
        if re.search(namelist, line):
            part = line.split("= ")
            new_line = str(part[0])+"= "+str(new_value)
            print(f"----> {line} > {new_line}")
            new_lines.append(new_line)
            continue       
        new_lines.append(line)

    tmp_file_path = os.path.join(config.path_tmp(), filename)
    new_file = open(tmp_file_path, 'w')
    for line in new_lines:
        new_file.write(line)
    new_file.close()
    shutil.copyfile(tmp_file_path, path_in)

def change_config_kpoints(path_in: str,
                          new_values: list,
                          card: str = "K_POINTS {crystal_b}"):
    """
    - Modifikation der Funktion change_config_card, speziell für um eine Liste von k-Punkten zu ändern
    - verändert den Wert eines card-Parameters auf eine Liste neuer Werte und speichert die neue in-Datei

    Args:
        path_in:    Pfad der in-Datei von QE
        new_value:  Liste der neuen Parameter (Pfad der K-Punkte)
                    z.B. [[0.5, 0], [-0.5, 0]]
        card:       card-Parameter
                    Hier:  "K_POINTS {crystal_b}"
    """
    filename = path_in.split("/")[-1]
    file = open(path_in, "r")
    file_lines = file.readlines()
    file.close()

    new_lines = []
    continue_again = False
    for i in range(len(file_lines)):
        if re.search(card, file_lines[i]):
            new_lines.append(file_lines[i])
            new_lines.append(" "+str(len(new_values))+"\n")
            #print(">"+" "+str(len(new_values)))
            for line in new_values:
                new_line = " "+str(line)+"\n"
                new_lines.append(new_line)
                #print(">"+" "+str(line))
            continue_again = True
            continue
        if continue_again == True:
            continue
        new_lines.append(file_lines[i])
    
    tmp_file_path = os.path.join(config.path_tmp(), filename)
    new_file = open(tmp_file_path, 'w')
    for line in new_lines:
        new_file.write(line)
    new_file.close()
    shutil.copyfile(tmp_file_path, path_in)

# --------------------------------------------------------------------------------------
# Berechnungen der Bandenergien
# --------------------------------------------------------------------------------------

def model_calc(coords: list,
               p_str: str,
               n_str: str,
               datlabel: str,
               enable_logging: bool = True):
    """
    - verwendet die Funktion change_config_kpoints als Hilfsfunktion

    - QE wird auf dem Gitter ausgeführt (analog zu qe_thz_calc)
    - zusätzlich wird die scf-xml-Datei im tmp-Ordner gespeichert
    - optional werden die Zeitstempel der Rechnung in der Text.Datei log gespeichert
    - ausführliche Kommentare siehe Code

    Args:
        coords:         Liste der kpoints Koordinaten für Quantum Espresso
        p_str:          halbe Kantenlängen (p1, p2, p2) des Gitters als string (für Dateienpfad)
        n_str:          Anzahl der Datenpunkte (n1, n2, n3) als string (für Dateienpfad)
        datlabel:       Label in Dateienname
        enable_logging: Sollen das log und die print-Ausgabe für die Rechenzeiten aktiv sein?
    """
    # Laden der Ordner-Struktur
    suffix = config.suffix(datlabel, p_str, n_str)
    bt2_working_directory = config.bt2_working_directory # main_directory/tmp_prefix
    qe_working_directory = config.qe_working_directory # main_directory/prefix
    path_scf_in = config.path_scf_in() # main_directory/qe_working_directory/prefix.scf.in
    path_scf_out = config.path_scf_out() # main_directory/qe_working_directory/prefix.scf.out
    path_nscf_in = config.path_nscf_in() # main_directory/qe_working_directory/prefix.nscf.in
    path_nscf_out = config.path_nscf_out() # main_directory/qe_working_directory/.nscf.out
    path_tmp_directory = config.path_tmp_directory(datlabel, p_str, n_str) # main_directory/prefix_tmp/suffix
    path_out_directory = config.path_out_directory(datlabel, p_str, n_str) # main_directory/prefix_out/suffix
    path_COPY_directory = config.path_COPY_directory() # main_directory/tmp_prefix_COPY
    path_xml = config.path_xml(datlabel, p_str, n_str) # main_directory/prefix_tmp/suffix/prefix.xml
    path_scf_xml = config.path_scf_xml_() # main_directory/tmp_prefix_COPY/prefix.xml
    path_scf_xml_COPY_directory = config.path_scf_xml_COPY_directory(datlabel, p_str, n_str) # main_directory/prefix_out/suffix/scf
    path_nscf_xml_COPY_directory = config.path_nscf_xml_COPY_directory(datlabel, p_str, n_str) # main_directory/prefix_out/suffix/scf/prefix.mxl
    path_log = config.path_log() # main_directory/qe_working_directory/log/log
    
    # log Funktion und Start des Log zum Speichern der Rechenzeiten
    start_time = None
    log_file = None
    def log(message, log_file):
        """ Zur Erstellung des Log """
        nonlocal start_time
        if enable_logging and start_time is not None:
            elapsed = time.time() - start_time
            full_message = f"----> {elapsed:.2f} s --- {message}"
            print(full_message)
            if log_file:
                print(full_message, file=log_file)
            start_time = time.time()
    
    if enable_logging:
        start_time_0 = time.time()
        start_time = time.time()
        log_file = open(path_log, "w")
        print(f"----> {suffix}", file=log_file)

    # führe scf-Rechnung mit Konfigurationsdatei aus Ordner prefix aus, falls diese noch nicht durchgeführt wurde 
    # kopiere die Daten der scf-Rechnung aus tmp_prefix nach tmp_prefix_COPY
    if not os.path.exists(bt2_working_directory):
        os.makedirs(bt2_working_directory)
        log("scf-Rechnung wird durchgeführt", log_file)

        num_cores = config.num_cores
        num_pool = config.num_pool
        if num_cores > 1:
            print(f"----> Parallele Berechnung mit {num_cores} Kernen")
            process_scf = subprocess.Popen(f"cd {qe_working_directory} && mpirun -np {num_cores} pw.x -npool {num_pool} -in {path_scf_in} > {path_scf_out}", shell=True, stdout=subprocess.DEVNULL)
        else:
            process_scf = subprocess.Popen(f"cd {qe_working_directory} && pw.x -in {path_scf_in} > {path_scf_out}", shell=True, stdout=subprocess.DEVNULL)

        process_scf.wait()
        config.copy_folder(bt2_working_directory, path_COPY_directory)

    # kopiere die xml-Datei der scf-Rechnung aus tmp_prefix_COPY nach prefix_out/suffix/scf
    shutil.copy(path_scf_xml, path_scf_xml_COPY_directory)       
    log("scf-Rechnung DONE", log_file)
    
    # die k-Punkte der prefix.nscf.in Datei im Ordner prefix werden angepasst
    change_config_kpoints(path_nscf_in, coords)
    print("----> k-Punkte geändert")

    # führe die nscf-Rechnung aus
    print("----> nscf-Rechnung wird durchgeführt")

    num_cores = config.num_cores
    num_pool = config.num_pool
    if num_cores > 1:
        print(f"----> Parallele Berechnung mit {num_cores} Kernen")
        process_nscf = subprocess.Popen(f"cd {qe_working_directory} && mpirun -np {num_cores} pw.x -npool {num_pool} -in {path_nscf_in} > {path_nscf_out}", shell=True, stdout=subprocess.DEVNULL)
    else:
        process_nscf = subprocess.Popen(f"cd {qe_working_directory} && pw.x -in {path_nscf_in} > {path_nscf_out}", shell=True, stdout=subprocess.DEVNULL)

    process_nscf.wait()
    log("nscf-Rechnung DONE", log_file)

    # kopiere Daten:
    # - Daten der nscf-Rechnung aus tmp_prefix nach prefix_tmp/suffix
    # - alle Daten des Konfigurationsordners prefix nach prefix_out/suffix
    # - xml-Datei der nscf-Rechnung von prefix_tmp/suffix nach prefix_out/suffix/nscf
    config.copy_folder(bt2_working_directory, path_tmp_directory)
    config.copy_folder(qe_working_directory, path_out_directory)
    shutil.copy(path_xml, path_nscf_xml_COPY_directory)
    
    # lösche alle (nscf)-Dateien im tmp_prefix Ordner
    config.delete_folder(bt2_working_directory)

    # kopiere alle scf-Dateien von tmp_prefix_COPY nach tmp_prefix
    config.copy_folder(path_COPY_directory, bt2_working_directory)
    log("Kopieren DONE", log_file)

    if enable_logging and log_file:
        print("----> %.2f s --- Calculation DONE" % (time.time() - start_time_0))
        print("----> %.2f s --- Calculation DONE" % (time.time() - start_time_0), file=log_file)
        print("")     
        log_file.close()

# --------------------------------------------------------------------------------------
# Berechnungen der Matrix-Impuls-Elemente
# --------------------------------------------------------------------------------------

def calc_mme(p_str: str,
             n_str: str,
             datlabel: str,
             enable_logging: bool = True):
    """
    - verwendet Funktion change_config_namelist als Hilfsfunktion

    - Funktion setzt voraus, dass bereits scf als auch nscf - Rechnungen durchgeführt wurden
    - Funktion führt bands.x von QE mithilfe der Confgi-Datei prefix_bands_x.in aus

    Struktur von bands_x.in:

    &bands
     prefix = 'prefix',
     outdir = '../prefix_tmp/suffix'
     lp = .true.
     filp = 'prefix_p_avg.dat'
     lsym = .false.
     /

    Args:
        p_str:          halbe Kantenlängen (p1, p2, p2) des Gitters als string (für Dateienpfad)
        n_str:          Anzahl der Datenpunkte (n1, n2, n3) als string (für Dateienpfad)
        datlabel:       Label in Dateienname
        enable_logging: Sollen das log und die print-Ausgabe für die Rechenzeiten aktiv sein?
    """
    # Laden der Ordner-Struktur
    suffix = config.suffix(datlabel, p_str, n_str)
    qe_working_directory = config.qe_working_directory
    path_bands_x_in = config.path_bands_x_in()
    path_bands_x_out = config.path_bands_x_out()
    path_out_directory = config.path_out_directory(datlabel, p_str, n_str)
    path_log = config.path_log()+"_vme_calc"
    path_scf_xml_COPY_directory = config.path_scf_xml_COPY_directory(datlabel, p_str, n_str)
    path_nscf_xml_COPY_directory = config.path_nscf_xml_COPY_directory(datlabel, p_str, n_str)
    path_scf_in = config.path_scf_in()
    path_scf_in_out_directory = config.path_scf_in_out_directory(datlabel, p_str, n_str)
    path_nscf_in = config.path_nscf_in()
    path_nscf_in_out_directory = config.path_nscf_in_out_directory(datlabel, p_str, n_str)

    # Überprüfe, ob der QE Patch dft2kp verwendet wird
    with open(path_bands_x_in, "r") as txt_file:
        for line in txt_file:
            lines = line.strip()
            # Leerzeichen und Punkte entfernen
            lines = lines.lower().replace(" ", "").replace(".", "")
            if "lallp=true" in lines:
                print(f"----> dft2kp Parameter lallp=true in Eingabedatei {path_bands_x_in} gefunden.")

    # log Funktion und Start des Log zum Speichern der Rechenzeiten
    start_time = None
    log_file = None
    def log(message, log_file):
        """ Zur Erstellung des Log """
        nonlocal start_time
        if enable_logging and start_time is not None:
            elapsed = time.time() - start_time
            full_message = f"----> {elapsed:.2f} s --- {message}"
            print(full_message)
            if log_file:
                print(full_message, file=log_file)
            start_time = time.time()
    
    if enable_logging:
        start_time_0 = time.time()
        start_time = time.time()
        log_file = open(path_log, "w")
        print(f"---->{suffix}", file=log_file)

    # teste, ob xml-Dateien der scf und nscf Rechnungen im Ordner prefix_out/suffix/scf und prefix_out/suffix/nscf vorliegen. - das soll abfragen, ob beide Berechnungen bereits durchgeführt wurden
    if not (os.path.exists(path_scf_xml_COPY_directory) and os.path.exists(path_nscf_xml_COPY_directory)):
        raise ValueError("Die xml-Dateien der scf und nscf-Rechnungen liegen nicht vor. Bitte diese Rechnungen vorher ausführen!")
    
    # Prüfe, ob die scf und nscf-Dateien in den Ordnern prefix und prefix_out/suffix übereinstimmen
    if not filecmp.cmp(path_scf_in, path_scf_in_out_directory):
        raise ValueError(f"Die scf-Dateien der Ordner {path_scf_in} und {path_scf_in_out_directory} stimmen nicht überein!")
    if not filecmp.cmp(path_nscf_in, path_nscf_in_out_directory):
        raise ValueError(f"Die nscf-Dateien der Ordner {path_nscf_in} und {path_nscf_in_out_directory} stimmen nicht überein!")

    # ändere outdir Konfiguration der bands_x.in-Datei
    change_config_namelist(path_bands_x_in, "outdir", f"'../{config.prefix}_tmp/{suffix}'")
    # ändere filp-Name in bands_x.in-Datei
    change_config_namelist(path_bands_x_in, "filp", f"'{config.prefix}_p_avg.dat'")

    # führe bands_x Rechnung aus
    print("----> bands_x-Rechnung wird durchgeführt")

    process_bands_x = subprocess.Popen(f"cd {qe_working_directory} && bands.x -in {path_bands_x_in} > {path_bands_x_out}", shell=True, stdout=subprocess.DEVNULL)
    process_bands_x.wait()
    log("bands_x-Rechnung DONE", log_file)

    # kopiere Daten des Konfigurationsordners prefix nach prefix_out/suffix
    config.copy_folder(qe_working_directory, path_out_directory)

    if enable_logging and log_file:
        print("----> %.2f s --- Calculation DONE" % (time.time() - start_time_0))
        print("----> %.2f s --- Calculation DONE" % (time.time() - start_time_0), file=log_file)  
        log_file.close()

# ######################################################################################
# Koordinatentransformationen
# ######################################################################################

def scale_grid(df: pd.DataFrame,
               k_grid_center: list,
               p: list,
               grid_type: str):
    """
    - Funktion skaliert das Gitter im Zentrum {x,y,z} auf das Intervall [-1,1]
    - dabei wird die längste Achse verwendet (np.max(p))
    Args:
        df:             Pandas Dataframe
        k_grid_center:  Vektoren des Gitters im Koordinatenursprung {x,y,z}
        p:              Kantenlängen (je nach grid_type)
        grid_type:      definiert Form des Gitters (regular oder cylindrical)
    Return:
        df:             das um die neuen Koordinaten erweiterte Dataframe
    """
    if grid_type == "regular":
        p_max = np.max(p) # max([x_max, y_max, z_max])
    elif grid_type == "cylindrical":
        p_max = np.max(p) # max([Radius, 0, halbe Höhe in Richtung z_axis])
    else:
        raise ValueError(f"Folgende grid_type sind momentan möglich:\n regular\n cylindrical")
    
    x_scaled = k_grid_center[:, 0]/p_max
    y_scaled = k_grid_center[:, 1]/p_max
    z_scaled = k_grid_center[:, 2]/p_max

    df.insert(0, "x_scaled", x_scaled)
    df.insert(1, "y_scaled", y_scaled)
    df.insert(2, "z_scaled", z_scaled)
    return df

def path_transformation(df: pd.DataFrame,
                        a_coeffs: list,
                        b_coeffs: list,
                        modeltype_path: str,
                        coord_basis: str,
                        bounds: list,
                        tol: float = 1e-7,
                        xatol: float = 1e-8):
    """
    - verwendet Funktionen aus qe_model_pathmodels.py

    - Funktion tranformiert das Gitter im Zentrum {x,y,z} oder {x_scaled,y_scaled,z_scaled} auf die Koordinaten {t,rho,phi} entlang des Pfades r(t)
    - gilt nicht für den Pfad 2B. Das Koordinatensystem bezieht sich immer auf Punkt 2A

    Args:
        df:                 Pandas Dataframe
        a_coeffs, b_coeffs: Koeffizienten der quadratischen Raumkurve
        modeltype_path:     Modell des Pfades der Schnittpunktumgebung
        coord_basis:        Koordinatensystem im Zentrum, das transformiert wird. Bislang:
                            "xyz": das nicht-skalierte Koordinatensystem im Zentrum
                            "xyz_scaled": das skalierte Koordniatensystem im Zentrum 
        bounds:             Intervall für t, in dem minimize_scalar nach dem Minmum sucht: (t_min, t_max)
        tol:                Toleranz für Nichtorthogonalität von Versatz- und Tangentenvektor
        xatol:              Toleranz in der minimize_scalar Funktion
    Return:
        df:                 das um die neuen Koordinaten erweiterte Dataframe   
    """
    # Lade Koordinatenachsen, auf dem der Pfad angefittet wurde
    if coord_basis == "xyz":
        axes = ("x", "y", "z")
    elif coord_basis == "xyz_scaled":
        axes = ("x_scaled", "y_scaled", "z_scaled")
    else:
        raise ValueError(f"coord_basis={coord_basis}; Falsches Basis-Koordinatensystem für Pfad-Transformation! Verfügbar:\n xyz\n xyz_scaled")
    
    x_ax, y_ax, z_ax = df[f"{axes[0]}"], df[f"{axes[1]}"], df[f"{axes[2]}"]

    # Berechne neue Koordinaten und füge sie dem Dataframe hinzu
    if modeltype_path=="path_point1":
        t = pathmodels.find_t_for_xyz(x_ax, y_ax, z_ax, pathmodels.r_point1, bounds, xatol, a=a_coeffs, b=b_coeffs)
        r, T, B, N, kappa, v = load_path(modeltype_path, t, a_coeffs, b_coeffs)
        V = pathmodels.v_vector(x_ax, y_ax, z_ax, r)
    elif modeltype_path=="path_point2A":
        t = pathmodels.find_t_for_xyz(x_ax, y_ax, z_ax, pathmodels.r_point2A, bounds, xatol)
        r, T, B, N, kappa, v = load_path(modeltype_path, t)
        V = pathmodels.v_vector(x_ax, y_ax, z_ax, r)
    elif modeltype_path=="path_point3":
        t = pathmodels.find_t_for_xyz(x_ax, y_ax, z_ax, pathmodels.r_point3, bounds, xatol)     
        r, T, B, N, kappa, v = load_path(modeltype_path, t)
        V = pathmodels.v_vector(x_ax, y_ax, z_ax, r)
    elif modeltype_path=="path_point1_center":
        t = pathmodels.find_t_for_xyz(x_ax, y_ax, z_ax, pathmodels.r_point1_center, bounds, xatol)
        r, T, B, N, kappa, v = load_path(modeltype_path, t)
        V = pathmodels.v_vector(x_ax, y_ax, z_ax, r)
    else:
        raise ValueError(f"Falscher Parameter: modeltype_path={modeltype_path}; verfügbar:\n path_point1 \n path_point2A \n path_point3 \n path_point1_center")

    t, rho, phi = pathmodels.new_coordinates(t, T, N, B, V, kappa, tol)

    # 1. Bestehende Spalten umbenennen und neue hinzufügen
    df = df.rename(columns={"t": "t_def", "rho": "rho_def", "phi": "phi_def"})

    df.insert(0, "t", t)
    df.insert(1, "rho", rho)
    df.insert(2, "phi", phi)
    return df

# ######################################################################################
# Analyse und Anpassung des pandas-Dataframes
# ######################################################################################

# --------------------------------------------------------------------------------------
# Auslesen der Ausgabedateien von QE
# --------------------------------------------------------------------------------------

def model_xml_to_df(k0: list,
                    p_str: str,
                    n_str: str,
                    k_grid_center: list,
                    datlabel: str,
                    bandnumbers: list = None,
                    t_grid: list = None,
                    v_grid: list = None,
                    dV_list: list = None):
    """
    - lädt Daten aus der xml-Datei von QE und die Vektoren des k-Gitters im Koordinatenursprung
    - Funktion vergleicht fermi-Energien zwischen scf-Rechnung und nscf-Rechnung
    - falls Fermi-Energien unterschiedlich, wird die Fermi-Energie der scf-Rechnung übernommen

    Args:
        k0:             Verschiebungsvektor auf Schnittpunkt der Bänder
        p_str:          halbe Kantenlängen (p1, p2, p2) des Gitters als string (für Dateienpfad)
        n_str:          Anzahl der Datenpunkte (n1, n2, n3) als string (für Dateienpfad)
        k_grid_center:  Vektoren des Gitters im Koordinatenursprung {x,y,z}
        datlabel:       (str) datlabel des ersten Dataframes
        bandnumners:    Auswahl der Bänder.
                        Werden genau zwei Bänder gewählt, wird die Differenz berechnet.
        t_grid:         Vektoren des Gitters im Pfad-Koordinatensystem {t,rho,phi}
        v_grid:         Vektoren der Komponenten {t, vN, vB}
        dV_list:        Liste der Volumenelemente
    Return:
        df:             unveränderte Daten der xml-Datei als Dataframe, inklusive der Gitter im Zentrum und k0
        new:            Dataframe nach Auswahl bestimmter Bänder und Umrechnung in eV
    """
    path_scf_xml = config.path_scf_xml_copy(datlabel, p_str, n_str)
    path_nscf_xml = config.path_nscf_xml_copy(datlabel, p_str, n_str)
    
    tree = ET.parse(path_nscf_xml)
    root = tree.getroot()
    # Liste von Dictionaries mit dn Einträgen aus dem xml-File
    dicts = [] 
    for type_tag in root.findall("output/band_structure/ks_energies"):

        k_point = type_tag.find("k_point").text.strip().split()
        k_point = list(map(float, k_point))
        line = {"kx": k_point[0], "ky": k_point[1], "kz": k_point[2]}

        eigenvalues = type_tag.find("eigenvalues").text.strip().split()
        eigenvalues = list(map(float, eigenvalues))
        for j in range(len(eigenvalues)):
                line.update({f"band{j}": eigenvalues[j]})

        dicts.append(line)    

    # Füge alle Dictionaries mit jeweils gleichen Keys zusammen
    merged = {} 
    for d in dicts:
        for key, value in d.items():
            merged.setdefault(key, []).append(value)
        
    # Erstellung des Pandas-Dataframe
    df = pd.DataFrame(merged)
    #print(df.shape[0])
    
    # Füge kx0-Vektoren hinzu
    df["kx0"] = [k0[0]] * df.shape[0]
    df["ky0"] = [k0[1]] * df.shape[0]
    df["kz0"] = [k0[2]] * df.shape[0]

    # Füge Fermi-Energie hinzu
    nscf_fermi_node = root.find("output/band_structure/fermi_energy")
    nscf_fermi_energy = float(nscf_fermi_node.text)

    tree2 = ET.parse(path_scf_xml)
    root2 = tree2.getroot()
    scf_fermi_node = root2.find("output/band_structure/fermi_energy")
    scf_fermi_energy = float(scf_fermi_node.text)

    if not nscf_fermi_energy == scf_fermi_energy:
        print("----> ACHTUNG: Fermi-Energien von scf-Rechnung und nscf-Rechnung sind nicht identisch:")
        print(f"----> scf:  {scf_fermi_energy}")
        print(f"----> nscf: {nscf_fermi_energy}")
        print("----> übernehme Fermi-Energie der scf-Rechnung")
        fermi_energy = scf_fermi_energy
    else:
        fermi_energy = nscf_fermi_energy

    df["fermi_energy"] = [fermi_energy] * df.shape[0]

    # Füge Vektoren des k-Gitters im Koordinatenursprung hinzu
    df["x"] = k_grid_center[:, 0]
    df["y"] = k_grid_center[:, 1]
    df["z"] = k_grid_center[:, 2]

    # Füge Pfad-Koordinatensystem hinzu
    if t_grid is not None:
        df["t"] = t_grid[:, 0]
        df["rho"] = t_grid[:, 1]
        df["phi"] = t_grid[:, 2]
    else:
        df["t"] = np.ones_like(df["x"])
        df["rho"] = np.ones_like(df["x"])
        df["phi"] = np.ones_like(df["x"])
    
    # Füge V-Vektoren des Pfad-Koordinatensystems hinzu falls vorhanden
    if v_grid is not None:
        df["vN"] = v_grid[:, 1]
        df["vB"] = v_grid[:, 2]
    else:
        df["vN"] = np.ones_like(df["x"])
        df["vB"] = np.ones_like(df["x"])

    # Füge Volumenelemente der Koordinaten hinzu
    if dV_list is not None:
        df["dV"] = dV_list
    else:
        df["dV"] = np.zeros_like(df["x"])

    # -------------------------------------------------------------------

    # Erzeuge Dataframe
    if bandnumbers is not None:
        new = df[["x", "y", "z", "kx", "ky", "kz", "kx0", "ky0", "kz0", "t", "rho", "phi", "vN", "vB", "dV", "fermi_energy"]].copy()
        for i in range(len(bandnumbers)):
                new[f"band{i}"] = (df[f"band{bandnumbers[i]}"] - df["fermi_energy"])/units.eV
        
        new["fermi_energy"] = new["fermi_energy"]/units.eV

    if bandnumbers is not None and len(bandnumbers) == 2:
        new["diff"] = abs(new["band0"] - new["band1"])
    
    pd.options.mode.chained_assignment = None # Deaktiviert Index Warnung von Pandas
    new['index1'] = new.index # füge Indizes der Peaks als Spalte hinzu
    return df, new

def mme_to_df(p_str: str,
              n_str: str,
              datlabel: str,
              bandnumbers: list = None):
    """
    Mit dft2pk Patch:
    - Funktion liest ALLE Real- und Imaginärteile der Impuls-Matrix Elemente(MME) aus der filp-Datei aus. 

    Ohne dft2pk:
    - Ausgabe der Betragsquadrate der Impuls-Matrix-Elemente, die QE ohne Patch liefert. 
    - die Betragsquadrate der Impuls-Matrix-Elemente sind:
        - |<n|p|m>|**2, wobei n=vorletztes Band, m=letztes Band
        - d.h. nur die k-Punkte werden berücksichtigt, bei denen En unterhalb der Fermi-Energie und Em oberhalb der Fermi-Energie liegt
    
    Args: 
        p_str:          halbe Kantenlängen (p1, p2, p2) des Gitters als string (für Dateienpfad)
        n_str:          Anzahl der Datenpunkte (n1, n2, n3) als string (für Dateienpfad)
        datlabel:       Label in Dateienname
        bandnumbers:    Legt fest, zwischen welchen Bändern die MME extrahiert werden.
    Return:
        df:     Pandas Dataframe (siehe oben)
    """
    # Laden der Ordner-Struktur
    path_p_avg = config.path_p_avg_copy(datlabel, p_str, n_str) # main_directory/prefix_out/suffix/prefix_p_avg.dat
    path_bands_x_in_copy = config.path_bands_x_in_copy(datlabel, p_str, n_str) # main_directory/prefix_out/suffix/prefix.bands_x.in
    path_nscf_xml_copy = config.path_nscf_xml_copy(datlabel, p_str, n_str)

    print(f"----> Ausgewählte Bänder: {bandnumbers} (Zählung beginnt bei 0)")
    # Suchen des <nk> innerhalb der xml-Datei
    tree = ET.parse(path_nscf_xml_copy)
    root = tree.getroot()
    nk_element = root.find('.//k_points_IBZ/nk')
    if nk_element is not None:
        nk = int(nk_element.text)
        print(f"----> Anzahl der k-Punkte: {nk}")
    else:
        print("----> Das Element <nk> wurde nicht gefunden.")

    # Überprüfe, ob der QE Patch dft2pk verwendet wird
    dft2pk = False
    with open(path_bands_x_in_copy, "r") as txt_file:
        for line in txt_file:
            lines = line.strip()
            # Leerzeichen und Punkte entfernen
            lines = lines.lower().replace(" ", "").replace(".", "")
            if "lallp=true" in lines:
                print(f"----> dft2pk Parameter lallp=true in Eingabedatei {path_bands_x_in_copy} gefunden - EXTRAHIERE ALLE MME.")
                dft2pk = True
   
    print(f"----> Pfad der p_avg-Datei: {path_p_avg}")

    data = []
    # Extrahieren der Zahlen für jede Zeile des Datafiles
    with open(path_p_avg, 'r') as txt_file:
        for p_line in txt_file:
            # ersetze Zeichen, dient dazu die erste Zeile richtig einzulesen
            p_line = p_line.replace("=", " ").replace(",", " ")
            parts = p_line.split()
            numbers = []
            for p in parts:
                # alles außer Zahlen wird ignoriert.
                try:
                    numbers.append(float(p))
                except ValueError:
                    continue
            data.append(numbers)

    try:
        nks = int(data[0][1])
        print(f"----> Anzahl der k-Punkte wurde der p_avg.dat entnommen.")
    except:
        nks = nk
        print(f"----> Anzahl der k-Punkte wurde der nscf-XML Datei entnommen.")

    if dft2pk:
        # Daten 
        nbnd = int(data[0][0])
        print(f"----> Anzahl der Bänder: {nbnd}")
        print(f"----> Anzahl der k-Punkte: {nks}")

        block = math.ceil(2*nbnd/6) # Anzahl der Zeilen pro Datenblock
        line0 = 1                   # Zeile mit k-Koordinaten
        line1 = line0+1             # Zeile mit 1 (kx)
        line2 = line1+nbnd*block+1  # Zeile mit 2 (ky)
        line3 = line2+nbnd*block+1  # Zeile mit 3 (kz)

        # Konsistenzprüfung
        len_rows = 1 + nks * (1 + 3 * (1 + nbnd * block))
        if len(data) != len_rows:
            raise ValueError("----> Anzahl erwarteter Zeilen passt nicht. Fehler in der Funktion mme_to_df()")
        if len(data[4]) != 6:
            raise ValueError(f"----> Die Breite der Blöcke passt nicht: {len(data[4])} != 6")
        
        k_points = []  # k-Punkte
        nbnd_occ = []  # Anzahl der besetzten Bänder
        re_k = []      # Realteile aller k-Punkte
        im_k = []
        abs2_k = []
        for k in range(nks):
            k_points.append(data[line0][0:3])  # k-Punkte
            nbnd_occ.append(data[line0][3])    # Anzahl der besetzten Bänder

            re_p = [] # Realteil aller p-Richtungen 
            im_p = []
            abs2_p = []
            for linep in (line1, line2, line3):
                lineb = linep+1     # Erste Zeile eines p-Plocks
                re_b = []           # Realteile aller Bänder
                im_b = []
                abs2_b = []
                for b in range(nbnd):
                    b_line = lineb+b*block  # Erste Zeile eines Blocks
                    re_b_b= []      # Realteile eines Bandes zum Nächsten
                    im_b_b = []     # Imaginärteile eines Bandes
                    abs2_b_b = []
                    for b_b in range(block):
                        b_b_line = b_line+b_b
                        re_terms = data[b_b_line][::2]
                        im_terms = data[b_b_line][1::2]
                        abs2_terms = [r**2 + i**2 for r, i in zip(re_terms, im_terms)]
                        re_b_b.extend(re_terms)   
                        im_b_b.extend(im_terms)
                        abs2_b_b.extend(abs2_terms)
                    re_b.append(re_b_b)
                    im_b.append(im_b_b)
                    abs2_b.append(abs2_b_b)
                re_p.append(re_b)
                im_p.append(im_b)
                abs2_p.append(abs2_b)
            re_k.append(re_p)
            im_k.append(im_p)
            abs2_k.append(abs2_p)
            line0 = line3+nbnd*block+1
            line1 = line0+1
            line2 = line1+nbnd*block+1
            line3 = line2+nbnd*block+1

        # Bänder auswählen
        if bandnumbers is not None:
            selected_bands = list(bandnumbers)
        else:
            selected_bands = range(nbnd)

        # Pandas Dataframe erstellen
        keys = ['kx', 'ky', 'kz', 'nbnd_occ']
        for p in ['px', 'py', 'pz']:
            for i in selected_bands:
                for j in selected_bands:
                    keys.append(f"{p}_re_{i}-{j}")
                    keys.append(f"{p}_im_{i}-{j}")
                    keys.append(f"{p}_abs2_{i}-{j}")

        df_rows = []
        for k in range(nks):
            row = [k_points[k][0], k_points[k][1], k_points[k][2], int(nbnd_occ[k])]
            for p in range(3):
                for i in selected_bands:
                    for j in selected_bands:
                        row.append(re_k[k][p][i][j])
                        row.append(im_k[k][p][i][j]) 
                        row.append(abs2_k[k][p][i][j])          
            df_rows.append(row)

        # 3. Pandas DataFrame erzeugen
        df = pd.DataFrame(df_rows, columns=keys)
        print(f"----> DataFrame erfolgreich erstellt! Shape: {df.shape}")

    else:
        print(f"----> EXTRAHIERE MME ohne dft2pk Patch.")

        nbnd = int(data[0][0])
        nks = int(data[0][1])
        print(f"----> Anzahl der Bänder: {nbnd}")
        print(f"----> Anzahl der k-Punkte: {nks}")
        line0=1  # Zeile mit k-Koordinaten

        # Konsistenzprüfung
        if len(data[4]) != 5:
            raise ValueError(f"----> Die Breite der Blöcke passt nicht: {len(data[4])} != 6")
        
        k_points = [] # k-Punkte
        nbnd_occ_list = [] # Anzahl der besetzten Bänder
        avg_k = []    # Betragsquadrat aller k-Punkte
        nbnd_free_list = []
        for k in range(nks):
            k_points.append(data[line0][0:3])  # k-Punkte  
            nbnd_occ = data[line0][3]
            nbnd_occ_list.append(nbnd_occ)     # Anzahl der besetzten Bänder
            nbnd_free = int(nbnd - nbnd_occ)   # Anzahl der Leitungsbänder
            nbnd_free_list.append(nbnd_free)
            if nbnd_free >=1:
                block = math.ceil(nbnd_occ/5)
            else:
                block = 0

            line1 = line0+1
            line2 = line1+nbnd_free*block+1
            line3 = line2+nbnd_free*block+1
            avg_p = [] # Betragsquadrat aller p-Richtungen
            for linep in (line1, line2, line3):
                lineb = linep+1
                avg_b = []
                if nbnd_free >=1:
                    for b in range(nbnd_free):
                        b_line = lineb+b*block
                        avg_b_b = []
                        for b_b in range(block):
                            b_b_line = b_line+b_b
                            avg_b_b.extend(data[b_b_line])
                        avg_b.append(avg_b_b)
                    else:
                        []
                avg_p.append(avg_b)
            avg_k.append(avg_p)
            line0 = line3+nbnd_free*block+1

        # Bänder auswählen
        if bandnumbers is not None:
            selected_bands = list(bandnumbers)
        else:
            selected_bands = range(nbnd)
    
        # Pandas Dataframe erstellen
        keys = ["kx", "ky", "kz", "nbnd_occ"]
        for p in ["px", "py", "pz"]:
            for i in selected_bands[1:]:
                for j in selected_bands[:-1]:
                    if j<i:
                        keys.append(f"{p}_{j}-{i}")
        print(keys)

        df_rows = []
        for k in range(nks):
            row = [k_points[k][0], k_points[k][1], k_points[k][2], int(nbnd_occ_list[k])]
            nbnd_occ = nbnd_occ_list[k]-1          
            for p in range(3):
                for n, i in enumerate(selected_bands[1:]):
                    for j in selected_bands[:-1]:
                        if (nbnd_occ in selected_bands) and (nbnd_occ != nbnd-1) and j<i:
                                #print(f"----> {nbnd_occ}, {(n,j,i)}")
                                #print(f"----> {avg_k[k][p][n]}")
                                row.append(avg_k[k][p][n][j])
                        else:
                            row.append(None)
            df_rows.append(row)
        df = pd.DataFrame(df_rows, columns=keys)
        #print(df)
        print(f"----> DataFrame erfolgreich erstellt! Shape: {df.shape}")
    
    return df

def merge_df_dfmme(df: pd.DataFrame,
                   df_mme: list,
                   bandnumbers: list = None):
    """ 
    - dann werden die k-Punkte beider Dataframes zugeordnet und die MME dem Dataframe der Energie hinzugefügt
    Args: 
        df:                 Dataframe der Energie
        df_mme:             Dataframe der Matrix-Elemente
        bandnumbers:        Liste der Nummern der Bänder (Zählung beginnt bei 0)
    Return:
        df:                 Dataframe der Energie ergänzt durch die Spalten der Matrixelemente
    """
    print("----> Vergleich beider Dataframes df, df_mme")
    # Prüfung, ob beiden Dataframes gleich viele Zeilen haben
    if len(df) != len(df_mme):
        raise ValueError("Die Dataframes haben unterschiedlich viele k-Punkt!")
    # Dataframes auf identischen Index überprüfen
    if not df.index.equals(df_mme.index):
        raise ValueError("Die Indizes der DataFrames stimmen nicht überein!")

    # Energiedaten für alle Bänder in bandnumbers
    if bandnumbers is not None:
        allowed_bands = {f"band{x}" for x in bandnumbers}
        cols_df1 = [ col for col in df.columns if not col.startswith("band") or col in allowed_bands]
        df1 = df[cols_df1]
    else:
        df1 = df
    # Daten der MME
    df2 = df_mme.copy().rename(columns={"kx": "kx_mme", "ky": "ky_mme", "kz": "kz_mme"})
    df_merged = pd.concat([df1, df2], axis=1)

    # Sicherheitsüberprüfung
    kx_match = df_merged["kx"] == df_merged["kx_mme"]
    ky_match = df_merged["ky"] == df_merged["ky_mme"]
    kz_match = df_merged["kz"] == df_merged["kz_mme"]
    df_merged["k_points_match"] = kx_match & ky_match & kz_match

    if df_merged["k_points_match"].all():
        print(f"----> Volle Übereinstimmung der Datenpunte. Vergleich erfolgreich! Anzahl der k-Punkte: {len(df_merged)}")
        df_final = df_merged.drop(columns=["kx_mme", "ky_mme", "kz_mme", "k_points_match"])
    else:
        raise ValueError("Die k-Werte der Dataframes stimmen nicht überein!")
    return df_final

# --------------------------------------------------------------------------------------
# Berechnung statistischer Größen für die Matrix-Impuls-Elemente
# --------------------------------------------------------------------------------------

def mme_statistics(df: pd.DataFrame,
                   df_key: str):
    """
    - Funktion berechnet statische Werte der Matrix-Impuls-Elemente von QE
        - Standardabweichung
        - Erwartungswert
        - Variationskoeffizient
        - Spannweite
        - relativer maximaler Fehler
    Args:
        df:                 pandas Dataframe der Energie-Berechnung
        df_key:             key des pandas Dataframes, z.B: "px_abs2_14-15"
    """
    p_key = df[df_key]

    # Standardabweichung
    p_std = np.std(p_key)
    print(f"----> Standardabweichung        {df_key}:   {p_std}")
    # Erwartungswert
    p_mean = np.mean(p_key)
    print(f"----> Erwartungswert            {df_key}:   {p_mean}")
    # Variationskoeffizient
    p_var = p_std/p_mean
    print(f"----> Variationskoeffizient     {df_key}:   {p_var}")
    # Spannweite
    p_spann = np.max(p_key)-np.min(p_key)
    print(f"----> Spannweite                {df_key}:   {p_spann}")
    # relativer maximaler Fehler
    p_rel = np.max([ np.abs(np.max(p_key)-p_mean) , np.abs(np.min(p_key)-p_mean) ]) / p_mean
    print(f"----> relativer Maximalfehler   {df_key}:   {p_rel}\n")

# --------------------------------------------------------------------------------------
# Berechnung der Leitfähigkeit pro Punkt-Umgebung
# --------------------------------------------------------------------------------------

def sigma_k_inter(omega: float,
                  temperature: float,
                  eta: float, 
                  df_weights: pd.DataFrame,
                  bandnumbers: list,
                  unit_cell_volume: float,
                  spin_degeneracy: int = 2):
    """
    - Berechnung für Interband-Beiträge
    - Berechnung der Summanten der Kubo-Greenwood-Formel pro k-Wert
    - Ergebnisse des Leitfähigkeitstensors für jeden k-Wert werden als neue Spalten dem Dataframe hinzugefügt
    Args:
        omega:              Frequenz in rad/s
        temperature:        Temperatur in K
        eta:                positiver Parameter in rad/s
        df_weights:         Pandas Dataframe für MME (a.u.), Energien (Hartree), Gewichte
        bandnumbers:        Liste ausgewählter Bänder
        unit_cell_volume:   Volumen der Einheitszelle in (a.u.)^3
        spin_degeneracy:    Spin-Faktor = 2, wenn nicht anders in der QE-Rechnung definiert
    Return:
        df:             Das um die Tensoreinträg erweiterte Dataframe
    """    
        
    # benötigte Konstanten
    kb = 3.166811563562458e-06 # [kb]=Hartree/K
    Ry = 2.179872361030e-18   # [Ry]=J
    Ha = 2*Ry
    hbar = 1.0545718176461565e-34 # [hbar]= Js
    fermi_energy = df_weights["fermi_energy"].iloc[0] # [fermi_energy]=Hartree
    a0 = 5.29177210544e-11 # [a0]=m
    ee = 1.602176634e-19 # [ee]=C
    vcell = unit_cell_volume # [vcell]=(a.u.)^3

    def fermifunc(T,E):
            # [T]=K, kb=[Ha/K]
            if T <= 0:
                raise ValueError(f"Warnung: Temperatur sollte größer als 0 sein.")
            return expit(-(E - fermi_energy)/(kb*T)) 

    omega_Ha = hbar * (omega + 1j * eta) / Ha          # Frequenz in Hartree
    occ = {n: fermifunc(temperature, df_weights[f"band{n}"]) for n in bandnumbers}
    en  = {n: df_weights[f"band{n}"] for n in bandnumbers}
    factor = -1j * spin_degeneracy * ee**2 / (vcell * hbar * a0)         # = e²/(ħa₀) · (-i/V)

    axis = ["px", "py", "pz"]
    new_cols = {}

    # Interbandbeiträge
    for a1 in axis:       # Index alpha
        for a2 in axis:   # Index beta
            # xx, xy, xz, yx, yy, yz, zx, zy, zz
            part_nm = []
            for n in bandnumbers:      # Index n
                for m in bandnumbers:  # Index m
                    if n != m :
                        fn = occ[n]
                        fm = occ[m]
                        pnm_re = df_weights[f"{a1}_re_{n}-{m}"]
                        pnm_im = df_weights[f"{a1}_im_{n}-{m}"]
                        pmn_re = df_weights[f"{a2}_re_{m}-{n}"]
                        pmn_im = df_weights[f"{a2}_im_{m}-{n}"]
                        pnm = pnm_re + 1j * pnm_im
                        pmn = pmn_re + 1j * pmn_im
                        pp = pnm * pmn              # Produk  <n|p|m><m|p|n>
                        delta = en[n] - en[m]
                        part_nm.append( ((fn - fm) / delta) * pp / (omega_Ha + delta) )
            sum_nm = sum(part_nm)            
            sum_nm_scaled = sum_nm*factor
            new_cols[f"sigma_inter_{a1}{a2}"] = sum_nm_scaled
            new_cols[f"sigma_inter_{a1}{a2}_abs"] = np.abs(sum_nm_scaled)
            new_cols[f"sigma_inter_{a1}{a2}_real"] = np.real(sum_nm_scaled)
            new_cols[f"sigma_inter_{a1}{a2}_imag"] = np.imag(sum_nm_scaled)
            
    # Mittelwert über alle Matrix-Elemente pro k-Punkt
    trace = (new_cols["sigma_inter_pxpx"] + new_cols["sigma_inter_pypy"] + new_cols["sigma_inter_pzpz"]) / 3
    new_cols["sigma_inter_trace"] = trace
    new_cols["sigma_inter_trace_abs"] = np.abs(trace)
    new_cols["sigma_inter_trace_real"] = np.real(trace)
    new_cols["sigma_inter_trace_imag"] = np.imag(trace)

    new_df = pd.DataFrame(new_cols, index=df_weights.index)
    df_weights = pd.concat([df_weights.copy(), new_df], axis=1)

    return df_weights

def sigma_k_intra(omega: float,
                  temperature: float,
                  eta: float, 
                  df_weights: pd.DataFrame,
                  bandnumbers: list,
                  unit_cell_volume: float,
                  spin_degeneracy: int = 2):
    """
    - Berechnung für Intraband-Beiträge
    - Berechnung der Summanten der Kubo-Greenwood-Formel pro k-Wert
    - Ergebnisse des Leitfähigkeitstensors für jeden k-Wert werden als neue Spalten dem Dataframe hinzugefügt
    Args:
        omega:              Frequenz in rad/s
        temperature:        Temperatur in K
        eta:                positiver Parameter in rad/s
        df_weights:         Pandas Dataframe für MME (a.u.), Energien (Hartree), Gewichte
        bandnumbers:        Liste ausgewählter Bänder
        unit_cell_volume:   Volumen der Einheitszelle in (a.u.)^3
        spin_degeneracy:    Spin-Faktor = 2, wenn nicht anders in der QE-Rechnung definiert
    Return:
        df:             Das um die Tensoreinträg erweiterte Dataframe
    """
        
    # benötigte Konstanten
    kb = 3.166811563562458e-06 # [kb]=Hartree/K
    Ry = 2.179872361030e-18   # [Ry]=J
    Ha = 2*Ry
    hbar = 1.0545718176461565e-34 # [hbar]= Js
    fermi_energy = df_weights["fermi_energy"].iloc[0] # [fermi_energy]=Hartree
    a0 = 5.29177210544e-11 # [a0]=m
    ee = 1.602176634e-19 # [ee]=C
    vcell = unit_cell_volume # [vcell]=(a.u.)^3

    def fermifunc(T,E):
            # [T]=K, kb=[Ha/K]
            if T <= 0:
                raise ValueError(f"Warnung: Temperatur sollte größer als 0 sein.")
            return expit(-(E - fermi_energy)/(kb*T)) 

    omega_Ha = hbar * (omega + 1j * eta) / Ha          # Frequenz in Hartree
    occ = {n: fermifunc(temperature, df_weights[f"band{n}"]) for n in bandnumbers}

    axis = ["px", "py", "pz"]
    new_cols = {}

    # Intrabandbeiträge
    factor = 1j * spin_degeneracy * ee**2 / (vcell * hbar * a0 * omega_Ha * kb * temperature)
    for a1 in axis:       # Index alpha
        for a2 in axis:   # Index beta
            # xx, xy, xz, yx, yy, yz, zx, zy, zz
            part_nm = []
            for n in bandnumbers:      # Index n
                fn = occ[n]
                pnm_re = df_weights[f"{a1}_re_{n}-{n}"]
                pnm_im = df_weights[f"{a1}_im_{n}-{n}"]
                pmn_re = df_weights[f"{a2}_re_{n}-{n}"]
                pmn_im = df_weights[f"{a2}_im_{n}-{n}"]
                pnm = pnm_re + 1j * pnm_im
                pmn = pmn_re + 1j * pmn_im
                pp = pnm * pmn              # Produk  <n|p|m><m|p|n>
                part_nm.append( fn*(1-fn)*pp )
            sum_nm = sum(part_nm)            
            sum_nm_scaled = sum_nm*factor
            new_cols[f"sigma_intra_{a1}{a2}"] = sum_nm_scaled
            new_cols[f"sigma_intra_{a1}{a2}_abs"] = np.abs(sum_nm_scaled.to_numpy())
            new_cols[f"sigma_intra_{a1}{a2}_real"] = np.real(sum_nm_scaled.to_numpy())
            new_cols[f"sigma_intra_{a1}{a2}_imag"] = np.imag(sum_nm_scaled.to_numpy())
            
    # Mittelwert über alle Matrix-Elemente pro k-Punkt
    trace = (new_cols["sigma_intra_pxpx"] + new_cols["sigma_intra_pypy"] + new_cols["sigma_intra_pzpz"]) / 3
    new_cols["sigma_intra_trace"] = trace
    new_cols["sigma_intra_trace_abs"] = np.abs(trace)
    new_cols["sigma_intra_trace_real"] = np.real(trace)
    new_cols["sigma_intra_trace_imag"] = np.imag(trace)

    new_df = pd.DataFrame(new_cols, index=df_weights.index)
    df_weights = pd.concat([df_weights.copy(), new_df], axis=1)

    return df_weights

def sigma_weights(df: pd.DataFrame,
                  lambdaP: int,
                  unit_cell_volume: float):
    """ 
    - Berechnung der Gewichte für die Kubo-Greenwood-Formel
    - Gewichte werden dem Pandas Dataframe hinzugefügt

    Args:
        df:                 Pandas Dataframe
        lambdaP:            Multiplikationsfaktor durch Symmetrie (z.B. Punkt 1 kommt 24 mal in der BZ vor)
        unit_cell_volume:   Volumen der Einheitszelle in (a.u.)
    Return:
        df:                 Das um die Gewichte erweiterte Dataframe
    """
    dV_list = np.array(df["dV"])
    bz_volume = (2*np.pi)**3 / unit_cell_volume
    weights = lambdaP * dV_list / bz_volume
    df["weights"] = weights
    return df

def sigma(df: pd.DataFrame):
    """
    - Berechnung der makroskopischen Leitfähigkeit eines Punktes
    - Summe über alle k-Punkt des Gitters mithilfe der Gewichte

    Args:
        df:                 Pandas Dataframe
    Return:
        sigma_inter:        Interband-Anteil des Leitfähigkeitstensors
        sigma_intra:        Intraband-Anteil des Leitfähigkeitstensors
        sigma_inter_trace:  Spur/3 des Interband-Anteils
        sigma_intra_trace:  Spur/3 des Intraband-Anteils
    """
    weights = df["weights"]
    axis = ["px", "py", "pz"]

    sigma_inter = np.zeros((3,3), dtype=complex) # Nullmatrix
    sigma_intra = np.zeros((3,3), dtype=complex) # Nullmatrix
    for i, a1 in enumerate(axis):
        for j, a2 in enumerate(axis):
            sigma_inter_a1a2 = df[f"sigma_inter_{a1}{a2}"]
            sigma_intra_a1a2 = df[f"sigma_intra_{a1}{a2}"]
            # Summe über k
            inter = sum(sigma_inter_a1a2 * weights) 
            intra = sum(sigma_intra_a1a2 * weights)
            sigma_inter[i][j] = inter
            sigma_intra[i][j] = intra

    # Berechnung der Spur / 3
    sigma_inter_trace = np.trace(sigma_inter) / 3
    sigma_intra_trace = np.trace(sigma_intra) / 3
    
    return sigma_inter, sigma_intra, sigma_inter_trace, sigma_intra_trace

def sigma_trace(sigma_inter: float,
                sigma_intra: float,
                drude_weight: float=None,
                eta: float=None,
                omega: float=None,
                calc_with_summed_sigma_tensor: bool=False):
    """
    - berechnet bzw. übernimmt Spur/3 der Leitfähigkeit aus Inter- und Intraband-Anteilen
    - kombiniert den Interband-Anteil mit dem Intraband-Anteil aus dem Gitter sowie optional mit einem analytischen Drude-Term

    Args:
        sigma_inter:                    Interband-Leitfähigkeit als (3,3)-Tensor (bei True) oder bereits gemittelte Spur/3 (bei False)
        sigma_intra:                    Intraband-Leitfähigkeit als (3,3)-Tensor (bei True) oder bereits gemittelte Spur/3 (bei False)
        drude_weight:                   Drude-Gewicht (optional; falls gesetzt, wird zusätzlich der analytische Drude-Term berechnet)
        eta:                            Streurate / Dämpfungsparameter in rad/s
        omega:                          Anregungsfrequenz in rad/s
        calc_with_summed_sigma_tensor:  True, wenn sigma_inter/sigma_intra als (3,3)-Tensoren vorliegen und Spur/3 hier berechnet wird;
                                        False, wenn Spur/3 bereits vorab berechnet wurde
    Return:
        sigma_inter_trace:     Isotroper Mittelwert (Spur / 3) des Interband-Anteils
        sigma_intra_trace:     Isotroper Mittelwert (Spur / 3) des Intraband-Anteils
        sigma_trace_grid:      Gesamte isotrope Leitfähigkeit aus Interband- und Intraband-Gitterbeitrag
        sigma_trace_drude:     Gesamte isotrope Leitfähigkeit aus Interband-Spur und analytischem Drude-Term (None, falls nicht berechnet)
    """
    if calc_with_summed_sigma_tensor:
        sigma_inter_trace = np.trace(sigma_inter) / 3
        sigma_intra_trace = np.trace(sigma_intra) / 3
    else:
        sigma_inter_trace = sigma_inter
        sigma_intra_trace = sigma_intra

    sigma_trace_grid = sigma_inter_trace + sigma_intra_trace

    if (drude_weight is not None) and (eta is not None) and (omega is not None):
        siga_intra_drude = drude_weight / (eta - 1j*omega)
        real = np.real(siga_intra_drude)
        imag = np.imag(siga_intra_drude)
        if (real < 0) or (imag < 0):
            raise ValueError("Achtung: Realteil oder Imaginärteil von Intraband-Sigma ist nicht > 0 !")
        sigma_trace_drude = sigma_inter_trace + siga_intra_drude
    else:
        sigma_trace_drude = None
    
    return sigma_inter_trace, sigma_intra_trace, sigma_trace_grid, sigma_trace_drude
    

# --------------------------------------------------------------------------------------
# Berechnung der geamten Leitfähigkeit und anderer makroskopischer Größen
# --------------------------------------------------------------------------------------

def df_to_sigma_tensors(df_sigma: pd.DataFrame):
    """
    - wandelt Pandes DataFrame in eine Liste aus Tensoren um ( shape(N, 3, 3) )
    Args:
        df_sigma:   DataFrame mit den Sigma-Einträgen für verschiedene Parameter-Kombinationen N
    Return:
        sigma_inter:    Liste aus Interband-Sigmas für verschiedene Parameter; shape(N, 3, 3)
        sigma_intra:    Liste aus Intraband-Sigmas für verschiedene Parameter; shape(N, 3, 3)
    """
    axis = ["px", "py", "pz"]
    n_rows = len(df_sigma)

    def tensor(prefix: str):
        tensor = np.zeros((n_rows, 3,3), dtype=complex) # (N, 3, 3)

        for i, a1 in enumerate(axis):
            for j, a2 in enumerate(axis):
                re = df_sigma[f"{prefix}_{a1}{a2}_real"].to_numpy()
                im = df_sigma[f"{prefix}_{a1}{a2}_imag"].to_numpy()
                tensor[:, i, j] = re + 1j*im
        return tensor

    sigma_inter = tensor("sigma_inter")
    sigma_intra = tensor("sigma_intra")

    return sigma_inter, sigma_intra

def n_complex(sigma_trace: complex,
              omega: float,
              epsilon_r: float):
    """
    - Berechnung des komplexen Brechungsindex
    - Bei guten Metallen ist die Leitfähigkeit immer so groß, dass man das epsilon_r vernachlässigen darf. 
      Das schreibt auch Czycholl in Kapitel 8.1.
    Args:
        sigma_trace:    Spur(Sigma)/3 des Leitfähigkeitstensors
        omega:          Winkelfrequenz omega in (Rad/s)
        epsilon_r:      epsilon_r  (dimensionslos)
    Return:
        n_complex:      komplexer Brechungsindex
    """
    epsilon0 = 8.8541878188e-12
    n_complex = np.sqrt(epsilon_r + (1j*sigma_trace)/(omega*epsilon0))
    return n_complex

def alpha(sigma_trace: complex,
          n_complex: complex):
    """
    - Berechnung des Absorptionskoeffizienten alpha (Kehrwert der Eindringtiefe)
    - Berechnung der Eindringtiefe
    Args:
        sigma_trace:    Spur(Sigma)/3 des Leitfähigkeitstensors
        n_complex:      komplexer Brechungsindex
    Return:
        alpha:          Absorptionskoeffizienten alpha in (1/m)
        delta_alpha:    Eindringtiefe in (m)
    """
    n_real = n_complex.real
    sigma_real = sigma_trace.real
    epsilon0 = 8.8541878188e-12
    c = 299792458
    alpha = sigma_real / (c*n_real*epsilon0)
    delta_alpha = 1 / alpha
    return alpha, delta_alpha

def reflection_R(n_complex: complex):
    """
    - Berechnung der Reflektivität R
    - Berechnung der Absorption A unter der Annahme, dass Transmission=T=0
    Args:
        n_complex:      komplexer Brechungsindex
    Return:
        R:      Reflektivität R
        A:      Absorption A
    """
    R =  np.abs( (1-n_complex)/(1+n_complex) )**2
    A = 1-R
    return R, A

# --------------------------------------------------------------------------------------
# Berechnung des Schnittpunktes
# --------------------------------------------------------------------------------------

def model_find_intersect(df: pd.DataFrame,
                         point: str):
    """
    - Funktion findet den Schnittpunkt der Bänder in der Nähe der Fermi-Energie
    - die Summe der Energien und der Differenz wird summiert und der kleinste Eintrag wird zurückgegeben

    Args:
        df:     pandas Dataframe der Energie-Berechnung
        point:  Um welchen Schnittpunkt handelt es sich?
    """
    df_copy = df.copy()

    if point == "point_1":
        df_copy = df_copy.loc[(df_copy["ky"] == df_copy["kz"])] # punkt 1
    elif point == "point_2A":
        df_copy = df_copy.loc[(df_copy["ky"] == df_copy["kz"]) & (df_copy["kx"] == df_copy["ky"])] # punkt 2A
    elif point == "point_2B":
        df_copy = df_copy.loc[(df_copy["kx"] == df_copy["ky"])] # punkt 2B
    elif point == "point_3":
        df_copy = df_copy.loc[(df_copy["ky"] == 0.5) & (df_copy["ky"] == 0.5)] # punkt 3
    else:
        raise ValueError(f"point={point}; Verfügbar:\n point_1: ky == kz\n point_2A: ky == kz & kx == ky\n point_2B: kx == ky\n point_3: ky == 0.5 & ky == 0.5")

    df_energy = df_copy[["band0", "band1", "diff"]].copy()
    #df_energy = df_energy.loc[(df_energy["band0"] < 0) & (df_energy["band1"] > 0)]
    
    # finde Index, bei dem die Summe der Energien am kleinsten ist
    index_min = df_energy.abs().sum(axis=1).idxmin()

    print("----> Schnittpunkt:")
    print(df.iloc[index_min].to_string(float_format='{:.15f}'.format))

# --------------------------------------------------------------------------------------
# Hauptkomponentenanalyse
# --------------------------------------------------------------------------------------

def model_gradient(df: pd.DataFrame,
                   energy: str):
    """
    - Funktion generiert ein 3D-Gitter aus der gewählten Spalte energy des Dataframes
    - dann wird mithilfe von numpy der Gradient berechnet und dem Dataframe als Spalten dEdx_energy, dEdy_energy und dEdz_energy hinzugefügt
    - außerdem wird die Gradienlänge berechnet und hinzugefügt: grad_energy

    Args:
        df:         Pandas Dataframe aus der xml-Datei
        energy:     Spalten-Label der Energie z.B. "band0" oder "diff"
    Return:
        df_neu:  das mit den Gradientbeiträgen erweiterte Pandas Dataframe
    """

    x_vals = np.sort(df["x"].unique())
    y_vals = np.sort(df["y"].unique())
    z_vals = np.sort(df["z"].unique())

    # Sortiere Dataframe
    df_neu = df.sort_values(["x", "y", "z"])
    
    # Erzeuge Energie-Grid von band
    E_grid = df_neu[f"{energy}"].to_numpy().reshape(len(x_vals),len(y_vals),len(z_vals))

    # Berechnung des Gradienten (gleichmäßiger Punkteabstand)
    dEdx, dEdy, dEdz = np.gradient(E_grid, x_vals, y_vals, z_vals)

    # füge Gradientenbeiträge dem Dataframe hinzu
    df_neu[f"dEdx_{energy}"] = dEdx.ravel()
    df_neu[f"dEdy_{energy}"] = dEdy.ravel()
    df_neu[f"dEdz_{energy}"] = dEdz.ravel()

    # Berechnung der Gradientenlängen und hinzufügen zum Dataframe
    df_neu[f"grad_{energy}"] = np.sqrt(df_neu[f"dEdx_{energy}"]**2 + df_neu[f"dEdy_{energy}"]**2 + df_neu[f"dEdz_{energy}"]**2)
    return df_neu

def model_mean_curv(df: pd.DataFrame,
                    energy: str,
                    limit: float = 100):
    """
    - Funktion berechnet den Mittelwert der Krümmung für alle Werte mit Krümmung kleiner als limit
    
    Args:
        df:         Pandas Dataframe mit den Krümmungen
        energy:     Spalten-Label der Energie z.B. "band0" oder "diff"
        limit:      Dataframe wird auf Krümmung >= limit zugeschnitten
    """
    df_limit = df.loc[df[f"grad_grad_{energy}"] >= limit]
    x_std = np.mean(df_limit[f"dEdx_grad_{energy}"].to_numpy())
    y_std = np.mean(df_limit[f"dEdy_grad_{energy}"].to_numpy())
    z_std = np.mean(df_limit[f"dEdz_grad_{energy}"].to_numpy())
    vector = np.array((x_std, y_std, z_std))
    normalized_vector = vector/np.linalg.norm(vector)
    print(f"----> normierter Mittelwert der Krümmungsvektoren für {energy}:\n{normalized_vector}")

def model_PCA(df: pd.DataFrame,
              energy: str):
    """
    - Funktion bestimmt die Hauptachsen der Energie-Variation durch Hauptkomponentenanalyse (PCA)
    - soll dazu dienen, die beste Drehung für das Gitter zu ermitteln, sodass der Fit die Symmetrie der Energie-Werte besser ausnutzen kann
    
    Args:
        df:         Pandas Dataframe mit den Gradienten
        energy:     Spalten-Label der Energie z.B. "band0" oder "diff"
    """
    dEdx = df[f"dEdx_{energy}"]
    dEdy = df[f"dEdy_{energy}"]
    dEdz = df[f"dEdz_{energy}"]
    gradients = np.array([[dgx, dgy, dgz] for dgx, dgy, dgz in zip(dEdx, dEdy, dEdz)])
    pca = PCA(n_components=3)
    pca.fit(gradients)
    principal_axes = pca.components_
    print(f"----> Ergebnis der PCA-Analyse für {energy}:\n{principal_axes}")

# --------------------------------------------------------------------------------------
# Zuschnitt des Dataframes vor der Modellierung
# --------------------------------------------------------------------------------------

def model_cut_000(df: pd.DataFrame,
                  coord_system: str):
    """
    - wenn coord_system="xyz" oder "xyz_scaled": entfernt x=y=z=0 aus den Daten (vor der Modellierung)
    - wenn coord_system="path": entfernt rho=0 aus den Daten (vor der Modellierung)
    
    Args:
        df:             Pandas Dataframe
        coord_system:   Koordinatensystem "xyz", "xyz_scaled" oder "path"
    Return:
        df:     Pandas Dataframe mit den entfernten Koordinaten
    """
    # print(f"----> Alte Rho-Verteilung:\n {df["rho"].unique()}")
    if (coord_system=="xyz") or (coord_system=="xyz_scaled"):
        df = df[~((df["x"] == 0) & (df["y"] == 0) & (df["z"] == 0))] 
        # ~ negiert die Bedingung
    elif coord_system=="path":
        df = df[~((df["rho"] == 0))]
    # print(f"----> Neue Rho-Verteilung:\n {df["rho"].unique()}")
    return df

def model_cut_df_to_thz_range(df: pd.DataFrame,
                              cut_value_diff: float,
                              cut_value_bands: float,
                              coord_system: list,
                              complete_cut: bool = True):
    """
    - Funktion schneidet das Dataframe auf den thz-aktiven Bereich zu
    - complete_cut = True: Die Bänder werden direkt über das Dataframe exakt auf die Thz-Bedingungen zugeschnitten. Das Dataframe wird schlicht gefiltert.
    - complete_cut = False: Der Zuschnitt erfolgt über die vorkommenden Achsenwerte nach Anwendung der Thz-Bedinungen. Wenn das Koordinatensystem zylindrisch ist, und alle Werte phi von 0 bis 2pi vorkommen, dann werden die Bänder über den gesamten Kreis zurückgegeben, auch wenn die Thz-aktive Zone eine Fläche im Kreis bildet.

    Args:
        df:                 Pandas Dataframe
        cut_value_diff:     Energie in eV, auf der die Differenz der Bänder zugeschnitten wird
        cut_value_bands:    Energie in eV, auf der die Bänder zugeschnitten werden
        coord_system:       Koordinatensystem der Berechnungen
        complete_cut:       siehe oben
    Return:
        df_neu oder df_area: das auf dem thz-aktiven Bereich zugeschnittene Dataframe
    """
    print("====> Definition des THz-aktiven Bereichs:")
    print(f"----> Differenz der Bänder < {cut_value_diff}")
    print(f"----> unteres Band > -{cut_value_bands}")
    print(f"----> oberes Band < {cut_value_bands}")

    # Wahl des Koordinatensystems
    if coord_system == "kxyz":
        axes = ("kx", "ky", "kz")
    elif coord_system == "xyz":
        axes = ("x", "y", "z")
    elif coord_system == "xyz_scaled":
        axes = ("x_scaled", "y_scaled", "z_scaled")
    elif coord_system == "path":
        axes = ("t", "rho", "phi")
    else:
        raise ValueError(f"coord_system={coord_system}; Dieses Koordinatensystem existiert nicht! Verfügbar:\n xyz\n xyz_scaled\n path")
    
    # Koordinatenachsen des Koordinatensystems
    x_vals = np.sort(df[axes[0]].unique())
    y_vals = np.sort(df[axes[1]].unique())
    z_vals = np.sort(df[axes[2]].unique())
        
    # Minimal- und Maximalwerte
    x_min_old, x_max_old = float(min(x_vals)), float(max(x_vals))
    y_min_old, y_max_old = float(min(y_vals)), float(max(y_vals))
    z_min_old, z_max_old = float(min(z_vals)), float(max(z_vals))

    # Zuschnittbedingungen
    df_area = df.copy()
    df_area = df_area.loc[(df_area["diff"] < cut_value_diff) & (df_area["band1"] < cut_value_bands) & (df_area["band0"] > -cut_value_bands)]
    
    # Print der neuen Grenzen
    x_min, x_max = float(min(df_area[axes[0]])), float(max(df_area[axes[0]]))
    y_min, y_max = float(min(df_area[axes[1]])), float(max(df_area[axes[1]]))
    z_min, z_max = float(min(df_area[axes[2]])), float(max(df_area[axes[2]]))

    print("====> Bereich des thz-aktiven Bereichs:")
    print(f"----> {axes[0]}: [{x_min} , {x_max}]")
    print(f"----> {axes[1]}: [{y_min} , {y_max}]")
    print(f"----> {axes[2]}: [{z_min} , {z_max}]")
    
    # Grenzen für das Koordinatensystem (x,y,z)
    if coord_system != "xyz": 
        xx_min, xx_max = float(min(df_area["x"])), float(max(df_area["x"]))
        yy_min, yy_max = float(min(df_area["y"])), float(max(df_area["y"]))
        zz_min, zz_max = float(min(df_area["z"])), float(max(df_area["z"]))
        print("====> Im Koordinatensystem (x,y,z):")
        print(f"----> {"x"}: [{xx_min} , {xx_max}]")
        print(f"----> {"y"}: [{yy_min} , {yy_max}]")
        print(f"----> {"z"}: [{zz_min} , {zz_max}]")
    # Grenzen für Komponenten des V-Vektors
    if coord_system == "path":
        vB = df_area["rho"]*np.cos(df_area["phi"])
        vN = df_area["rho"]*np.sin(df_area["phi"])
        vB_min, vB_max = float(np.min(vB)), float(np.max(vB))
        vN_min, vN_max = float(np.min(vN)), float(np.max(vN))
        print("====> Ebenen-Komponenten im Koordinatensystem (r,rho,phi):")
        print(f"----> {"vB"}: [{vB_min} , {vB_max}]")
        print(f"----> {"vN"}: [{vN_min} , {vN_max}]")

    if complete_cut:
        print("Zuschnitt auf diesen Bereich.")
        print()
        return df_area
    
    else:
        print("Zuschnitt Minima und Maxima unter Berücksichtigung, dass Koordinatenachse mehrere Punkte enthält.")
        x_min_indize, x_max_indize = np.where(x_vals == x_min)[0][0], np.where(x_vals == x_max)[0][0]
        y_min_indize, y_max_indize = np.where(y_vals == y_min)[0][0], np.where(y_vals == y_max)[0][0]
        z_min_indize, z_max_indize = np.where(z_vals == z_min)[0][0], np.where(z_vals == z_max)[0][0]

        if x_min_indize == x_max_indize: # keine Ausdehnung
            x_range = x_vals[x_min_indize-1: x_max_indize+2]
        else:
            x_range = x_vals[x_min_indize: x_max_indize+1]

        if y_min_indize == y_max_indize: # keine Ausdehnung
            y_range = y_vals[y_min_indize-1: y_max_indize+2]
        else:
            y_range = y_vals[y_min_indize: y_max_indize+1]

        if z_min_indize == z_max_indize: # keine Ausdehnung
            z_range = z_vals[z_min_indize-1: z_max_indize+2]
        else:
            z_range = z_vals[z_min_indize: z_max_indize+1]

        df_neu = df.loc[df[axes[0]].isin(x_range) & df[axes[1]].isin(y_range) & df[axes[2]].isin(z_range)]
        x_min_neu, x_max_neu = float(min(df_neu[axes[0]].unique())), float(max(df_neu[axes[0]].unique()))
        y_min_neu, y_max_neu = float(min(df_neu[axes[1]].unique())), float(max(df_neu[axes[1]].unique()))
        z_min_neu, z_max_neu = float(min(df_neu[axes[2]].unique())), float(max(df_neu[axes[2]].unique()))

        print("====> Zuschnitt: vorher -> nacher")
        print(f"----> {axes[0]}: [{x_min_old} , {x_max_old}] -> [{x_min_neu} , {x_max_neu}]")
        print(f"----> {axes[1]}: [{y_min_old} , {y_max_old}] -> [{y_min_neu} , {y_max_neu}]")
        print(f"----> {axes[2]}: [{z_min_old} , {z_max_old}] -> [{z_min_neu} , {z_max_neu}]")
        return df_neu

# ######################################################################################
# Modellierung
# ######################################################################################

# --------------------------------------------------------------------------------------
# Design_Matrix des Modells laden
# --------------------------------------------------------------------------------------

def load_model(modeltype: str,
               orders: list,
               x, y, z,
               symmetry=None,
               coeffs=None,
               no_a0=False,
               a_coeffs=None,
               b_coeffs=None):
    """
    - verwendet Funktionen aus qe_model_models.py

    - lädt die Designmatrix (oder Modell-Werte) für verschiedene Funktionen
    
    Args:
        modeltype:      Parametername des Modells
        orders:         Liste der Ordnungen für das Modell Bsp: [p_order, f_order, l_order, ...]
                        p_order:            p-Ordnung des Modells
                        f_order:            f-Ordnung des Modells
                        l_order:            l-Ordnung des Modells
                        ...
        x, y, z:        Koordinaten, float oder array
        symmetry:       Grad der Symmetrie
        coeffs:         Modellkoeffizienten
        no_a0:          Soll der erste Koeffizient (konstanter Term) entfernt werden?
        a_coeffs, b_coeffs:  Koeffizienten des Pfades
    Return:
        Design-Matrix, falls coeffs=None
        Modell-Werte, falls coeffs vorhanden
    """
    if modeltype == "regular_1":
        A = models.model_regular_1(orders[0], x, y, z, coeffs=coeffs, no_a0=no_a0)
    elif modeltype == "regular_2":
        A = models.model_regular_2(orders[0], x, y, z, coeffs=coeffs, no_a0=no_a0)
    elif modeltype == "regular_3":
        A = models.model_regular_3(orders[0], x, y, z, coeffs=coeffs, no_a0=no_a0)
    # --------------------------------------------------------------------------------------------
    elif modeltype == "regular_4":
        print(f"----> WARNUNG: Nur für Skalierung auf [-1,1]. Falls nicht, muss der Parameter L im Modell manuell angepasst werden!")
        A = models.model_regular_4(orders[0], orders[1], x, y, z, symmetry=symmetry, coeffs=coeffs, no_a0=no_a0)
    elif modeltype == "regular_5":
        print(f"----> WARNUNG: Nur für Skalierung auf [-1,1]. Falls nicht, muss der Parameter L im Modell manuell angepasst werden!")
        A = models.model_regular_5(orders[0], orders[1], x, y, z, symmetry=symmetry, coeffs=coeffs, no_a0=no_a0)
    elif modeltype == "regular_6":
        print(f"----> WARNUNG: Nur für Skalierung auf [-1,1]. Falls nicht, muss der Parameter L im Modell manuell angepasst werden!")
        A = models.model_regular_6(orders[0], orders[1], orders[2], x, y, z, symmetry=symmetry, coeffs=coeffs, no_a0=no_a0)
    elif modeltype == "regular_7":
        print(f"----> WARNUNG: Nur für Skalierung auf [-1,1]. Falls nicht, muss der Parameter L im Modell manuell angepasst werden!")
        A = models.model_regular_7(orders[0], orders[1], orders[2], x, y, z, symmetry=symmetry, coeffs=coeffs, no_a0=no_a0)
    # --------------------------------------------------------------------------------------------
    elif modeltype == "cylindrical_1":
        A = models.model_cylindrical_1(orders[0], orders[1], x, y, z, symmetry=symmetry, coeffs=coeffs, no_a0=no_a0)
    elif modeltype == "cylindrical_2":
        A = models.model_cylindrical_2(orders[0], orders[1], x, y, z, symmetry=symmetry, coeffs=coeffs, no_a0=no_a0)
    elif modeltype == "cylindrical_3":
        A = models.model_cylindrical_3(orders[0], orders[1], x, y, z, symmetry=symmetry, coeffs=coeffs, no_a0=no_a0)
    elif modeltype == "cylindrical_4":
        A = models.model_cylindrical_4(orders[0], orders[1], orders[2], x, y, z, symmetry=symmetry, coeffs=coeffs, no_a0=no_a0)
    # --------------------------------------------------------------------------------------------
    elif modeltype == "spherical_1":
        A = models.model_spherical_1(orders[0], orders[1], x, y, z, symmetry=symmetry, coeffs=coeffs, no_a0=no_a0)
    elif modeltype == "spherical_2":
        A = models.model_spherical_2(orders[0], orders[1], orders[2], x, y, z, symmetry=symmetry, coeffs=coeffs, no_a0=no_a0)
    elif modeltype == "spherical_3":
        A = models.model_spherical_3(orders[0], orders[1], x, y, z, coeffs=coeffs, no_a0=no_a0)
    elif modeltype == "spherical_4":
        A = models.model_spherical_4(orders[0], orders[1], x, y, z, coeffs=coeffs, no_a0=no_a0)
    # --------------------------------------------------------------------------------------------
    elif modeltype == "point1_xyz_1":
        A = models.model_point1_xyz_1(x, y, z, orders[0], orders[1], orders[2], a_coeffs, b_coeffs, coeffs=coeffs)
    elif modeltype == "point1_xyz_2":
        A = models.model_point1_xyz_2(x, y, z, a_coeffs, b_coeffs, coeffs=coeffs)
    # --------------------------------------------------------------------------------------------
    elif modeltype == "path_1":
        A = models.model_path_1(orders[0], orders[1], x, y, z, symmetry=symmetry, coeffs=coeffs, no_a0=no_a0)
    elif modeltype == "path_2":
        A = models.model_path_2(orders[0], orders[1], orders[2], x, y, z, symmetry=symmetry, coeffs=coeffs, no_a0=no_a0)
    elif modeltype == "path_3":
        A = models.model_path_3(orders[0], orders[1], orders[2], x, y, z, symmetry=symmetry, coeffs=coeffs, no_a0=no_a0)
    elif modeltype == "path_4":
        A = models.model_path_4(orders[0], orders[1], orders[2], orders[3], x, y, z, symmetry=symmetry, coeffs=coeffs)
    elif modeltype == "path_5":
        A = models.model_path_5(orders[0], orders[1], orders[2], x, y, z, symmetry=symmetry, coeffs=coeffs)
    elif modeltype == "path_6":
        A = models.model_path_6(orders[0], orders[1], orders[2], x, y, z, symmetry=symmetry, coeffs=coeffs)
    # --------------------------------------------------------------------------------------------
    elif modeltype == "model_path_abs_1":
        A = models.model_path_abs_1(orders[0], orders[1], orders[2], orders[3], x, y, z, symmetry=symmetry, coeffs=coeffs)
    elif modeltype == "model_path_abs_2":
        A = models.model_path_abs_2(orders[0], orders[1], orders[2], orders[3], x, y, z, symmetry=symmetry, coeffs=coeffs)
    elif modeltype == "model_path_abs_3":
        A = models.model_path_abs_3(orders[0], orders[1], orders[2], orders[3], x, y, z, symmetry=symmetry, coeffs=coeffs)
    elif modeltype == "model_path_abs_4": # Banddifferenz Punkt 1
        A = models.model_path_abs_4(orders[0], orders[1], orders[2], orders[3], x, y, z, symmetry=symmetry, coeffs=coeffs) # Epsilon
    elif modeltype == "model_path_abs_5": # Bänder Punkt 1
        A = models.model_path_abs_5(orders[0], orders[1], orders[2], orders[3], x, y, z, symmetry=symmetry, coeffs=coeffs) # Epsilon
    # --------------------------------------------------------------------------------------------
    elif modeltype == "model_path_point2_1":
        A = models.model_path_point2_1(orders[0], orders[3], orders[4], orders[5], orders[6], x, y, z, a_coeffs, coeffs=coeffs)
    elif modeltype == "model_path_point2_2": # Banddifferenz Punkt 2
        A = models.model_path_point2_2(orders[0], orders[3], orders[4], x, y, z, a_coeffs, symmetry=symmetry, coeffs=coeffs) # Epsilon
    elif modeltype == "model_path_point2_3": # Bänder Punkt 2
        A = models.model_path_point2_3(orders[0], orders[3], orders[4], x, y, z, a_coeffs, symmetry=symmetry, coeffs=coeffs) # Epsilon
    # --------------------------------------------------------------------------------------------
    elif modeltype == "model_path_point3_1":
        A = models.model_path_point3_1(orders[0], orders[2], orders[3], x, y, z, symmetry=symmetry, coeffs=coeffs) # Epsilon
    elif modeltype == "model_path_point3_2": # Banddifferenz Punkt 3
        A = models.model_path_point3_2(orders[0], orders[2], orders[3], x, y, z, symmetry=symmetry, coeffs=coeffs)
    elif modeltype == "model_path_point3_3": # änder Punkt 3
        A = models.model_path_point3_3(orders[0], orders[2], orders[3], x, y, z, symmetry=symmetry, coeffs=coeffs)
    else:
        raise ValueError(f"modeltype={modeltype} existiert nicht!")
    return A

# --------------------------------------------------------------------------------------
# Berechnung des Modells (FIT)
# --------------------------------------------------------------------------------------

def model_solve_LS(df: pd.DataFrame,
                   modeltype: str,
                   energy: str,
                   orders: list,
                   symmetry: int = None,
                   coord_system: str = None,
                   no_a0: bool = False,
                   max_coeffs: int = 3000,
                   ridgeCV: bool = False,
                   ridge_alphas: list = np.logspace(-6, 2, 9),
                   col_weighting: bool = True,
                   a_coeffs: list = None,
                   b_coeffs: list = None):
    """
    - verwendet Funktion load_model

    - Hintergrund: The Full-Rank Least Squares Problem (LS)
      S.260 in Matrix Computations 4.th Edition Gene H. Golub
    - Löse: min ||Ax - b||_2

    Args:
        df:             das Pandas Dataframe
        modeltype:      Parametername des Modells
        energy:         Werte, an denen das Modell gefittet wird
        orders:         Liste der Ordnungen für das Modell Bsp: [p_order, f_order, l_order, ...]
                        p_order:            p-Ordnung des Modells
                        f_order:            f-Ordnung des Modells
                        l_order:            l-Ordnung des Modells
                        ...
        symmetry:       Grad der Symmetrie
        coord_system:   Koordinatensystem der Daten aus dem Dataframe
        no_a0:          Soll der erste Koeffizient (konstanter Term) entfernt werden?
        max_coeffs:     Modell wird nicht berechnet, wenn Anzahl der Koeffizieten > max_coeffs
        ridgeCV:        aktiviert Ridge-Lösungsverfahren anstatt lineare Regression
        ridge_alphas:   Liste von alphas im Ridge-Verfahren zum testen
        col_weighting:  aktiviert Spaltenskalierung der Design-Matrix nach GOLUB & VAN LOAN
        a_coeffs, b_coeffs:  Koeffizienten des Pfades
    Return:
        coeffs:         Modellkoeffizienten
        bool:           Bool, um Schleife über Ordnungen abzubrechen
    """
    # Wahl des Koordinatensystems
    if coord_system == "xyz":
        x = np.array(df["x"])
        y = np.array(df["y"])
        z = np.array(df["z"])
    elif coord_system == "xyz_scaled":
        x = np.array(df["x_scaled"])
        y = np.array(df["y_scaled"])
        z = np.array(df["z_scaled"])
    elif coord_system == "path":
        x = np.array(df["t"])
        y = np.array(df["rho"])
        z = np.array(df["phi"])
    else:
        raise ValueError(f"coord_system={coord_system}; Dieses Koordinatensystem existiert nicht! Verfügbar:\n xyz\n xyz_scaled\n path")
    
    # Laden der Design-Matrix
    A = load_model(modeltype, orders, x, y, z, symmetry=symmetry, no_a0=no_a0, a_coeffs=a_coeffs, b_coeffs=b_coeffs)

    if col_weighting: # Siehe Matrix Computations GOLUB & VAN LOAN S.306
        # Spaltennormen berechnen (als Vektor)
        norm_vec = np.linalg.norm(A, axis=0)
        # Die Matrix muss nicht-singulär sein. Sonst wird durch 0 geteilt. Teilen durch 1 lässt die Spalte wie sie ist. 
        norm_vec = np.where(norm_vec == 0, 1.0, norm_vec)

        A = A / norm_vec # Dies entspricht dem Folgenden: 
        """
        G_0_inv = np.diag(1.0 / norm_vec) # Inverse der quadratischen Diagonalmatrix
        A = A @ G_0_inv # Skalierung der Design-Matrix
        """

    b = np.array(df[f"{energy}"])

    print_str_0 = f"----> Anzahl der Koeffizienten: {np.shape(A)[1]}"
    print_str_1 = f"----> Konditionszahl: {np.round(np.linalg.cond(A),2):.2e}"

    # Stop bei maximaler Anzahl an Koeffizienten
    if np.shape(A)[1] > max_coeffs:
        print(f"----> Zu viele Koeffizienten. Abbruch der Schleife.")
        return None, True

    # Lösung des linearen Gleichungssystems
    if ridgeCV:
        print(f"----> Lösungsverfahren: Ridge Regression")
        model = RidgeCV(alphas=ridge_alphas, fit_intercept=False)
        model.fit(A,b)
        coeffs = model.coef_
    else:
        print(f"----> Lösungsverfahren: Lineare Regression")
        coeffs, _, _, _ = np.linalg.lstsq(A, b, rcond=1e-10)
    
    # Rücktransformation der Skalierung:
    if col_weighting:
        coeffs = coeffs / norm_vec # Dies entspricht dem Folgenden: 
        """
        coeffs = G_0_inv @ coeffs
        """

    print(print_str_0)
    print(print_str_1)

    return coeffs, False

def model_a0_correction(df: pd.DataFrame,
                        modeltype: str,
                        energy: str,
                        coeffs: list,
                        orders: list,
                        symmetry: int = None,
                        no_a0: bool = False,
                        a_coeffs: list = None,
                        b_coeffs: list = None):
    """
    - verwendet Funktion load.model

    - Funktion funktioniert nur, wenn a0 = einziger Koeffizient der konstanten Ordnung
    - Funktion passt a0 so an, dass die Energie von Modell und Daten bei 
      (0,0,0) übereinstimmen (Verschiebung der Energien)
    - Achtung funktioniert nur im auf den Ursprung verschobenen Gittern !
    
    Args:
        df:             das Pandas Datenframe, in dem band enthalten ist
        modeltype:      Parametername des Modells
        energy:         Werte, an denen das Modell gefittet wurde
        coeffs:         Modellkoeffizienten
        orders:         Liste der Ordnungen für das Modell Bsp: [p_order, f_order, l_order, k_order]
                        p_order:            p-Ordnung des Modells
                        f_order:            f-Ordnung des Modells
                        l_order:            l-Ordnung des Modells
                        k_order:            k-Ordnung des Modells
        symmetry:       Grad der Symmetrie
        no_a0:          Soll der erste Koeffizient (konstanter Term) entfernt werden?
        a_coeffs, b_coeffs:  Koeffizienten des Pfades
    Return:
        coeffs:         verbesserte Modellkoeffizienten für E0
    """
    print(f"----> a0-Korrektur")
    print(f"----> ACHTUNG: Funktioniert nur in auf den Ursprung verschobenen Gittern und wenn der erste Koeffizient jener der einzigen konstanten Ordnung ist!")
    
    # Funktionswert bei k0=[0,0,0] laden
    f = load_model(modeltype, orders, 0, 0, 0, symmetry=symmetry, coeffs=coeffs, no_a0=no_a0, a_coeffs=a_coeffs, b_coeffs=b_coeffs)
    # Energie bei k0=[0,0,0] laden
    df = df[(df["x"] == 0) & (df["y"] == 0)& (df["z"] == 0)]
    E = df[f"{energy}"].iloc[0]

    dE = abs(f - E)

    print("----> Fehler in a0 vor der Verschiebung:")
    print(f"----> |f - band| = {dE}")
    print(f"----> alter Koeffizient: {coeffs[0]}")
    if f > E:
        coeffs[0] = coeffs[0] - dE
    elif f < E:
        coeffs[0] = coeffs[0] + dE
    else:
        coeffs[0] = coeffs[0]
    print(f"----> neuer Koeffizient: {coeffs[0]}")
    
    return coeffs

# --------------------------------------------------------------------------------------
# Speichern der Modell-Energien im pandas Dataframe
# --------------------------------------------------------------------------------------

def model_use_on_grid(df: pd.DataFrame,
                      energy: str,
                      modeltype: str,
                      orders: list,
                      coeffs: list,
                      coord_system: str,
                      symmetry: int = None,
                      no_a0: bool = False,
                      a_coeffs: list = None,
                      b_coeffs: list = None):
    """
    - verwendet Funktion load_model

    - Funktion berechnet mithilfe der Koeffizienten das Modell und speichert die Modellenergien im Dataframe
    - außerdem wird der Fehler an jedem Datenpunkt berechnet und dem Dataframe hinzugefügt
        
    Args:
        df:                 Pandas Dataframe
        energy:             Werte, an denen das Modell gefittet wurde
        modeltype:          Parametername des Modells
        orders:             Liste der Ordnungen für das Modell Bsp: [p_order, f_order, l_order, ...]
                            p_order:            p-Ordnung des Modells
                            f_order:            f-Ordnung des Modells
                            l_order:            l-Ordnung des Modells
                            ...
        coeffs:             Modellkoeffizienten der Energie
        coord_system:       Koordinatensystem der Daten aus dem Dataframe
        symmetry:           Grad der Symmetrie
        no_a0:              Wurde der erste Koeffizient a0 entfernt?
        a_coeffs, b_coeffs:  Koeffizienten des Pfades
    Return:
        df:                 das mit den Ergebnissen erweiterte Dataframe
    """
    if coord_system == "xyz":
        x = np.array(df["x"])
        y = np.array(df["y"])
        z = np.array(df["z"])
    elif coord_system == "xyz_scaled":
        x = np.array(df["x_scaled"])
        y = np.array(df["y_scaled"])
        z = np.array(df["z_scaled"])
    elif coord_system == "path":
        x = np.array(df["t"])
        y = np.array(df["rho"])
        z = np.array(df["phi"])
    else:
        raise ValueError(f"coord_system={coord_system}; Dieses Koordinatensystem existiert nicht! Verfügbar:\n xyz\n xyz_scaled\n path")

    energy_model = load_model(modeltype, orders, x, y, z, symmetry=symmetry, coeffs=coeffs, no_a0=no_a0, a_coeffs=a_coeffs, b_coeffs=b_coeffs)
    # Füge Modell-Energien dem Dataframe hinzu
    df[f"{energy}_model"] = energy_model
    # Fehler berechnen und dem Dataframe hinzufügen
    df[f"error_{energy}"] = abs(df[f"{energy}"]-df[f"{energy}_model"])
    return df

# ######################################################################################
# Speichern und Laden von Dateien
# ######################################################################################

def model_save_array(array: list,
                     p_str: str,
                     n_str: str,
                     datlabel: str,
                     txt_suffix: str,
                     modeltype: str):
    """
    - speichert numpy-array als txt-file im Unterordner:
        main_directory/prefix_out/suffix/modeltype
    Args:
        array:          numpy-array, der zeilenweise als txt-File gespeichert wird
        p_str:          halbe Kantenlängen (p1, p2, p2) des Gitters als string (für Dateienpfad)
        n_str:          Anzahl der Datenpunkte (n1, n2, n3) als string (für Dateienpfad)
        datlabel:       Label in Dateienname
        txt_suffix:     Suffix der txt-Datei
        modeltype:      Name des Modells
    """
    prefix = config.prefix
    path_result_directory = config.path_result_directory(modeltype, datlabel, p_str, n_str)
    path_data = os.path.join(path_result_directory, f"{prefix}_{txt_suffix}.txt")
    with open(path_data, "w") as txt_file:
        for line in array:
            txt_file.write(f"{line}"+ "\n")

def model_save_csv(df: pd.DataFrame,
                   p_str: str,
                   n_str: str,
                   datlabel: str,
                   csv_suffix: str,
                   modeltype: str,
                   index: bool = False):
    """
    - speichert ein pandas-Dataframe als csv-Datei im Unterordner:
        main_directory/prefix_out/suffix/modeltype
    Args:
        df:             pandas-Dataframe
        p_str:          halbe Kantenlängen (p1, p2, p2) des Gitters als string (für Dateienpfad)
        n_str:          Anzahl der Datenpunkte (n1, n2, n3) als string (für Dateienpfad)
        datlabel:       Label in Dateienname
        csv_suffix:     Suffix der csv-Datei
        modeltype:      Name des Modells
        index:          Soll der Index des Dataframes gespeichert werden?
    """
    prefix = config.prefix
    path_result_directory = config.path_result_directory(modeltype, datlabel, p_str, n_str)
    path_csv = os.path.join(path_result_directory, f"{prefix}_{csv_suffix}.csv")
    print(f"Speichere Dataframe an folgendem Ort:\n{path_csv}")
    df.to_csv(path_csv, index=index)

def model_load_df(p_str: str,
                  n_str: str,
                  datlabel: str,
                  csv_suffix: str,
                  modeltype: str):
    """
    - lädt csv-Datei aus Unterordner und gibt es als pandas-Dataframe zurück
    Unterordner: main_directory/prefix_out/suffix/modeltype

    Args:
        p_str:          halbe Kantenlängen (p1, p2, p2) des Gitters als string (für Dateienpfad)
        n_str:          Anzahl der Datenpunkte (n1, n2, n3) als string (für Dateienpfad)
        datlabel:       Label in Dateienname
        csv_suffix:     Suffix der csv-Datei: 
                        Beispiel:   nitiB2_thz_all_mins.csv, 
                                    suffix = all_mins
        modeltype:      Name des Modells
    Return:
        df              pandas-Dataframe                            
    """
    prefix = config.prefix
    path_result_directory = config.path_result_directory(modeltype, datlabel, p_str, n_str)
    path_data = os.path.join(path_result_directory, f"{prefix}_{csv_suffix}.csv")
    df = pd.read_csv(path_data)
    return df

def model_load_txt(p_str: str,
                   n_str: str,
                   datlabel: str,
                   txt_suffix: str,
                   modeltype: str):
    """
    - Funktion lödt txt-file im Modell-Unterordner als Liste
    Args:
        p_str:          halbe Kantenlängen (p1, p2, p2) des Gitters als string (für Dateienpfad)
        n_str:          Anzahl der Datenpunkte (n1, n2, n3) als string (für Dateienpfad)
        datlabel:       Label in Dateienname
        txt_suffix:     Suffix der txt-Datei:
                        Beispiel:   nitiB2_thz_coeffs.txt,
                                    txt_suffix = coeffs 
        modeltype:      Name des Modells
    Return:
        lines           Liste aus Zeilen des txt-Files
    """
    prefix = config.prefix
    path_result_directory = config.path_result_directory(modeltype, datlabel, p_str, n_str)
    path_data = os.path.join(path_result_directory, f"{prefix}_{txt_suffix}.txt")
    with open(path_data, 'r') as txt_file:
        lines = [float(line.rstrip('\n')) for line in txt_file]
    lines = np.array(lines)
    return lines

# Speichern der Kubo-Ergebnisse
def save_kubo_csv(df, csv_suffix):
    prefix = config.prefix
    path = config.path_prefix_out_directory()
    path_csv = os.path.join(path, f"{prefix}_{csv_suffix}.csv")
    print(f"Speichere Dataframe an folgendem Ort:\n{path_csv}")
    df.to_csv(path_csv, index=False)

def load_kubo_csv(csv_suffix):
    prefix = config.prefix
    path = config.path_prefix_out_directory()
    path_csv = os.path.join(path, f"{prefix}_{csv_suffix}.csv")
    if os.path.exists(path_csv):
        df = pd.read_csv(path_csv)
    else:
        print(f"Datei nicht gefunden:\n{path_csv}")
    return df

def delete_kubo_csv(csv_suffix):
    prefix = config.prefix
    path = config.path_prefix_out_directory()
    path_csv = os.path.join(path, f"{prefix}_{csv_suffix}.csv")
    if os.path.exists(path_csv):
        os.remove(path_csv)
        print(f"Veraltete Datei gelöscht:\n{path_csv}")