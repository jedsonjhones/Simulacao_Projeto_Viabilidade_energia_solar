# -*- coding: utf-8 -*-
import os, pandas as pd
from pvlib.iotools import get_nasa_power
from config import YEAR
CACHE_DIR="cache"
def _city_slug(city:str)->str:
    return (city.replace(" ","_").replace("ã","a").replace("á","a").replace("â","a").replace("ê","e").replace("é","e").replace("í","i").replace("ó","o").replace("ú","u").replace("ç","c").replace("õ","o"))
def fetch_nasa_power_hourly(lat: float, lon: float, year: int, city_name: str) -> pd.DataFrame:
    os.makedirs(CACHE_DIR, exist_ok=True); slug=_city_slug(city_name); cache=os.path.join(CACHE_DIR,f"nasa_{slug}_{year}.parquet")
    if os.path.exists(cache): return pd.read_parquet(cache)
    df, meta = get_nasa_power(latitude=lat, longitude=lon, start=f"{year}0101", end=f"{year}1231", parameters=['dni','dhi','ghi','temp_air','wind_speed'], community='re', map_variables=True)
    if df.index.tz is None: df.index = pd.to_datetime(df.index, utc=True)
    df=df.rename(columns={'ghi':'GHI','dni':'DNI','dhi':'DHI','temp_air':'T2M','wind_speed':'WS2M'}).sort_index()
    for c in ['GHI','DNI','DHI']:
        if c in df.columns and df[c].max() < 50: df[c]=df[c]*1000.0
    df.to_parquet(cache, index=True); return df
