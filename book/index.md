---
kernelspec:
  name: python3
  display_name: Python 3
title: High-speed gas flow
---

In 1953 the American aeronautics agency NACA printed [Report 1135](https://ntrs.nasa.gov/citations/19930091059), 70 pages of equations, tables and charts for air moving near or above the speed of sound. Engineers looked up their numbers in it for decades. Today it is a scanned PDF in which nothing can be calculated or searched reliably.

These pages turn its central part into something you can run and change:

- [](nozzle.md): why a rocket nozzle is narrow in the middle.
- [](shocks.md): what happens when supersonic air hits a wedge.
- [](tables.md): are the printed tables right? Every readable value is compared with the equations.

One word is used throughout. The **Mach number** is the speed of the air divided by the speed of sound in it, so Mach 2 is twice the speed of sound.

All the equations are in one small Python library, `gasflow`, and can be used without the book:

```{code-cell} python
import sys; sys.path.insert(0, "..")
import gasflow as f
print(f"Air at Mach 2 has cooled to {f.temperature(2):.1%} of its resting temperature (absolute scale).")
print(f"A 10 degree wedge at Mach 2 makes a shock wave at {f.wave_angle(2, 10):.1f} degrees.")
```
