# -*- coding: utf-8 -*-
import numpy as np
from typing import Dict, Optional
from config import PROJECT_LIFE_YEARS, DISCOUNT_RATE, ANNUAL_DEGRADATION, CAPEX_PER_KW, FIXED_OPEX_PER_KW_PER_YEAR, VARIABLE_OPEX_PER_MWH, RETAIL_TARIFF_R_PER_KWH, SELF_CONSUMPTION_SHARE, CO2_FACTOR_KG_PER_KWH
def lcoe_npv_payback(annual_energy_kwh: float, dc_capacity_kw: float, tariff_r_per_kwh: Optional[float]=None) -> Dict[str, float]:
    capex = CAPEX_PER_KW * dc_capacity_kw
    years = np.arange(1, PROJECT_LIFE_YEARS + 1)
    energy = annual_energy_kwh * (1.0 - ANNUAL_DEGRADATION) ** (years - 1)
    tariff = RETAIL_TARIFF_R_PER_KWH if tariff_r_per_kwh is None else float(tariff_r_per_kwh)
    revenue = energy * tariff * SELF_CONSUMPTION_SHARE
    opex = (FIXED_OPEX_PER_KW_PER_YEAR * dc_capacity_kw) + (VARIABLE_OPEX_PER_MWH * (energy / 1000.0))
    cashflow = revenue - opex
    disc = (1.0 / (1.0 + DISCOUNT_RATE)) ** years
    npv_oper = float(np.sum(cashflow * disc))
    npv_total = -capex + npv_oper
    disc_energy = float(np.sum(energy * disc))
    lcoe = (capex + float(np.sum(opex * disc))) / disc_energy
    cum = -capex; payback=None
    for y, cf in enumerate(cashflow, start=1):
        cum += cf
        if cum >= 0: payback = y; break
    co2_year1 = annual_energy_kwh * CO2_FACTOR_KG_PER_KWH * SELF_CONSUMPTION_SHARE
    co2_lifetime = float(np.sum(energy)) * CO2_FACTOR_KG_PER_KWH * SELF_CONSUMPTION_SHARE
    return {"capex_total_r": float(capex), "annual_energy_kwh_year1": float(annual_energy_kwh), "lcoe_r_per_kwh": float(lcoe), "npv_r": float(npv_total), "simple_payback_years": float(payback if payback is not None else float('nan')), "tariff_r_per_kwh_used": float(tariff), "co2_avoided_year1_kg": float(co2_year1), "co2_avoided_lifetime_kg": float(co2_lifetime)}
