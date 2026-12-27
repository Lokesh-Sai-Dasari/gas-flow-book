---
kernelspec:
  name: python3
  display_name: Python 3
title: Why a rocket nozzle is narrow in the middle
---

Water speeds up when a hose narrows. Air does the same, but only until it reaches the speed of sound. Beyond that the rule turns round, and the channel must get *wider* for the air to go faster. The reason is density: supersonic air thins out faster than it speeds up, so the same mass needs more room.

The report writes this as the area of the channel divided by the area where the air is exactly at Mach 1:

```{math}
\frac{A}{A_*} = \frac{1}{M}\left[\frac{2}{\gamma+1}\left(1+\frac{\gamma-1}{2}M^2\right)\right]^{\frac{\gamma+1}{2(\gamma-1)}}
```

Here $\gamma$ (gamma) describes the gas. It is 1.4 for air. Move the slider to see other gases.

```{code-cell} python
:tags: [remove-input]
import sys; sys.path.insert(0, "..")
import numpy as np, plotly.graph_objects as go, gasflow as f
m = np.linspace(.12, 4, 200)
gases = [1.2, 1.3, 1.4, 1.5, 1.6, 1.67]
fig = go.Figure()
for g in gases:
    fig.add_scatter(x=m, y=f.area(m, g), visible=g == 1.4, line=dict(color="#1f5f8b", width=3), name="area", hovertemplate="Mach %{x:.2f}<br>area %{y:.2f}<extra></extra>")
fig.update_layout(template="plotly_white", height=420, showlegend=False, margin=dict(l=60, r=20, t=30, b=40), yaxis=dict(title="Area divided by narrowest area", range=[0, 6]), xaxis_title="Mach number",
    sliders=[dict(active=2, currentvalue=dict(prefix="gamma = "), pad=dict(t=45), steps=[dict(label=f"{g:g}", method="update", args=[{"visible": [h == g for h in gases]}]) for g in gases])])
fig.show()
```

The curve touches 1 at Mach 1 and rises on both sides. Every area except the narrowest therefore fits two speeds, one below and one above the speed of sound. Which one the air takes depends on the pressure at the end of the nozzle.

What the air gives up in exchange for speed is pressure, density and temperature:

```{code-cell} python
:tags: [remove-input]
m = np.linspace(0, 4, 200)
fig = go.Figure()
for fn, name, color in ((f.temperature, "temperature", "#c2571a"), (f.density, "density", "#5b7f3a"), (f.pressure, "pressure", "#1f5f8b")):
    fig.add_scatter(x=m, y=fn(m), name=name, line=dict(color=color, width=3), hovertemplate="Mach %{x:.2f}<br>" + name + " %{y:.3f}<extra></extra>")
fig.update_layout(template="plotly_white", height=380, margin=dict(l=60, r=20, t=30, b=40), xaxis_title="Mach number", yaxis_title="Share of the value at rest", legend=dict(x=.75, y=.95))
fig.show()
```

A check that needs no table: mass cannot appear or vanish, so density × speed × area must be the same everywhere along the nozzle.

```{code-cell} python
m = np.array([.3, .7, 1, 1.5, 2.5, 4])
print(np.round(f.density(m) * f.speed(m) * f.area(m), 6))
```
