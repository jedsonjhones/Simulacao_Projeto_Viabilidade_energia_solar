# -*- coding: utf-8 -*-
import pandas as pd
from datetime import datetime
def make_markdown(summary_csv: str, out_md: str = "outputs/report.md"):
    df = pd.read_csv(summary_csv).sort_values("specific_yield_kwh_per_kwp", ascending=False); top=df.head(10)
    lines = []
    lines.append("# Estudo de Viabilidade FV — Capitais do Brasil\n")
    lines.append(f"_Relatório gerado em {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}_\n")
    lines.append("## Top 10 por Specific Yield (kWh/kWp)\n")
    lines.append("| Cidade | Yield (kWh/kWp) | LCOE (R$/kWh) | Payback (anos) | Inversor (Paco W) | CO2 ano 1 (t) |")
    lines.append("|---|---:|---:|---:|---|---:|")
    for _, r in top.iterrows():
        lines.append(f"| {r['city']} | {r['specific_yield_kwh_per_kwp']:.1f} | {r['lcoe_r_per_kwh']:.2f} | {r['simple_payback_years']:.1f} | {r.get('inverter_name','')} ({int(r.get('inverter_paco_w',0))}) | {r.get('co2_avoided_year1_kg',0)/1000.0:.2f} |")
    lines.append("\n## Figuras")
    for img in ["chart_top5_yield.png","chart_lcoe_ranking.png","chart_payback_by_region.png","chart_co2_top10.png"]:
        lines.append(f"![{img}]({img})")
    with open(out_md,"w",encoding="utf-8") as f: f.write("\n".join(lines)); return out_md

def make_html(summary_csv: str, out_html: str = "outputs/report.html"):
    df = pd.read_csv(summary_csv).sort_values("specific_yield_kwh_per_kwp", ascending=False); top=df.head(10)
    rows = []
    for _, r in top.iterrows():
        rows.append(f"<tr><td>{r['city']}</td><td>{r['specific_yield_kwh_per_kwp']:.1f}</td><td>{r['lcoe_r_per_kwh']:.2f}</td><td>{r['simple_payback_years']:.1f}</td><td>{r.get('inverter_name','')} ({int(r.get('inverter_paco_w',0))})</td><td>{r.get('co2_avoided_year1_kg',0)/1000.0:.2f}</td></tr>")
    rows_html = "".join(rows)
    html = """<!doctype html>
<html>
<head>
  <meta charset='utf-8'>
  <title>Relatório FV</title>
  <style>
    body { font-family: Arial, Helvetica, sans-serif; margin: 24px; }
    table { border-collapse: collapse; width: 100%%; }
    th, td { border: 1px solid #ccc; padding: 6px; }
    th { background: #f2f2f2; }
  </style>
</head>
<body>
  <h1>Estudo de Viabilidade FV — Capitais do Brasil</h1>
  <p><i>Relatório gerado em %s</i></p>
  <h2>Top 10 por Specific Yield (kWh/kWp)</h2>
  <table>
    <tr><th>Cidade</th><th>Yield (kWh/kWp)</th><th>LCOE (R$/kWh)</th><th>Payback (anos)</th><th>Inversor (Paco W)</th><th>CO2 ano 1 (t)</th></tr>
    %s
  </table>
  <h2>Figuras</h2>
  <p><img src='chart_top5_yield.png' style='max-width:100%%'></p>
  <p><img src='chart_lcoe_ranking.png' style='max-width:100%%'></p>
  <p><img src='chart_payback_by_region.png' style='max-width:100%%'></p>
  <p><img src='chart_co2_top10.png' style='max-width:100%%'></p>
</body>
</html>""" % (datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC'), rows_html)
    with open(out_html,"w",encoding="utf-8") as f:
        f.write(html)
    return out_html
