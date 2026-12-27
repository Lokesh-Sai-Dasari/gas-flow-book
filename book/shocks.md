---
kernelspec:
  name: python3
  display_name: Python 3
title: Supersonic air meets a wedge
---

Air ahead of a supersonic wedge gets no warning, because the warning would travel at the speed of sound. The air turns all at once, in a thin **shock wave** that starts at the tip. Pressure, density and temperature jump there.

The report gives the link between the Mach number $M$, the angle of the wave $\theta$ and the angle of the wedge $\delta$ as a chart. Drawn from the equation:

```{code-cell} python
:tags: [remove-input]
import sys; sys.path.insert(0, "..")
import numpy as np, plotly.graph_objects as go, gasflow as f
machs = [1.3, 1.5, 1.8, 2, 2.5, 3, 4, 6]
fig = go.Figure()
for i, m in enumerate(machs):
    limit, at = f.strongest_turn(m)
    for lo, hi, dash in ((float(f.mach_angle(m)), at, "solid"), (at, 90, "dot")):
        w = np.linspace(lo, hi, 80)
        fig.add_scatter(x=f.wedge_angle(m, w), y=w, visible=m == 2, line=dict(color="#1f5f8b", width=3, dash=dash), name="usual wave" if dash == "solid" else "strong wave",
                        hovertemplate="wedge %{x:.1f}°<br>wave %{y:.1f}°<extra></extra>")
    fig.add_scatter(x=[limit], y=[at], visible=m == 2, mode="markers+text", text=[f"limit {limit:.1f}°"], textposition="middle right", marker=dict(color="#c2571a", size=10), name="limit", hoverinfo="skip")
fig.update_layout(template="plotly_white", height=460, margin=dict(l=60, r=20, t=30, b=40), xaxis=dict(title="Angle of the wedge (degrees)", range=[0, 50]), yaxis=dict(title="Angle of the shock wave (degrees)", range=[0, 92]), legend=dict(x=.75, y=.15),
    sliders=[dict(active=3, currentvalue=dict(prefix="Mach "), pad=dict(t=45), steps=[dict(label=f"{m:g}", method="update", args=[{"visible": [j // 3 == i for j in range(3 * len(machs))]}]) for i, m in enumerate(machs)])])
fig.show()
```

Two things are worth trying with the slider:

- **There is a limit.** At Mach 2 no attached wave can turn the air by more than about 23 degrees. A blunter wedge pushes the wave off its tip, and the simple equation no longer applies. In the library `wave_angle` then returns `None`.
- **One wedge has two answers.** The equation allows a weak and a strong wave. A wedge in open air shows the weak one (solid line).

```{code-cell} python
for wedge in (0, 10, 20, 25):
    print(wedge, f.wave_angle(2, wedge))
```

A shock is not free. The table shows the total pressure that is left behind a wave that stands square to the flow. It is the reason why supersonic engine inlets use several weak waves and not one strong one.

```{code-cell} python
for m in (1.2, 1.5, 2, 3):
    print(f"Mach {m}: {f.shock_total_pressure(m):.1%} left, Mach {f.shock_mach(m):.2f} behind the wave")
```
