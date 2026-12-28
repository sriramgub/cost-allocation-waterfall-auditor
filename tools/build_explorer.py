from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def build_css(wallpaper_rel: str) -> str:
    return f''':root {{
  --bg-scrim: rgba(255, 250, 242, 0.56);
  --surface: rgba(255, 252, 248, 0.78);
  --surface-strong: rgba(255, 253, 250, 0.90);
  --border: rgba(182, 114, 142, 0.24);
  --ink: #2E1A24;
  --muted: #614351;
  --accent: #9D3C66;
  --accent-soft: rgba(157, 60, 102, 0.11);
  --gold: #9A5B25;
  --shadow: 0 18px 46px rgba(74, 34, 52, 0.10);
}}

[data-theme="dark"] {{
  --bg-scrim: rgba(26, 15, 22, 0.78);
  --surface: rgba(42, 24, 35, 0.80);
  --surface-strong: rgba(52, 30, 44, 0.90);
  --border: rgba(244, 198, 218, 0.20);
  --ink: #FDF4F8;
  --muted: #DFC2CF;
  --accent: #F4A6C4;
  --accent-soft: rgba(244, 166, 196, 0.14);
  --gold: #F8D38A;
  --shadow: 0 22px 54px rgba(0, 0, 0, 0.42);
}}

* {{ box-sizing: border-box; }}

body {{
  margin: 0;
  min-height: 100vh;
  font-family: "Plus Jakarta Sans", -apple-system, BlinkMacSystemFont, sans-serif;
  color: var(--ink);
  background-image: linear-gradient(var(--bg-scrim), var(--bg-scrim)), url("{wallpaper_rel}");
  background-size: cover;
  background-position: center;
  background-attachment: fixed;
  line-height: 1.6;
}}

.wrap {{
  max-width: 1120px;
  margin: 0 auto;
  padding: 2.4rem 1.4rem 4rem;
}}

.glass {{
  background: var(--surface);
  backdrop-filter: blur(18px);
  -webkit-backdrop-filter: blur(18px);
  border: 1px solid var(--border);
  border-radius: 22px;
  box-shadow: var(--shadow);
}}

header.hero {{
  padding: 2.2rem 2.4rem;
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 1.2rem;
  align-items: flex-start;
}}

.eyebrow {{
  display: inline-block;
  padding: 0.28rem 0.78rem;
  border-radius: 999px;
  background: var(--accent-soft);
  color: var(--accent);
  font-size: 0.76rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}}

h1, h2, h3 {{
  font-family: "Cormorant Garamond", Georgia, serif;
  margin: 0.35rem 0 0.5rem;
  line-height: 1.12;
}}

h1 {{ font-size: clamp(2.1rem, 4vw, 3.1rem); font-weight: 700; }}
h2 {{ font-size: 1.85rem; font-weight: 700; }}
p.lead {{ margin: 0.4rem 0 0; color: var(--muted); max-width: 68ch; font-size: 1rem; }}

.theme-btn {{
  border: 1px solid var(--border);
  background: var(--surface-strong);
  color: var(--ink);
  border-radius: 999px;
  padding: 0.58rem 1.05rem;
  font-family: inherit;
  font-size: 0.85rem;
  font-weight: 600;
  cursor: pointer;
}}

.kpis {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
  gap: 1rem;
  margin-top: 1.35rem;
}}

.kpi {{
  padding: 1.25rem 1.35rem;
}}

.kpi-label {{
  font-size: 0.74rem;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--muted);
  font-weight: 700;
}}

.kpi-val {{
  font-family: "Cormorant Garamond", Georgia, serif;
  font-size: 2rem;
  font-weight: 700;
  color: var(--accent);
  margin-top: 0.25rem;
}}

.kpi-sub {{
  font-size: 0.82rem;
  color: var(--muted);
}}

nav.tabs {{
  display: flex;
  flex-wrap: wrap;
  gap: 0.6rem;
  margin: 1.5rem 0 1.2rem;
}}

nav.tabs button {{
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--ink);
  border-radius: 999px;
  padding: 0.55rem 1.15rem;
  font-family: inherit;
  font-size: 0.88rem;
  font-weight: 600;
  cursor: pointer;
}}

nav.tabs button.active {{
  background: var(--accent);
  color: #FFFFFF;
  border-color: transparent;
}}

[data-theme="dark"] nav.tabs button.active {{
  color: #24121C;
}}

section.panel {{
  display: none;
  padding: 1.8rem 2rem;
}}

section.panel.active {{
  display: block;
}}

table {{
  width: 100%;
  border-collapse: collapse;
  margin-top: 1rem;
  font-size: 0.92rem;
}}

th, td {{
  text-align: left;
  padding: 0.72rem 0.75rem;
  border-bottom: 1px solid var(--border);
}}

th {{
  font-size: 0.76rem;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--muted);
}}

.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
.flag {{
  display: inline-block;
  padding: 0.18rem 0.56rem;
  border-radius: 999px;
  font-size: 0.75rem;
  font-weight: 700;
  background: var(--accent-soft);
  color: var(--accent);
}}

img.viz {{
  width: 100%;
  border-radius: 14px;
  border: 1px solid var(--border);
  margin-top: 1rem;
}}

pre.code {{
  background: rgba(34, 18, 28, 0.92);
  color: #FDF4F8;
  padding: 1.1rem 1.25rem;
  border-radius: 14px;
  overflow-x: auto;
  font-size: 0.84rem;
  line-height: 1.5;
}}

footer {{
  margin-top: 2rem;
  text-align: center;
  font-size: 0.84rem;
  color: var(--muted);
}}
'''


def build_html(
    metrics: dict,
    exp01: dict,
    exp02: dict,
    essbase_text: str,
    asset_prefix: str,
) -> str:
    s = metrics["scope"]
    p = metrics["phantom_shock"]
    ms = metrics["method_sensitivity"]
    q = metrics["quality"]

    sign_flag = "<span class='flag'>Sign Flip</span>"
    unchanged_flag = "<span class='flag'>Unchanged BU</span>"
    flipped_flag = "<span class='flag'>Flipped</span>"

    method_rows = "\n".join(
        f"<tr><td><strong>{r['bu_code']}</strong></td>"
        f"<td class='num'>${r['pre_alloc_margin_usd']:,.2f}</td>"
        f"<td class='num'>${r['direct_post_margin_usd']:,.2f}</td>"
        f"<td class='num'>${r['reciprocal_post_margin_usd']:,.2f}</td>"
        f"<td class='num'>${r['all_methods_spread_usd']:,.2f}</td>"
        f"<td>{sign_flag if r['profitability_sign_flipped'] else 'Stable'}</td></tr>"
        for r in exp02["business_units"]
    )

    shock_rows = "\n".join(
        f"<tr><td><strong>{r['bu_code']}</strong></td>"
        f"<td class='num'>${r['q1_post_margin_usd']:,.2f}</td>"
        f"<td class='num'>${r['q2_post_margin_usd']:,.2f}</td>"
        f"<td class='num'>${r['own_operating_change_usd']:+,.2f}</td>"
        f"<td class='num'>${r['external_denominator_shock_usd']:+,.2f}</td>"
        f"<td>{unchanged_flag if r['own_inputs_unchanged'] else (flipped_flag if r['profitability_sign_flipped'] else 'Driver Shift')}</td></tr>"
        for r in exp01["shocks"]
    )

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Cost Allocation Waterfall Auditor | Evidence Explorer</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Plus+Jakarta+Sans:wght@400;600;700&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="styles.css" />
</head>
<body>
  <div class="wrap">
    <header class="hero glass">
      <div>
        <span class="eyebrow">FP&amp;A Cost Allocation Gate</span>
        <h1>Cost Allocation Waterfall Auditor</h1>
        <p class="lead">
          Audits Direct, Step-Down, and Reciprocal shared-service allocations across five
          banking business units, isolating peer denominator shocks and Essbase rule conservation.
        </p>
      </div>
      <button class="theme-btn" id="themeToggle" type="button">Switch to Dark Mode</button>
    </header>

    <div class="kpis">
      <div class="kpi glass">
        <div class="kpi-label">Shared Cost Pools</div>
        <div class="kpi-val">${s['total_shared_cost_usd']:,.2f}</div>
        <div class="kpi-sub">{s['shared_pool_count']} pools | drift &lt;= ${s['max_conservation_drift_usd']:.2f}</div>
      </div>
      <div class="kpi glass">
        <div class="kpi-label">Phantom Margin Erosion</div>
        <div class="kpi-val">${p['total_phantom_shock_abs_usd']:,.2f}</div>
        <div class="kpi-sub">Across {p['unchanged_bu_count']} operationally unchanged BUs</div>
      </div>
      <div class="kpi glass">
        <div class="kpi-label">Method Sign Flips</div>
        <div class="kpi-val">{ms['sign_flip_ratio']} BUs</div>
        <div class="kpi-sub">Max method spread: ${ms['max_method_spread_usd']:,.2f}</div>
      </div>
      <div class="kpi glass">
        <div class="kpi-label">Verified Test Suite</div>
        <div class="kpi-val">{q['tests_passed']} / {q['tests_total']}</div>
        <div class="kpi-sub">{q['line_coverage_pct']:.2f}% line coverage ({q['covered_lines']}/{q['total_lines']} lines)</div>
      </div>
    </div>

    <nav class="tabs" role="tablist">
      <button class="active" data-tab="methods" type="button">Method Sensitivity</button>
      <button data-tab="shocks" type="button">Phantom Margin Shocks</button>
      <button data-tab="contract" type="button">Essbase &amp; Architecture</button>
      <button data-tab="demo" type="button">CLI Demo</button>
    </nav>

    <section class="panel glass active" id="panel-methods">
      <h2>Direct vs. Step-Down vs. Reciprocal Allocation (Q2)</h2>
      <p>
        Every method conserves 100% of the ${s['total_shared_cost_usd']:,.2f} shared pool total,
        yet choice of allocation algorithm shifts BU post-allocation margin by up to
        <strong>${ms['max_method_spread_usd']:,.2f}</strong> and flips profitability signs on
        <strong>{ms['sign_flip_ratio']}</strong> business units.
      </p>
      <table>
        <thead>
          <tr>
            <th>Business Unit</th>
            <th class="num">Pre-Alloc Margin</th>
            <th class="num">Direct Post</th>
            <th class="num">Reciprocal Post</th>
            <th class="num">All-Method Spread</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>{method_rows}</tbody>
      </table>
      <img class="viz" src="{asset_prefix}charts/method_sensitivity.png" alt="Method sensitivity chart" />
    </section>

    <section class="panel glass" id="panel-shocks">
      <h2>Peer Denominator Shock Decomposition (Q2 vs. Q1)</h2>
      <p>
        When Retail Banking reduces headcount (420 to 260) and compute usage (320 to 240) while
        shared pools stay fixed, unchanged peers absorb <strong>${p['total_phantom_shock_abs_usd']:,.2f}</strong>
        in phantom cost increases. Treasury improves own margin by +$50,000.00 yet flips negative.
      </p>
      <table>
        <thead>
          <tr>
            <th>Business Unit</th>
            <th class="num">Q1 Margin</th>
            <th class="num">Q2 Margin</th>
            <th class="num">Own Operating Chg</th>
            <th class="num">Peer Shock</th>
            <th>Attribution</th>
          </tr>
        </thead>
        <tbody>{shock_rows}</tbody>
      </table>
      <img class="viz" src="{asset_prefix}charts/phantom_margin_shock.png" alt="Phantom margin shock chart" />
    </section>

    <section class="panel glass" id="panel-contract">
      <h2>Essbase Allocation Rule Contract &amp; System Architecture</h2>
      <p>
        Allocation pool definitions are parsed directly from the offline Oracle Hyperion Essbase
        calc contract (<code>essbase/allocation_rules.csc</code>) and cross-checked against SQLite
        summary views.
      </p>
      <pre class="code">{essbase_text}</pre>
      <img class="viz" src="{asset_prefix}architecture.svg" alt="System architecture diagram" />
    </section>

    <section class="panel glass" id="panel-demo">
      <h2>Deterministic CLI Gate Walkthrough</h2>
      <p>
        The CLI exits with code <code>2</code> whenever method sign flips or phantom shocks exceed
        policy limits, and code <code>0</code> when clean or explicitly overridden with
        <code>--allow-faults</code>.
      </p>
      <img class="viz" src="{asset_prefix}video/demo.gif" alt="CLI audit walkthrough" />
    </section>

    <footer>
      Built by Sriram Gubbala | Resolution floor on 5-BU sample: {s['resolution_floor_pct']:.2f}% (1/5)
    </footer>
  </div>

  <script>
    const toggle = document.getElementById("themeToggle");
    toggle.addEventListener("click", () => {{
      const isDark = document.documentElement.getAttribute("data-theme") === "dark";
      document.documentElement.setAttribute("data-theme", isDark ? "light" : "dark");
      toggle.textContent = isDark ? "Switch to Dark Mode" : "Switch to Light Mode";
    }});
    document.querySelectorAll("nav.tabs button").forEach((btn) => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll("nav.tabs button").forEach((b) => b.classList.remove("active"));
        document.querySelectorAll("section.panel").forEach((p) => p.classList.remove("active"));
        btn.classList.add("active");
        document.getElementById("panel-" + btn.dataset.tab).classList.add("active");
      }});
    }});
  </script>
</body>
</html>
'''


def main() -> int:
    metrics = json.loads((ROOT / "docs" / "metrics.json").read_text(encoding="utf-8"))
    exp01 = json.loads(
        (ROOT / "docs" / "experiments" / "exp01_phantom_margin_shock.json").read_text(
            encoding="utf-8"
        )
    )
    exp02 = json.loads(
        (ROOT / "docs" / "experiments" / "exp02_allocation_method_sign_flips.json").read_text(
            encoding="utf-8"
        )
    )
    essbase_text = (ROOT / "essbase" / "allocation_rules.csc").read_text(encoding="utf-8")

    # Root Pages files (wallpaper at docs/bg-blush-buttercream.jpg)
    (ROOT / "styles.css").write_text(
        build_css("docs/bg-blush-buttercream.jpg"), encoding="utf-8"
    )
    (ROOT / "index.html").write_text(
        build_html(metrics, exp01, exp02, essbase_text, asset_prefix="docs/"),
        encoding="utf-8",
    )

    # docs/ Pages files (wallpaper at bg-blush-buttercream.jpg)
    (ROOT / "docs" / "styles.css").write_text(
        build_css("bg-blush-buttercream.jpg"), encoding="utf-8"
    )
    (ROOT / "docs" / "index.html").write_text(
        build_html(metrics, exp01, exp02, essbase_text, asset_prefix=""),
        encoding="utf-8",
    )
    print("Built dual-published GitHub Pages explorer at / and docs/.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
