import os
import sys
import numpy as np

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from lib.run_model_kubo import run

# ###############################################################################
# Folder parameters of grids 
# ###############################################################################
# (the settings need to be completed)

# Punkt 1
p1=
n1=
datlabel1=

# Punkt 2
p2=
n2=
datlabel2=

# Punkt 3
p3=
n3=
datlabel3=

p_list = [p1, p2, p3]
n_list = [n1, n2, n3]
datlabel_list = [datlabel1, datlabel2, datlabel3]

epsilon_r=0
# ===============================================================================

calc_kubo_macro = False
drude_weight = None
calc_with_summed_sigma_tensor = False

# ===============================================================================

plot_kubo_macro = False
plot_optics_drude = True

kubo_2d = False
kubo_3d = False

axis1 = "eta"
axis2 = "omega"
fixed_axis = "T"; fixed_value = 10
z_axis = "A"; max_z = None

# ===============================================================================

if __name__ == "__main__":
    run(cfg=__import__(__name__))




