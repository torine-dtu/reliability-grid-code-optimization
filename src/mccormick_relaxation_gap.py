# %%
from config_optimization import *

# OPTIMAL EPS RESULTS FOR PENALTY x AND SYSTEM RELIABILITY 90%

start_time = time.perf_counter()

model = 'static' # "static" or "dynamic"
eps_input = {i: np.nan for i in range(N_TIME)} if model == 'dynamic' else np.nan

input_meta = dict(
    model_type = model,
    GENERATORS = GENERATORS,
    HOURS = HOURS,
    SCENARIOS = SCENARIOS,
    penalty = 1000,
    demand = {i: 50 for i in range(N_TIME)},
    eps_sys = 0.1,
    bigM = {i: 50 for i in range(N_TIME)},
    eps_input = eps_input,
    defined_percentile = 0.2
)

data = InputData(input_meta)

mm = OptimizationProblem(data, generators=[g1, g2, g3])

mm.run(tee=False, tuning=True)

end_time = time.perf_counter()
print(f"Model: {model}")
print(f"Elapsed time: {end_time - start_time:.4f} seconds")

mmm = Accessors(mm)
optimal_eps = mmm.get_something("eps")['eps']
print(f"Optimal objective value: \u20ac{mmm.get_original_objective():,.2f}")
print(f"Optimal objective value (optimization): \u20ac{mmm.get_objective():,.2f}")
print(f"Absolute difference of optimal objectives (original and relaxed): {100*(mmm.get_original_objective() - mmm.get_objective())/mmm.get_original_objective():,.2f}%")
print(f"MIP gap: {mmm.get_mipgap():.4f}")
print(f"Optimal reliability: {1-optimal_eps:,.2f}")

optimal_accepted_bids = {f'accepted_bid[{t},{g}]': mmm.get_something(f"accepted_bid[{t},{g}]")[f"accepted_bid[{t},{g}]"] for t in HOURS for g in GENERATORS}
optimal_demand = mmm.get_cleared_demand()

# %% APPROXIMATION GAP EPS*ACCEPTED BID

for t in HOURS:
    for i in GENERATORS:
        if mmm.get_something('accepted_bid')[f'accepted_bid[{t},{i}]']*optimal_eps > 0:
            print(100*abs(mmm.get_something('accepted_bid')[f'accepted_bid[{t},{i}]']*optimal_eps - mmm.get_something('u_epsb')[f'u_epsb[{t},{i}]'])/mmm.get_something('accepted_bid')[f'accepted_bid[{t},{i}]']*optimal_eps)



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

start_time = time.perf_counter()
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
        obj_res_static[eps_range[i], pen_range[j]] = mmm.get_objective()
        shortfalls_res_static[eps_range[i], pen_range[j]] = mmm.get_total_shortfall()
        failure_cost_static[eps_range[i], pen_range[j]] = mmm.failure_cost()
        procurement_cost_static[eps_range[i], pen_range[j]] = mmm.get_procurement_cost()

end_time = time.perf_counter()
print(f"Model: {model}")
print(f"Elapsed time: {end_time - start_time:.4f} seconds")

# %%
# These are the results of cost and eps when evaluated exactly (no optimization) so objective and "original" objective result in the same value (no optimization gap)

min_cost = []
min_cost_eps = []
for j in range(n2):
    obj_to_plot = [obj_res_static[eps_range[i], pen_range[j]] for i in range(n)]
    ind = np.argmin(obj_to_plot)
    print(1-eps_range[ind], obj_to_plot[ind])
    min_cost.append(obj_to_plot[ind])
    min_cost_eps.append(1-eps_range[ind])

# %% VARY PENALTY AND FIND OPTIMAL EPSILON
# These are the results of cost and eps when optimized

model = "static" # "static" or "dynamic"
eps_input = {i: np.nan for i in range(N_TIME)} if model == 'dynamic' else np.nan
n2 = 10
pen_range = np.linspace(500, 8000, n2).tolist()

optimal_obj_static = {}
optimal_eps_static = {}
optimal_original_obj_static = {}

for j in range(n2):
    penalty = pen_range[j]
    print(f"Running {model} model to optimality with penalty={penalty:.1f}...")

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
    optimal_obj_static[pen_range[j]] = mmm.get_objective()
    optimal_original_obj_static[pen_range[j]] = mmm.get_original_objective()
    optimal_eps_static[pen_range[j]] = mmm.get_eps_result()


# %%

def custom_sci_notation(num, decimal_places=2):
    # Get standard scientific notation string
    raw_str = f"{num:.{decimal_places}e}"
    
    # Split significand and exponent
    significand, exponent = raw_str.split("e")
    
    # Clean up the exponent format (remove leading zeros and plus sign)
    exponent_val = int(exponent)
    
    return fr"${significand} \times 10^{exponent_val}$"
# %%
# Figure illustrating the difference in results in cost and eps when evaluated exactly and using McCormick
import matplotlib.colors as mcolors
import matplotlib.cm as cm

base = "#52796f"
cmap = mcolors.LinearSegmentedColormap.from_list(
    "custom", [g2.color, g1.color, g3.color], N=256
)
colors = [cmap(i / (n2 - 1)) for i in range(n2)]

fig, ax = new_fig("single", n_row=1, n_col=1, sharey=False, sharex=False, aspect=0.6, r=0.7)

for j in range(n2):
    ax.scatter(min_cost_eps[j], min_cost[j], color=colors[j], label='Original' if j==n2-1 else '')
    ax.scatter(1-optimal_eps_static[pen_range[j]]['eps'], optimal_obj_static[pen_range[j]], color=colors[j], label='McCormick' if j==n2-1 else '', marker='D')
    print(f"{pen_range[j]:.2f}, {100*(min_cost[j]-optimal_obj_static[pen_range[j]])/min_cost[j]:.2f}%, {(1-optimal_eps_static[pen_range[j]]['eps'])-min_cost_eps[j]:.2f}")
ax.set_ylabel("Cost [\u20ac]")
ax.set_xlabel(r"$1-\varepsilon$")
ax.set_xlim(0.79, 0.92)
ax.ticklabel_format(axis='y', style='sci', scilimits=(4,4))
ax.legend(loc='lower right', markerfirst=False)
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

fig.savefig(f"../output/mccormick_gap.pdf", bbox_inches='tight', pad_inches=0.01, dpi=300)
# %%
