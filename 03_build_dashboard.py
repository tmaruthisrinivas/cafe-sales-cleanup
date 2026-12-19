"""Embed dashboard_data.json into a single-file HTML dashboard (Chart.js from CDN)."""
import json

data = json.load(open("dashboard_data.json"))

html = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cafe Sales Dashboard (Demo, synthetic data)</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<style>
  :root{--bg:#f7f6f2;--card:#fff;--ink:#1c1d1f;--mute:#62656b;--line:#e3e0d6;--a:#1f4e5f;--b:#d99000;--c:#2b6e52}
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,Segoe UI,Roboto,sans-serif}
  .wrap{max-width:1100px;margin:0 auto;padding:28px 20px 48px}
  h1{font-size:1.7rem;margin:0 0 4px}
  .sub{color:var(--mute);margin:0 0 22px;font-size:.95rem}
  .kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;margin-bottom:18px}
  .kpi,.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:16px}
  .kpi .l{font-size:.78rem;text-transform:uppercase;letter-spacing:.06em;color:var(--mute)}
  .kpi .v{font-size:1.7rem;font-weight:650;margin-top:4px;font-variant-numeric:tabular-nums}
  .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(460px,100%),1fr));gap:12px}
  .card h2{font-size:1rem;margin:0 0 10px}
  .card canvas{max-height:300px}
  table{width:100%;border-collapse:collapse;font-size:.9rem}
  td,th{padding:6px 4px;border-bottom:1px solid var(--line);text-align:left}
  td:last-child,th:last-child{text-align:right;font-variant-numeric:tabular-nums}
  .note{color:var(--mute);font-size:.82rem;margin-top:18px}
</style></head><body><div class="wrap">
<h1>Aurora Cafe: Sales Dashboard</h1>
<p class="sub">Jun 1 - Nov 30, 2026 &middot; built from a messy export, cleaned automatically &middot; <b>synthetic demo data</b></p>
<div class="kpis" id="kpis"></div>
<div class="grid">
  <div class="card"><h2>Net revenue by month (EUR)</h2><canvas id="m"></canvas></div>
  <div class="card"><h2>Revenue by product (EUR)</h2><canvas id="p"></canvas></div>
  <div class="card"><h2>Revenue by channel (EUR)</h2><canvas id="c"></canvas></div>
  <div class="card"><h2>Revenue by weekday (EUR)</h2><canvas id="w"></canvas></div>
  <div class="card" style="grid-column:1/-1"><h2>What the cleaning script fixed</h2><table id="log"></table></div>
</div>
<p class="note">All figures come from a fictional dataset generated for this portfolio demo. Refunds are rows with negative quantity and reduce net revenue. Rows with a missing quantity are excluded from revenue and counted in the log above.</p>
</div>
<script>
const D = __DATA__;
const eur = n => new Intl.NumberFormat('en-FI',{style:'currency',currency:'EUR',maximumFractionDigits:0}).format(n);
const eur2 = n => new Intl.NumberFormat('en-FI',{style:'currency',currency:'EUR'}).format(n);
const k = D.kpi;
document.getElementById('kpis').innerHTML = [
  ['Net revenue', eur(k.net_revenue)], ['Gross sales', eur(k.gross_sales)],
  ['Refunds', eur(k.refunds)], ['Orders', k.orders.toLocaleString('en-FI')],
  ['Avg. order value', eur2(k.avg_order_value)], ['Top product', k.top_product]
].map(([l,v]) => `<div class="kpi"><div class="l">${l}</div><div class="v">${v}</div></div>`).join('');
const base = {plugins:{legend:{display:false}}, scales:{y:{ticks:{callback:v=>eur(v)}}}};
new Chart(m,{type:'bar',data:{labels:D.monthly.map(r=>r.month),datasets:[{data:D.monthly.map(r=>r.net_revenue),backgroundColor:'#1f4e5f'}]},options:base});
new Chart(p,{type:'bar',data:{labels:D.product.map(r=>r.product),datasets:[{data:D.product.map(r=>r.revenue),backgroundColor:'#d99000'}]},options:{...base,indexAxis:'y',scales:{x:{ticks:{callback:v=>eur(v)}}}}});
new Chart(c,{type:'bar',data:{labels:D.channel.map(r=>r.channel),datasets:[{data:D.channel.map(r=>r.net_revenue),backgroundColor:'#2b6e52'}]},options:base});
new Chart(w,{type:'bar',data:{labels:D.weekday.map(r=>r.weekday),datasets:[{data:D.weekday.map(r=>r.net_revenue),backgroundColor:'#1f4e5f'}]},options:base});
document.getElementById('log').innerHTML = '<tr><th>Cleaning step</th><th>Count</th></tr>' +
  D.log.map(r=>`<tr><td>${r.step}</td><td>${r.count.toLocaleString('en-FI')}</td></tr>`).join('');
</script></body></html>
"""
open("cafe_sales_dashboard.html", "w").write(html.replace("__DATA__", json.dumps(data)))
print("dashboard written")
