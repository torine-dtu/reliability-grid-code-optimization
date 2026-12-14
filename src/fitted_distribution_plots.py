# %%
import numpy as np
import matplotlib.pyplot as plt
import os
import pandas as pd
import scipy
import json
from os import listdir
import seaborn as sns
import math
import random
from random import sample 
random.seed(42)

def find_csv_filenames(path_to_dir, suffix=".csv" ):
    filenames = os.listdir(path_to_dir)
    return [ filename for filename in filenames if filename.endswith( suffix ) ]

def sample_size(eps, delta, p):
    return math.ceil((2/eps)*np.log(1/delta) + 2*p + (2*p/eps)*np.log(2/eps))

s = 1
t = 24

eps = 0.1
delta = 0.01
p = 2
n = sample_size(eps, delta, p)

n_samples = 360

list_of_samples = range(0, n_samples)
samples = random.sample(list_of_samples, int(n))

merged = pd.read_csv('../data/wind_data_simulated.csv')
merged['time'] = pd.to_datetime(merged['time'])
merged['date'] = pd.to_datetime(merged['date'])
merged['Middelgrunden'] = merged['Middelgrunden'].mul(0.3)

with open('../src/output/wind_fits.json', "r") as f:
    fits_best = json.load(f)


from IEEE_plotting_functions import *
apply_ieee_style()

fig, ax = new_fig("single", n_row=1, n_col=2, sharey=True, sharex=False, ax_aspect=1, r=0.8)
n_bins = 150
h = 1
c0 = 0.2

# wind
tmp = fits_best[f'{h}']['parameters']
kappa, gamma, quantile = tmp['kappa'], tmp['gamma'], tmp['quantile']

marker = (merged['hour']==h)
df = merged['Middelgrunden'].loc[marker]
df_toplot = df
ax[0].hist(df_toplot, bins = n_bins, color='C0', density = True, cumulative=True, label="Empirical data")
ax[0].set_ylim(0-0.01, 0.2+0.01)
ax[0].set_xlim(0, quantile*1.05)

inflection_pt = ((gamma-1)/(kappa*gamma))**(1/gamma)
ax[0].axvline(x=-inflection_pt+quantile, lw=2, alpha=0.9, label="Inflection pnt", color='k',)

x = np.linspace(0, quantile, 100)
y = c0*np.exp(-kappa*(-x + quantile)**gamma)
text_print = fits_best[f'{h}']['errors']['ks_pvalue']
ax[0].plot(x, y, color='C3', lw=3, alpha=0.9, label='Weibull CDF')
ax[0].text(0.05, 0.95, fr'$p={text_print:.2f}$', transform=ax[0].transAxes, 
        verticalalignment='top', fontsize=8)
ax[0].set_ylabel(fr'$\varepsilon_{{{h}}}$')
ax[0].set_xlabel('[MW]')
ax[0].set_title('Wind', loc='right')
ax[0].ticklabel_format(axis='y', style='sci', scilimits=(-2,-2))
# ax[0].axhline(y=0.066)
print(f'Plotted hour for wind: {h}')


# EV
with open('../src/output/EV_fits.json', "r") as f:
    fits_best = json.load(f)

n_samples = 365
list_of_samples = range(0, n_samples)
samples = random.sample(list_of_samples, int(n))

n_bins = 80

EV_df_name = f'../data/Spirii/hour{h}.csv'

df = pd.read_csv(EV_df_name, delimiter=',', decimal='.')
print(f'Plotted hour for EV: {h}')
df = df.copy().mul(0.1)
df_tmp = df["upward"].iloc[samples]

ax[1].hist(df_tmp, bins = n_bins, color='C0', density = True, cumulative=True, label="Empirical data")

tmp = fits_best[f'{h}']['parameters']
kappa, gamma, quantile = tmp['kappa'], tmp['gamma'], tmp['quantile']
inflection_pt = ((gamma-1)/(kappa*gamma))**(1/gamma)
ax[1].axvline(x=-inflection_pt+quantile, lw=2, alpha=0.9, label="Inflection point", color='k')

x = np.linspace(0, quantile, 100)
y = c0*np.exp(-kappa*(-x + quantile)**gamma)
text_print = fits_best[f'{h}']['errors']['ks_pvalue']
ax[1].text(0.05, 0.95, fr'$p={text_print:.2f}$', transform=ax[1].transAxes, 
        verticalalignment='top', fontsize=8)
ax[1].plot(x, y, 'C3', lw=3, alpha=0.9, label='Weibull CDF')
ax[1].set_ylim(0-0.01, 0.2+0.01)
ax[1].set_xlim(0, quantile*1.05)

ax[1].set_xlabel('[MW]')
ax[1].set_title('EV', loc='right')
ax[1].ticklabel_format(axis='y', style='sci', scilimits=(-2,-2))
# ax2 = ax[1].twinx()
# ax2.set_ylabel("-", color='white')
# ax2.tick_params(axis='y', labelcolor='white', labelsize=0)
# ax2.minorticks_off()
# ax2.tick_params(which='major', length=0, width=0, color='white')
# ax2.set_box_aspect(1)
# ax2.grid(False)

handles, labels = ax[1].get_legend_handles_labels()
fig.tight_layout()
fig.legend(loc='upper center', bbox_to_anchor=(0.5, 0.13), ncol=3, frameon=False, handles=handles, labels=labels)
# fig.tight_layout()

save_fig(fig, "single", f"../output/fitted_dist_h{h}.pdf")
# %%
