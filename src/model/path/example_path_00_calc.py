import os
import sys
import numpy as np

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from lib.run_model_calc import run

# -------------------------------------------------------------------------------
# fixed parameters from the intersection and path calculation
# -------------------------------------------------------------------------------
# from Intersection calculation (sect)
u = (1, 0, 0)
u = u / np.linalg.norm(u)
a = (0,1,0)
a = a / np.linalg.norm(a)
v = (0, 0, 0)
R = 0.34547436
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
k0=(0.34547436, 0.11871832, 0.11871832)
p=0.012
n=11
grid_type="regular"
datlabel="punkt1_000"
rotation=False

# -------------------------------------------------------------------------------
# basic parameters for BLOCK 5 and BLOCK 7
# -------------------------------------------------------------------------------
# Coordinate axes used for analysis and modeling
coord_system="xyz"

# -------------------------------------------------------------------------------
# parameters for BLOCK 5: analysis and adjustment of the data frames
#--------------------------------------------------------------------------------
# calculating the intersection point
find_intersection=False
intersect_point="point_1"

# -------------------------------------------------------------------------------
# parameters for BLOCK 7:  model calculation
# -------------------------------------------------------------------------------

# --------------------------------------------------------------------------------
# parameters for calculating the Kubo-Greenwood-Formular
# --------------------------------------------------------------------------------

if __name__ == "__main__":
    run(cfg=__import__(__name__))
