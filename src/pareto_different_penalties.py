# %%
from config_optimization import *

# %% VARY EPSILON AND PENALTY TO CONSTRUCT PARETO FRONT STATIC

model = "static" # "static" or "dynamic"
n = 50
eps_range = np.linspace(0.001, 0.2, n).tolist()
n2 = 10
pen_range = np.linspace(500, 8000, n2).tolist()

demand_res_static = {}
bids_res_static = {}
offered_bids_static = {}
obj_res_static = {}
hourly_res_static = {}
failure_cost_static = {}
procurement_cost_static = {}
shortfalls_res_static = {}

for i in range(n):
    for j in range(n2):
        eps_input = eps_range[i]
        penalty = pen_range[j]
        print(f"Running {model} model with epsilon={eps_input:.4f} and penalty={penalty:.1f}...")

        base_parameters = dict(
            model_type = model,
            GENERATORS = GENERATORS,
            HOURS = HOURS,
            SCENARIOS = SCENARIOS,
            penalty = penalty,
            demand = {i: 50 for i in range(N_TIME)},
            eps_sys = 0.1,
            bigM = {i: 50 for i in range(N_TIME)},
            eps_input = eps_input,
            defined_percentile = 0.2
        )

        data = InputData(base_parameters)
        mm = OptimizationProblem(data, generators=[g1, g2, g3])

        mm.run(tee=False)
        mmm = Accessors(mm)
        bids_res_static[eps_range[i], pen_range[j]] = mmm.get_something("accepted_bid")
        offered_bids_static[eps_range[i], pen_range[j]] = mmm.get_something("offered_bid")
        obj_res_static[eps_range[i], pen_range[j]] = mmm.get_objective() # since eps is input, this is the exact solution
        shortfalls_res_static[eps_range[i], pen_range[j]] = mmm.get_total_shortfall()
        failure_cost_static[eps_range[i], pen_range[j]] = mmm.failure_cost()
        procurement_cost_static[eps_range[i], pen_range[j]] = mmm.get_procurement_cost()


# %%

def custom_sci_notation(num, decimal_places=2):
    # Get standard scientific notation string
    raw_str = f"{num:.{decimal_places}e}"
    
    # Split significand and exponent
    significand, exponent = raw_str.split("e")
    
    # Clean up the exponent format (remove leading zeros and plus sign)
    exponent_val = int(exponent)
    
    return fr"${significand} \times 10^{exponent_val}$"

# %% PLOT IT
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import matplotlib.cm as cm
import numpy as np

fig, ax = new_fig("single", n_row=1, n_col=1, sharey=False, sharex=False, aspect=0.6, r=0.9)

base = "#52796f"
cmap = mcolors.LinearSegmentedColormap.from_list(
    "custom", [g2.color, g1.color, g3.color], N=256
)
colors = [cmap(i / (n2 - 1)) for i in range(n2)]

min_cost = []
min_cost_eps = []
# PARETO CURVE:
for j in range(n2):
    obj_to_plot = [obj_res_static[eps_range[i], pen_range[j]] for i in range(n)]
    ax.plot([1-e for e in eps_range], obj_to_plot, color=colors[j], linewidth=2.5)
    ind = np.argmin(obj_to_plot)
    print(1-eps_range[ind], obj_to_plot[ind])
    min_cost.append(obj_to_plot[ind])
    min_cost_eps.append(1-eps_range[ind])
    ax.scatter(1-eps_range[ind], obj_to_plot[ind], color=colors[j], marker='D', s=15, linewidths=0, zorder=2, edgecolors=colors[0])

ax.set_ylabel("In-sample cost [\u20ac]")
ax.set_xlabel(r"$1-\varepsilon$")
# ax.set_title("Static", loc='right')
ax.set_xlim(0.8,1)
ax.ticklabel_format(axis='y', style='sci', scilimits=(4,4))
ax.axvline(0.9, color='k', linestyle='dashed', linewidth=1.5, label="Energinet ad hoc reliability")

legend_elements = [Line2D([0], [0], marker='D', linestyle='None', color=colors[-1],
                          markerfacecolor=colors[-1], markersize=3, label='Optimal reliability'),
                   Line2D([0], [0], color=colors[-1], lw=2, label='Static obj val'),
                   Line2D([0], [0], color='k', lw=1.5, linestyle='dashed', label='Energinet ad hoc reliability')]

fig.legend(loc='upper center', bbox_to_anchor=(0.5, 0.02), ncol=3, frameon=False, handles=legend_elements)
fig.tight_layout(pad=0.3)

sm = cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(vmin=0, vmax=9))
sm.set_array([])  # required even if unused
cb = fig.colorbar(sm, ax=ax, fraction=0.02, pad=0.08, orientation='vertical')
cb.set_label(label=r"$\rho^{\rm sys} [\times 10^2]$", labelpad=0, y=0.5, rotation=90)
cb.set_ticks([0, 9])
cb.set_ticklabels([])
text = custom_sci_notation(pen_range[0],0)
cb.ax.text(0.5, -0.05, int(pen_range[0]/1e2),  # below bottom
    transform=cb.ax.transAxes,
    ha='center', va='top', fontsize=8, color='k')
text = custom_sci_notation(pen_range[-1],0)
cb.ax.text(0.5, 1.13, int(pen_range[-1]/1e2),  # above top
    transform=cb.ax.transAxes,
    ha='center', va='top', fontsize=8, color='k')

save_fig_bool = True
if save_fig_bool:
    fig.savefig(f"../output/pareto_static_penalty.pdf", bbox_inches='tight', pad_inches=0.01, dpi=300)


# %%
# reduction in cost from P90

model = "static" # "static" or "dynamic"
n2 = 10
pen_range = np.linspace(500, 8000, n2).tolist()

obj_res_static_P90 = {}

for j in range(n2):
    eps_input = 0.1
    penalty = pen_range[j]
    print(f"Running model with epsilon={eps_input:.4f} and penalty={penalty:.1f}...")

    base_parameters = dict(
        model_type = model,
        GENERATORS = GENERATORS,
        HOURS = HOURS,
        SCENARIOS = SCENARIOS,
        penalty = penalty,
        demand = {i: 50 for i in range(N_TIME)},
        eps_sys = 0.1,
        bigM = {i: 50 for i in range(N_TIME)},
        eps_input = eps_input,
        defined_percentile = 0.2
    )

    data = InputData(base_parameters)
    mm = OptimizationProblem(data, generators=[g1, g2, g3])

    mm.run(tee=False)
    mmm = Accessors(mm)
    obj_res_static_P90[pen_range[j]] = mmm.get_objective()

# %%
# Compute percentage cost reduction from moving from Energinet ad hoc reliability to optimal point on curve

P90_cost = [obj_res_static_P90[pen_range[j]] for j in range(n2)]
cost_reduction = [(P90_cost[i] - min_cost[i]) / P90_cost[i] * 100 for i in range(n2)]
print("Percentage cost reduction from moving from Energinet ad hoc reliability to optimal point on curve:")
print(f'{min(cost_reduction):.2f}%-{max(cost_reduction):.2f}%')

# %% Cost reduction from static to dynamic with different reliability levels

n2 = 10
pen_range = np.linspace(500, 8000, n2).tolist()
obj_res = {}

for j in range(n2):
    for model in ['static', 'dynamic']:
        penalty = pen_range[j]
        print(f"Running {model} model with penalty={penalty:.1f}...")
        eps_input = np.nan if model=='static' else {i: np.nan for i in range(N_TIME)} 
        base_parameters = dict(
            model_type = model,
            GENERATORS = GENERATORS,
            HOURS = HOURS,
            SCENARIOS = SCENARIOS,
            penalty = penalty,
            demand = {i: 50 for i in range(N_TIME)},
            eps_sys = 0.1,
            bigM = {i: 50 for i in range(N_TIME)},
            eps_input = eps_input,
            defined_percentile = 0.2
        )

        data = InputData(base_parameters)
        mm = OptimizationProblem(data, generators=[g1, g2, g3])

        mm.run(tee=False)
        mmm = Accessors(mm)
        obj_res[model, pen_range[j]] = mmm.get_original_objective()

# %%

for j in range(n2):
    print(100*(obj_res['static',pen_range[j]]-obj_res['dynamic',pen_range[j]])/obj_res['static',pen_range[j]])
# %%

static_cost = [obj_res['static',pen_range[j]] for j in range(n2)]
dynamic_cost = [obj_res['dynamic',pen_range[j]] for j in range(n2)]
cost_reduction = [(static_cost[i] - dynamic_cost[i]) / static_cost[i] * 100 for i in range(n2)]
print("Percentage cost reduction from moving from static to dynamic reliability:")
print(f'{min(cost_reduction):.2f}%-{max(cost_reduction):.2f}%')
# %%
