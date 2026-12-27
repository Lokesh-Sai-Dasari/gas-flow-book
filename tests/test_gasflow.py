import numpy as np
import pytest

import gasflow as f
from gasflow import scan


@pytest.mark.parametrize("name,m,value,tolerance", [      # read by eye from the printed tables
    ("pressure", 0.5, .8430, 5e-5), ("area", 0.5, 1.3398, 5e-5), ("speed", 0.5, .53452, 5e-6), ("dynamic_pressure", 0.5, .1475, 5e-5),
    ("density", 1.0, .6339, 5e-5), ("pressure", 2.0, .1278, 5e-5), ("area", 2.0, 1.688, 5e-4), ("turning_angle", 2.0, 26.380, 5e-4),
    ("mach_angle", 2.0, 30.0, 5e-3), ("shock_mach", 2.0, .5774, 5e-5), ("shock_pressure", 2.0, 4.5, 5e-4), ("shock_density", 2.0, 2.667, 5e-4),
    ("shock_temperature", 2.0, 1.688, 5e-4), ("shock_total_pressure", 2.0, .7209, 5e-5), ("pitot", 2.0, .1773, 5e-5), ("temperature", 3.0, .3571, 5e-5)])
def test_agrees_with_the_printed_page(name, m, value, tolerance):
    assert getattr(f, name)(m) == pytest.approx(value, abs=tolerance * 1.01)


@pytest.mark.parametrize("g", [1.2, 1.4, 5 / 3])
def test_mass_momentum_and_energy_are_kept_across_a_shock(g):
    m = np.linspace(1, 6, 40)
    m2, p, r = f.shock_mach(m, g), f.shock_pressure(m, g), f.shock_density(m, g)
    t = f.shock_temperature(m, g)
    assert np.allclose(m, r * m2 * np.sqrt(t))                                   # mass
    assert np.allclose(1 + g * m ** 2, p * (1 + g * m2 ** 2))                    # momentum
    assert np.allclose(1 / f.temperature(m, g), t / f.temperature(m2, g))        # energy


def test_flow_through_a_nozzle_carries_the_same_mass_everywhere():
    m = np.linspace(.1, 5, 50)
    assert np.allclose(f.density(m) * f.speed(m) * f.area(m), f.density(1.) * f.speed(1.))


def test_oblique_shock():
    wave = f.wave_angle(2.0, 10)
    assert wave == pytest.approx(39.31, abs=.01) and f.wedge_angle(2.0, wave) == pytest.approx(10)
    assert f.wave_angle(2.0, 10, strong=True) > 80
    limit, at = f.strongest_turn(2.0)
    assert limit == pytest.approx(22.97, abs=.01) and f.wedge_angle(2.0, at + 1) < limit > f.wedge_angle(2.0, at - 1)
    assert f.wave_angle(2.0, 23) is None and f.wave_angle(2.0, -1) is None
    assert f.wave_angle(2.0, 0) == pytest.approx(30, abs=1e-6)                   # no wedge: only a sound wave


def test_supersonic_quantities_refuse_slow_flow():
    for fn in (f.mach_angle, f.turning_angle, f.shock_mach, f.shock_pressure):
        with pytest.raises(ValueError):
            fn(0.8)


def test_reading_and_printing_numbers():
    assert scan.digits(".5O67") == "5067" and scan.digits("0. 53452") == "53452" and scan.digits("\ufffd l25") == "125"
    assert scan.printed("pressure", 2.16) == "9956" and scan.printed("pressure", 2.15) == "1011"      # four figures below 0.1
    assert scan.printed("shock_pressure", 2.96) == "1006" and scan.printed("area", 0.0) == ""
    assert scan.printed("shock_temperature", 2.0) == "1688"                      # exactly 1.6875, rounded up
