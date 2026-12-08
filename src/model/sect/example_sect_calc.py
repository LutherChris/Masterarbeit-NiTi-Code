import os
import sys
import numpy as np

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from lib.run_model_calc import run

# -------------------------------------------------------------------------------
# fixed parameters from the intersection and path calculation
# -------------------------------------------------------------------------------
u = (1, 0, 0)
u = u / np.linalg.norm(u)
a = (0,1,0)
a = a / np.linalg.norm(a)
v = (0, 0, 0)
R = 0.345
r = 0.2
phi_steps = 48
bandnumbers = (14, 15)

# ###############################################################################
# main parameters for activating the blocks
# ###############################################################################

plot_grid = False   # BLOCK 2
calc_dft = False    # BLOCK 3
calc_mme = False    # BLOCK 4
analysis = False    # BLOCK 5
load_csv = False    # BLOCK 6
# -------------------
calc_model = False  # BLOCK 7
calc_kubo = False   # BLOCK 8

# ===============================================================================

# -------------------------------------------------------------------------------
# parameters for BLOCK 1: calculation of the grid
# -------------------------------------------------------------------------------
# Calculations at intersection point 1, grid definition

# Grid No. 0 ; Point distance 0.0002
#k0=(0.345, 0.119, 0.119); p=0.001; n=11; grid_type="regular"; datlabel="punkt1_find_00"; rotation=False

# Grid No. 1 ; Point distance 0.00004
k0=(0.3454, 0.1188, 0.1188); p=0.0002; n=11; grid_type="regular"; datlabel="punkt1_find_01"; rotation=False

# Grid No. 2 ; Point distance 0.000008
#k0=(0.34548, 0.11872, 0.11872); p=0.00004; n=11; grid_type="regular"; datlabel="punkt1_find_02"; rotation=False

# Grid No. 3 ; Point distance 0.0000016
#k0=(0.345472, 0.11872, 0.11872); p=0.000008; n=11; grid_type="regular"; datlabel="punkt1_find_03"; rotation=False

# Grid No. 4 ; Point distance 3.2e-7
#k0=(0.345475, 0.118718, 0.118718); p=0.0000016; n=11; grid_type="regular"; datlabel="punkt1_find_04"; rotation=False

# Final Grid #5 (Control Grid)
#k0=(0.34547436, 0.11871832, 0.11871832); p=0.0000016; n=11; grid_type="regular"; datlabel="punkt1_find_05"; rotation=False

# Final result: Energies on the order of e-7
# (0.34547436, 0.11871832, 0.11871832)

# -------------------------------------------------------------------------------
# basic parameters for BLOCK 5 and BLOCK 7
# -------------------------------------------------------------------------------

# Coordinate axes used for analysis and modeling
coord_system="path"

# -------------------------------------------------------------------------------
# parameters for BLOCK 5: analysis and adjustment of the data frames
#--------------------------------------------------------------------------------

# calculating the intersection point
find_intersection=True
intersect_point="point_1"

# -------------------------------------------------------------------------------
# parameters for BLOCK 7:  model calculation
# -------------------------------------------------------------------------------

# --------------------------------------------------------------------------------
# parameters for BLOCK 7: Kubo-Greenwood-Formalism
# --------------------------------------------------------------------------------

if __name__ == "__main__":
    run(cfg=__import__(__name__))
