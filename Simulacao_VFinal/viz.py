# -*- coding: utf-8 -*-
import pandas as pd, matplotlib.pyplot as plt
from regions import regions
def charts(summary_csv: str, out_dir: str = "outputs"):
    df = pd.read_csv(summary_csv).sort_values("specific_yield_kwh_per_kwp", ascending=False)
    df["region"] = df["city"].map(regions)
    plt.figure(); plt.bar(df.head(5)["city"], df.head(5)["specific_yield_kwh_per_kwp"]); plt.xticks(rotation=30,ha="right"); plt.title("Top 5 — Specific Yield (kWh/kWp)"); plt.ylabel("kWh/kWp"); plt.tight_layout(); plt.savefig(f"{out_dir}/chart_top5_yield.png"); plt.close()
    lcoe_sorted = df.sort_values("lcoe_r_per_kwh", ascending=True).head(10)
    plt.figure(); plt.bar(lcoe_sorted["city"], lcoe_sorted["lcoe_r_per_kwh"]); plt.xticks(rotation=30,ha="right"); plt.title("Top 10 — Menor LCOE (R$/kWh)"); plt.ylabel("R$/kWh"); plt.tight_layout(); plt.savefig(f"{out_dir}/chart_lcoe_ranking.png"); plt.close()
    plt.figure(); df.boxplot(column="simple_payback_years", by="region"); plt.title("Payback por região"); plt.suptitle(""); plt.xlabel("Região"); plt.ylabel("Anos"); plt.tight_layout(); plt.savefig(f"{out_dir}/chart_payback_by_region.png"); plt.close()
    co2_top = df.sort_values("co2_avoided_year1_kg", ascending=False).head(10)
    plt.figure(); plt.bar(co2_top["city"], co2_top["co2_avoided_year1_kg"]/1000.0); plt.xticks(rotation=30,ha="right"); plt.title("Top 10 — CO2 evitado no ano 1 (t)"); plt.ylabel("t CO2"); plt.tight_layout(); plt.savefig(f"{out_dir}/chart_co2_top10.png"); plt.close()
