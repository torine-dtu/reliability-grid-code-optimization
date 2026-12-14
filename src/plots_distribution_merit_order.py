# %%
import numpy as np
import matplotlib.pyplot as plt
import os
import pandas as pd
import scipy
import json
import platform
system_platform = platform.system()
from os import listdir
import seaborn as sns
import math
import random
from random import sample 
from IEEE_plotting_functions import *
apply_ieee_style()

# %%
color1 = '#a7bea9'
color2 = '#6b917e'
color3 = '#52796f'
colors = [color3, color2, color1]


# wind distribution
with open('../src/output/wind_fits.json', "r") as f:
    fits_best = json.load(f)

fig, ax = new_fig("single", n_row=1, n_col=2, sharey=False, sharex=False, ax_aspect=1, aspect=0.8, r=1)
n_bins = 150

h = 5
c0 = 0.2

tmp = fits_best[f'{h}']['parameters']
kappa, gamma, quantile = tmp['kappa'], tmp['gamma'], tmp['quantile']

x = np.linspace(0, quantile, 100)
def func(e):
    return quantile - ((-1.0 / kappa) * math.log(e / c0)) ** (1.0 / gamma)

y = c0*np.exp(-kappa*(-x + quantile)**gamma)
ax[0].plot(x, y, color='#2f3e46', lw=2, alpha=0.9, label='CDF', zorder=5)
ax[0].set_ylabel(fr'$\varepsilon_t$')
ax[0].set_xlabel('[MW]')
ax[0].set_title('Wind forecast', loc="right")
ax[0].ticklabel_format(axis='y', style='sci', scilimits=(-2,-2))
ax[0].minorticks_on()
ax2 = ax[0].twinx()
ax2.set_ylabel("-", color='white')
ax2.tick_params(axis='y', labelcolor='white')
ax2.minorticks_off()
ax2.tick_params(which='major', length=0, width=0, color='white')
ax2.set_box_aspect(1)
ax2.grid(False)

# merit order
def get_eps_price(eps, g):
    generator_cost_intercept = {'g1': 45, 'g2': 30, 'g3': 100}
    generator_cost_slope = {'g1': 25, 'g2': 20, 'g3': 0}
    return generator_cost_intercept[f"g{g}"] - generator_cost_slope[f"g{g}"]*eps/0.2

eps = [0.007, 0.1, 0.2]
for i in range(len(eps)):
    ax[0].scatter(func(eps[i]), eps[i], zorder=10, color=f'C{i}')
for i in range(1,len(eps)):
    ax[0].annotate('', xy=(0, eps[i]), xytext=(func(eps[i]), eps[i]),
                arrowprops={'arrowstyle': '<-, head_width=0.2, head_length=0.15', 'lw':1.5, 'ls':'dotted', 'color':f'C{i}', 'zorder':10}, va='center', zorder=10)
    ax[0].annotate('', xy=(func(eps[i]), eps[i]), xytext=(func(eps[i]), 0),
                arrowprops={'arrowstyle': '<-, head_width=0.2, head_length=0.15', 'lw':1.5, 'color':f'C{i}', 'zorder':10}, va='center', zorder=9)

for i in range(len(eps)):
    e = eps[i]
    ax[1].step(np.cumsum([0, func(e) if func(e) >=0 else 0, 50, 30, 100]), [0,get_eps_price(e, 2),get_eps_price(e, 1),get_eps_price(e, 3), get_eps_price(e, 3)], color='0.8', lw=2)
    ax[1].step(np.cumsum([0, func(e) if func(e) >=0 else 0]), [0,get_eps_price(e, 2)], lw=2, color=f'C{i}', label=fr"{1-e:.2f}")

ax[1].axvline(x=45, ls="dashed", color='k', lw=1.5, label=r"$D_t$")
ax[1].set_ylabel(r'$\lambda_t$' + u'[\u20ac/MW]')
ax[1].set_xlabel('[MW]')
ax[1].set_title('Merit order', loc="right")
ax[1].set_xlim(-10, 100)

handles1, labels1 = ax[0].get_legend_handles_labels()
handles2, labels2 = ax[1].get_legend_handles_labels()

fig.legend(loc='upper center', bbox_to_anchor=(0.5, 0.2), ncol=5, frameon=False)

fig.subplots_adjust(wspace=0.8) 
save_fig(fig, "single", "../output/bid_and_merit_schematic.pdf")
# %%
