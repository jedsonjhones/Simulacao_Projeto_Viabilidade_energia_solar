# -*- coding: utf-8 -*-
import numpy as np
from model import simulate_point
def optimize_tilt(lat, lon, tz, weather, city_name, step_deg: float = 5.0):
    base = max(0, abs(lat)-15); grid = np.arange(base, abs(lat)+16, float(step_deg))
    best_tilt, best_energy = None, -1.0
    for tilt in grid:
        sim = simulate_point(lat, lon, tz, weather, f"{city_name} (tilt={tilt})", override_tilt_deg=float(tilt))
        e = sim['p_ac_w'].sum()/1000.0
        if e > best_energy: best_tilt, best_energy = float(tilt), float(e)
    return best_tilt, best_energy
