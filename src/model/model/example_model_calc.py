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
bandnumbers = (14, 15) # Attention: Counting starts at 0

# from path_calculations (path)
coord_basis_path_transformation="xyz"
a_coeffs=[-0.7332429642612501, 1.7826111869586354, -8.391775184580466, 99.06024644165981]
b_coeffs=[-0.7332557473726407, 1.7698517082611422, -8.400680635383303, 222.30588634644334]
modeltype_path="path_point1"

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

k0=(0.34547436, 0.11871832, 0.11871832) # Point 1
p=(0.009, 0.04, 0)
n=(19,34,60)
datlabel="point1"
grid_type="path"
rotation=False
path_phi_sym=1; path_no_rho0=False; path_rho_dense=0; path_rho_sigma=0.006; path_base_weight=0.2

# -------------------------------------------------------------------------------
# basic parameters for BLOCK 5 and BLOCK 7
# -------------------------------------------------------------------------------

# Coordinate axes used for analysis and modeling
coord_system="path" 

# -------------------------------------------------------------------------------
# parameters for BLOCK 5: analysis and adjustment of the data frames
#--------------------------------------------------------------------------------

# removal of zero values ​​from the data
no_000=False

# filtering the data frame to the THz-active area
cut_df_for_fit=False
cut_value_diff=0.0124; cut_value_bands=0.05; complete_cut=True

# principal component analysis
pca=False
energy_pca="diff"

# calculation of the statistical values ​​of the matrix momentum elements
mme_statistics=False
df_key="px_abs2_14-15"

# calculating the intersection point
find_intersection=False
intersect_point="point_1"

# -------------------------------------------------------------------------------
# parameters for BLOCK 7:  model calculation
# -------------------------------------------------------------------------------
modeltype="model_path_abs_4"; coord_system="path"; symmetry=1; energy_model="diff"

# orders to be calculated
p_order_list = [5]
f_order_list = [27]
l_order_list = [29]
k_order_list = [5]
p1_order_list = [0]
p2_order_list = [0]
p3_order_list = [0]

# -------------------------------------------------

# Should omit the 0th order of the polynomial?
no_a0 = False

# maximum number of coefficients
max_coeffs = 3000

# adjustment of the (only!) constant coefficient
a0_correction = False

# Ridge solution method instead of linear regression
ridgeCV = False 
ridge_alphas = np.logspace(-6, 2, 9) 

# column scaling of the design matrix
col_weighting = True

# saving the errors as a CSV file
save_errors = False

# --------------------------------------------------------------------------------
# parameters for BLOCK 7: Kubo-Greenwood-Formalism
# --------------------------------------------------------------------------------

lambdaP = 24
spin_degeneracy = 2
unit_cell_volume = 176.8135 #(a.u.)^3
omega_list = np.linspace(1.88e12, 18.85e12, 9)
eta_list = np.linspace(2.42e11, 8.95e12, 6)
t_list = np.linspace(10, 293, 6)

if __name__ == "__main__":
    run(cfg=__import__(__name__))
