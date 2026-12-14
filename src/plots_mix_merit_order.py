# %% generation mix and merit order in one plot. given that everything else is run before (20260422_only_system_penalty.py)
colors = [wind_color, ev_color, conv_color]

hours = [min_cost_h, max_cost_h, max_h]
index = [min_cost_ind, max_cost_ind, max_ind]

# figsize = width x height
fig, ax = plt.subplots(3,2,figsize=(2*(2*fig_height_in/3), 2*fig_height_in))
for i in range(ax.shape[0]):
    for j in range(ax.shape[1]):
        set_ax_prefs(ax[i,j])
        ax[i,j].set_box_aspect(1)

for i in range(ax.shape[0]):
    h = hours[i]
    bids1, bids2, bids3 = [], [], []
    for e in eps_range:
        bids1.append(bids_res[e][f'accepted_bid[{h},1]'])
        bids2.append(bids_res[e][f'accepted_bid[{h},2]'])
        bids3.append(bids_res[e][f'accepted_bid[{h},3]'])

    ax[i,0].stackplot(eps_range, bids2, bids1, bids3, colors=colors, labels=['Wind', 'EV', 'Conv.'])
    ax[i,0].set_ylabel(f'Hour {h}')
    ax[i,0].set_ylim(0, 550)
    #ax[i,0].set_xlabel(r'$\varepsilon$')
    ax[i,0].ticklabel_format(axis='y', style='sci', scilimits=(2,2))
    ax[i,0].axvline(eps_range[index[i]], color='black', linestyle='dashed', linewidth=1, label=r"$\varepsilon_t^*$")

    ax02 = ax[i,0].twinx() 
    ax02.grid(False)
    set_ax_prefs_twin(ax02)
    ax02.set_box_aspect(1)
    ax02.set_ylim(0, 3000)
    ax02.ticklabel_format(axis='y', style='sci', scilimits=(2,2))

    ax02.plot(eps_range, [failure_cost[e][h] for e in eps_range], linewidth=2,  color=shortfall_color, label=r"$c_t(s)$")
    max_c = max([failure_cost[e][h] for e in eps_range])
    #ax02.axes.get_yaxis().set_visible(False)
    if i == 0:
        ax[0,0].set_title(fr'$\varepsilon_t$ v. $b_{{t,i}}$', loc="left")
        ax02.set_title(fr'$\varepsilon_t$ v. c(shortfall)', loc="right", color=shortfall_color)

handles1, labels1 = ax[1,0].get_legend_handles_labels()
handles2, labels2 = ax02.get_legend_handles_labels()

handles = handles1 + handles2
labels = labels1 + labels2
fig.legend(loc='upper center', bbox_to_anchor=(0.27, 0.015), ncol=2, frameon=False, handles=handles, labels=labels)

color1 = '#377954'
color2 = '#3d738b'
color3 = '#a7535b'
def get_eps_price(eps, g):
    generator_cost_intercept = {'g1': 45, 'g2': 30, 'g3': 100}
    generator_cost_slope = {'g1': 25, 'g2': 20, 'g3': 0}
    return generator_cost_intercept[f"g{g}"] - generator_cost_slope[f"g{g}"]*eps/0.2

hours_plot = [min_cost_h, max_cost_h, max_h]
best_eps = [eps_range[min_cost_ind], eps_range[max_cost_ind], eps_range[max_ind]]
for i in range(ax.shape[0]):
    h = hours_plot[i]
    bids1, bids2, bids3 = {}, {}, {}
    eps_plot = [eps_range[0], best_eps[i], eps_range[-1]]
    for e in eps_plot:
        bids1 = bids_res[e][f'accepted_bid[{h},1]']
        bids2 = bids_res[e][f'accepted_bid[{h},2]']
        bids3 = bids_res[e][f'accepted_bid[{h},3]']
        if e == eps_range[0]:
            color, linestyle, label = conv_color, "solid", fr"${e}$"
        elif e == eps_range[-1]:
            color, linestyle, label = ev_color, "solid", fr"${e}$"
        elif e == best_eps[i]:
            color, linestyle, label = color3, "dashed", fr"$\varepsilon_t^*$"
        ax[i,1].step(np.cumsum([0, bids2, bids1, bids3, 50]), [0,get_eps_price(e, 2),get_eps_price(e, 1),get_eps_price(e, 3), get_eps_price(e, 3)], label=label, linestyle=linestyle, color=color, linewidth=2)
        if e == best_eps[i] and e == eps_range[0]:
            color, linestyle, label = color3, "dashed", fr"$\varepsilon_t^*$"
            ax[i,1].step(np.cumsum([0, bids2, bids1, bids3, 50]), [0,get_eps_price(e, 2),get_eps_price(e, 1),get_eps_price(e, 3), get_eps_price(e, 3)], linestyle=linestyle, color=color)
        
        ax[i,1].axvline(demand_res[e][f"demand[{h}]"], linestyle="dashed", label=r"$D_t$" if e==eps_plot[-1] else "")

        ax[i,1].ticklabel_format(axis='y', style='sci', scilimits=(0,0))
        #ax[i,1].set_xlabel("[kW]")

ax[0,1].set_title(r"$b_{t,i}$ v. $\lambda_t$", loc="left")
handles1, labels1 = ax[0,1].get_legend_handles_labels()
fig.tight_layout()
leg = fig.legend(loc='upper center', bbox_to_anchor=(0.75, 0.015), ncol=2, frameon=False, handles=handles1, labels=labels1)

# plt.savefig('Latex\\686fa94c623cde79680deee6\\mix_and_merit.pdf', dpi=300, bbox_inches='tight')

# %%

# %% PARETO CURVES STATIC AND DYNAMIC
fig, ax = plt.subplots(1,2,figsize=(2*(2*fig_height_in/3), fig_height_in_2subplots))
for a in ax:
    set_ax_prefs(a)
    a.set_box_aspect(1)

color1 = '#377954'
color2 = '#3d738b'
color3 = '#a7535b'

# PARETO CURVE ALL HOURS:
ax[0].plot(eps_range, obj_res.values(), color='grey', linewidth=2, label="Obj val")
ind = list(obj_res.keys())[list(obj_res.values()).index(min(obj_res.values()))]
ax[0].scatter(ind, obj_res[ind], color='grey', s=15, linewidths=0)
ax[0].text(0.13, 0.98e6, fr'$\varepsilon^* =$ {ind:.2f}', color='grey')
ax[0].set_title(r"$\varepsilon$ v. total cost", loc='right')

# PARETO CURVE HOURLY:
max_eps = 0
min_eps = 0.2
min_cost = 1e6
max_cost = 0
for i in range(24):
    y_val = []
    for j in range(n):
        y_val.append(hourly_res[eps_range[j]][i])
    ax[1].plot(eps_range, y_val, color='grey', linewidth=1.2, alpha=0.5, linestyle='solid', zorder=1)
    ind = y_val.index(min(y_val))
    if eps_range[ind] > max_eps: 
        max_eps = eps_range[ind]
        max_y = y_val
        max_h = i
        max_ind = ind
    if eps_range[ind] < min_eps: 
        min_eps = eps_range[ind]
        min_y = y_val
        min_h = i
        min_ind = ind
    if y_val[ind] < min_cost:
        min_cost_h = i
        min_cost_y = y_val
        min_cost = min(min_cost_y)
        min_cost_ind = min_cost_y.index(min_cost)
    if y_val[ind] > max_cost:
        max_cost_h = i
        max_cost_y = y_val
        max_cost = max(max_cost_y)
        max_cost_ind = ind
    ax[1].scatter(eps_range[ind], y_val[ind], color='grey', s=8, alpha=0.5, linewidths=0, zorder=1)

ax[1].ticklabel_format(axis='y', style='sci', scilimits=(4,4))
ax[1].plot(eps_range, max_y, color=color1, linewidth=2, linestyle='solid', label=f'Hour {max_h}', zorder=2)
ax[1].scatter(max_eps, max_y[max_ind], color=color1, s=15, linewidths=0)
ax[1].text(0.12, 3.8e4, fr'$\varepsilon_{{{max_h}}}^* =$ {max_eps:.2f}', color=color1)

ax[1].plot(eps_range, min_cost_y, color=color3, linewidth=2, linestyle='solid', label=f'Hour {min_cost_h}')
ax[1].scatter(eps_range[min_cost_ind], min_cost_y[min_cost_ind], color=color3, s=15, linewidths=0)
ax[1].text(0.1, 2.7e4, fr'$\varepsilon_{min_cost_h}^* =$ {eps_range[min_cost_ind]:.2f}', color=color3, zorder=2)

ax[1].plot(eps_range, max_cost_y, color=color2, linewidth=2, linestyle='solid', label=f'Hour {max_cost_h}')
ax[1].scatter(eps_range[max_cost_ind], max_cost_y[max_cost_ind], color=color2, s=15, linewidths=0)
ax[1].text(0.13, 4.6e4, fr'$\varepsilon_{max_cost_h}^* =$ {eps_range[max_cost_ind]:.2f}', color=color2, zorder=2)

ax[1].set_title(fr"$\varepsilon_t$ v. hourly cost", loc='right')

from matplotlib.lines import Line2D

handles1, labels1 = ax[0].get_legend_handles_labels()
handles2, labels2 = ax[1].get_legend_handles_labels()

custom_lines = [Line2D([], [], color='grey', marker='o', linestyle='None', markersize=3, label=r"$\varepsilon_^*$")]

handles = custom_lines + handles1 + [handles2[1]] + [handles2[2]] + [handles2[0]]
labels = [r"$\varepsilon_t^*$"] + labels1 + [labels2[1]] + [labels2[2]] + [labels2[0]]
fig.legend(loc='upper center', bbox_to_anchor=(0.5, 0.09), ncol=3, frameon=False, handles=handles, labels=labels)
plt.tight_layout()
# plt.savefig('Latex\\686fa94c623cde79680deee6\\pareto_all_v2.pdf', dpi=300, bbox_inches='tight')