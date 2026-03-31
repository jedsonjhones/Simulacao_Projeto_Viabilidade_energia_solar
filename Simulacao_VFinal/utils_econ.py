# -*- coding: utf-8 -*-
import numpy as np
def compute_econ(annual_energy_kwh, dc_capacity_kw, capex_per_kw, tariff_r_per_kwh, annual_degradation, discount_rate, project_years, fixed_opex_per_kw_per_year, variable_opex_per_mwh, self_consumption_share=1.0):
    capex = capex_per_kw * dc_capacity_kw
    years = np.arange(1, project_years + 1)
    energy = annual_energy_kwh * (1.0 - annual_degradation) ** (years - 1)
    revenue = energy * tariff_r_per_kwh * self_consumption_share
    opex = (fixed_opex_per_kw_per_year * dc_capacity_kw) + (variable_opex_per_mwh * (energy / 1000.0))
    cashflow = revenue - opex
    disc = (1.0 / (1.0 + discount_rate)) ** years
    npv_oper = float(np.sum(cashflow * disc))
    npv_total = -capex + npv_oper
    disc_energy = float(np.sum(energy * disc))
    lcoe = (capex + float(np.sum(opex * disc))) / disc_energy
    cum = -capex; pay=None
    for y, cf in enumerate(cashflow, start=1):
        cum += cf
        if cum >= 0: pay = y; break
    return dict(lcoe=lcoe, npv=npv_total, payback=pay)
