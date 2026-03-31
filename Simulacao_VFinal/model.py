# -*- coding: utf-8 -*-
import numpy as np, pandas as pd, pvlib
from typing import Optional
from pvlib.location import Location
from pvlib.temperature import TEMPERATURE_MODEL_PARAMETERS as TMP
from config import DC_CAPACITY_KW, AZIMUTH_DEG, ALBEDO, MODULE_NAME, INVERTER_NAME, SOILING_LOSS, MISMATCH_LOSS, WIRING_LOSS, LIGHT_INDUCED_DEGRADATION, SHADING_LOSS, AVAILABILITY_LOSS, TEMP_MODEL, TARGET_AC_KW
def _get_sam_components():
    cec_mods = pvlib.pvsystem.retrieve_sam('CECMod'); cec_invs = pvlib.pvsystem.retrieve_sam('CECInverter')
    if MODULE_NAME not in cec_mods: raise ValueError(f"Module '{MODULE_NAME}' not in CECMod.")
    module = cec_mods[MODULE_NAME]
    def get_paco(inv):
        try: return float(inv.get('Paco', float('nan')))
        except: return float('nan')
    target = TARGET_AC_KW*1000.0
    inverter=None; name=None
    if hasattr(cec_invs,'columns') and INVERTER_NAME in cec_invs.columns:
        inv=cec_invs[INVERTER_NAME]; pac=get_paco(inv)
        if np.isfinite(pac) and pac>=0.6*target: inverter=inv; name=INVERTER_NAME
    if inverter is None:
        best=None; bestn=None; bestd=1e18
        for n in cec_invs.columns:
            inv=cec_invs[n]; pac=get_paco(inv)
            if not np.isfinite(pac): continue
            d=abs(pac-target)
            if d<bestd: best,bestn,bestd=inv,n,d
        inverter, name = best, bestn
    return module, inverter, name, float(inverter.get('Paco', float('nan')))
def _temp_params_and_mc_name():
    tm=TEMP_MODEL.lower()
    if tm=='sapm': return TMP['sapm']['open_rack_glass_polymer'], 'sapm', 'open_rack', 'glass_polymer'
    if tm=='pvsyst': return TMP['pvsyst']['freestanding'], 'pvsyst', 'open_rack', 'glass_polymer'
    if tm=='faiman': return TMP['faiman']['open_rack'], 'faiman', 'open_rack', 'glass_polymer'
    return TMP['sapm']['open_rack_glass_polymer'], 'sapm', 'open_rack', 'glass_polymer'
def simulate_point(lat, lon, tz, weather, city_name, override_tilt_deg: Optional[float]=None):
    site=Location(latitude=lat, longitude=lon, tz=tz, altitude=0)
    solpos=pvlib.solarposition.get_solarposition(weather.index, lat, lon)
    df=weather.copy(); tilt=float(abs(lat) if override_tilt_deg is None else override_tilt_deg)
    poa=pvlib.irradiance.get_total_irradiance(surface_tilt=tilt, surface_azimuth=AZIMUTH_DEG, dni=df['DNI'], ghi=df['GHI'], dhi=df['DHI'], solar_zenith=solpos['zenith'], solar_azimuth=solpos['azimuth'], albedo=ALBEDO)
    df['POA']=poa['poa_global']; temp_air=df.get('T2M', pd.Series(25.0, index=df.index)); wind=df.get('WS2M', pd.Series(1.0, index=df.index))
    temp_params, mc_temp_name, racking_model, module_type = _temp_params_and_mc_name()
    module, inverter, inverter_name, inverter_paco_w = _get_sam_components()
    pdc0=DC_CAPACITY_KW*1000.0
    print(f"[{city_name}] Inversor: {inverter_name} | Paco={inverter_paco_w:.0f} W | Tilt={tilt}°")
    system=pvlib.pvsystem.PVSystem(surface_tilt=tilt, surface_azimuth=AZIMUTH_DEG, module_parameters=module, inverter_parameters=inverter, albedo=ALBEDO, modules_per_string=max(1,int(round(pdc0 / max(module.get('Impo',8.0)*module.get('Vmpo',30.0),1)))), strings_per_inverter=1, temperature_model_parameters=temp_params, racking_model=racking_model, module_type=module_type)
    mc=pvlib.modelchain.ModelChain(system, site, aoi_model='physical', spectral_model='no_loss', temperature_model=mc_temp_name)
    weather_mc=pd.DataFrame({'dni':df['DNI'],'ghi':df['GHI'],'dhi':df['DHI'],'temp_air':temp_air,'wind_speed':wind}, index=df.index)
    mc.run_model(weather_mc); ac=mc.results.ac.fillna(0.0)
    loss_frac=1.0-((1-SOILING_LOSS)*(1-MISMATCH_LOSS)*(1-WIRING_LOSS)*(1-LIGHT_INDUCED_DEGRADATION)*(1-SHADING_LOSS)*(1-AVAILABILITY_LOSS))
    ac_net=ac*(1.0-loss_frac)
    out=pd.DataFrame({'poa_wm2':df['POA'],'tcell_c':temp_air,'p_ac_w':ac_net}, index=df.index)
    out.attrs.update({'tilt_deg':tilt,'inverter':inverter_name,'inverter_paco_w':inverter_paco_w})
    return out
