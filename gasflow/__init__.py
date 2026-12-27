"""Flow of a gas at high speed: the equations of NACA Report 1135 (1953) as functions that accept numbers or numpy arrays.

`g` is the ratio of specific heats, 7/5 for air. Angles are in degrees.
"""
import numpy as np
from scipy.optimize import brentq

G = 1.4


# Flow without losses. "total" is the state the gas would have if it were brought to rest gently.
def temperature(m, g=G): return 1 / (1 + (g - 1) / 2 * np.square(m, dtype=float))
def pressure(m, g=G): return temperature(m, g) ** (g / (g - 1))
def density(m, g=G): return temperature(m, g) ** (1 / (g - 1))
def beta(m): return np.sqrt(np.abs(np.square(m, dtype=float) - 1))
def dynamic_pressure(m, g=G): return g / 2 * np.square(m, dtype=float) * pressure(m, g)
def speed(m, g=G): return m * np.sqrt((g + 1) / 2 * temperature(m, g))


def area(m, g=G):
    """Area of a channel divided by the area where the flow reaches the speed of sound."""
    m = np.asarray(m, float)
    with np.errstate(divide="ignore"):
        return (2 / (g + 1) / temperature(m, g)) ** ((g + 1) / 2 / (g - 1)) / m


# Supersonic flow only
def _supersonic(m):
    if np.any(np.asarray(m) < 1):
        raise ValueError("this quantity exists only for a Mach number of 1 or more")
    return np.asarray(m, float)


def mach_angle(m): return np.degrees(np.arcsin(1 / _supersonic(m)))


def turning_angle(m, g=G):
    """Prandtl-Meyer angle: how far a flow that began at Mach 1 has turned around a corner."""
    k, b = np.sqrt((g + 1) / (g - 1)), np.sqrt(np.square(_supersonic(m)) - 1)
    return np.degrees(k * np.arctan(b / k) - np.arctan(b))


# Across a shock wave that stands square to the flow: behind divided by ahead
def shock_mach(m, g=G):
    m2 = np.square(_supersonic(m))
    return np.sqrt((1 + (g - 1) / 2 * m2) / (g * m2 - (g - 1) / 2))


def shock_pressure(m, g=G): return 1 + 2 * g / (g + 1) * (np.square(_supersonic(m)) - 1)
def shock_density(m, g=G): return (g + 1) * np.square(_supersonic(m)) / ((g - 1) * np.square(m, dtype=float) + 2)
def shock_temperature(m, g=G): return shock_pressure(m, g) / shock_density(m, g)
def shock_total_pressure(m, g=G): return shock_density(m, g) ** (g / (g - 1)) * shock_pressure(m, g) ** (-1 / (g - 1))


def pitot(m, g=G):
    """Pressure ahead of the shock divided by the pressure a forward-facing tube measures behind it."""
    return pressure(m, g) / shock_total_pressure(m, g)


# A shock at an angle, as a wedge makes
def wedge_angle(m, wave, g=G):
    """Angle a flow turns through at a shock wave that is inclined by `wave` degrees."""
    s = np.radians(wave)
    x = np.square(m) * np.sin(s) ** 2 - 1
    return np.degrees(np.arctan(2 / np.tan(s) * x / (np.square(m) * (g + np.cos(2 * s)) + 2)))


def strongest_turn(m, g=G):
    """(largest wedge angle with an attached shock, its wave angle)."""
    m2 = float(np.square(_supersonic(m)))
    s2 = ((g + 1) / 4 * m2 - 1 + np.sqrt((g + 1) * (1 + (g - 1) / 2 * m2 + (g + 1) / 16 * m2 ** 2))) / (g * m2)
    wave = float(np.degrees(np.arcsin(np.sqrt(s2))))
    return float(wedge_angle(m, wave, g)), wave


def wave_angle(m, wedge, g=G, strong=False):
    """Wave angle for a wedge, or None when the shock stands off in front of it. The weak answer is the one normally seen."""
    limit, at = strongest_turn(m, g)
    if wedge < 0 or wedge > limit:
        return None
    low, high = (at, 90.0) if strong else (float(mach_angle(m)), at)
    f = lambda w: float(wedge_angle(m, w, g)) - wedge
    if abs(f(at)) < 1e-9:
        return at
    return brentq(f, low, high) if f(low) * f(high) < 0 else (low if abs(f(low)) < abs(f(high)) else high)
