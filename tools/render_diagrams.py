from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent


def write_banner_svg(metrics: dict) -> None:
    s = metrics["scope"]
    p = metrics["phantom_shock"]
    ms = metrics["method_sensitivity"]
    q = metrics["quality"]
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 300" role="img"
     aria-label="Cost Allocation Waterfall Auditor Banner">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFF7D6"/>
      <stop offset="52%" stop-color="#FCE7F0"/>
      <stop offset="100%" stop-color="#F7D6E4"/>
    </linearGradient>
    <linearGradient id="accent" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#9D3C66"/>
      <stop offset="100%" stop-color="#C97B4B"/>
    </linearGradient>
  </defs>
  <rect width="1200" height="300" rx="20" fill="url(#bg)"/>
  <circle cx="1070" cy="70" r="140" fill="#FFFFFF" fill-opacity="0.35"/>
  <circle cx="150" cy="260" r="110" fill="#FDE68A" fill-opacity="0.28"/>
  <rect x="44" y="34" width="1112" height="232" rx="16" fill="#FFFFFF" fill-opacity="0.72"
        stroke="#E7C2D1" stroke-width="1.5"/>
  <rect x="76" y="66" width="126" height="28" rx="14" fill="#F8E1EA"/>
  <text x="139" y="85" text-anchor="middle" font-family="Georgia, serif" font-size="12"
        font-weight="700" fill="#7D294E" letter-spacing="1.2">FP&amp;A AUDIT</text>
  <text x="76" y="142" font-family="Georgia, serif" font-size="40" font-weight="700"
        fill="#2E1A24">Cost Allocation Waterfall Auditor</text>
  <text x="76" y="176" font-family="Helvetica, Arial, sans-serif" font-size="18"
        fill="#5C3D4C">Direct, Step-Down &amp; Reciprocal Solver | Phantom Margin Shock &amp; Essbase Contract Gate</text>
  <rect x="76" y="196" width="220" height="3" rx="2" fill="url(#accent)"/>

  <g font-family="Helvetica, Arial, sans-serif">
    <rect x="76" y="214" width="242" height="36" rx="8" fill="#FFFBF2" stroke="#EAD4B4"/>
    <text x="90" y="237" font-size="13" font-weight="700" fill="#3B2330">Shared Pools: ${s['total_shared_cost_usd']:,.2f}</text>

    <rect x="334" y="214" width="256" height="36" rx="8" fill="#FFF4F8" stroke="#EBC3D4"/>
    <text x="348" y="237" font-size="13" font-weight="700" fill="#7D294E">Phantom Erosion: ${p['total_phantom_shock_abs_usd']:,.2f}</text>

    <rect x="606" y="214" width="244" height="36" rx="8" fill="#FFFBF2" stroke="#EAD4B4"/>
    <text x="620" y="237" font-size="13" font-weight="700" fill="#3B2330">Method Sign Flips: {ms['sign_flip_ratio']} BUs</text>

    <rect x="866" y="214" width="258" height="36" rx="8" fill="#FFF4F8" stroke="#EBC3D4"/>
    <text x="880" y="237" font-size="13" font-weight="700" fill="#7D294E">{q['tests_passed']} Tests | {q['line_coverage_pct']:.2f}% Coverage</text>
  </g>
</svg>
'''
    (ROOT / "docs" / "banner.svg").write_text(svg, encoding="utf-8")


def write_architecture_svg() -> None:
    svg = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 420" role="img"
     aria-label="Cost Allocation Waterfall Auditor Architecture">
  <rect width="1120" height="420" rx="16" fill="#FFFDF9" stroke="#E9D4DF" stroke-width="1.5"/>
  <text x="40" y="46" font-family="Georgia, serif" font-size="24" font-weight="700"
        fill="#2E1A24">Architecture: Offline Essbase Contract to Reciprocal Margin Gate</text>
  <text x="40" y="70" font-family="Helvetica, Arial, sans-serif" font-size="14"
        fill="#6A4A59">Deterministic linear conservation, peer-denominator isolation, and SQL parity</text>

  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7"
            orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#8D3B5E"/>
    </marker>
  </defs>

  <g font-family="Helvetica, Arial, sans-serif">
    <rect x="40" y="106" width="220" height="82" rx="12" fill="#FFF7DF" stroke="#DFC387" stroke-width="1.5"/>
    <text x="58" y="134" font-size="14" font-weight="700" fill="#3B2330">Essbase Calc Contract</text>
    <text x="58" y="154" font-size="12" fill="#5E4638">essbase/allocation_rules.csc</text>
    <text x="58" y="172" font-size="11" fill="#7A5E4B">3 shared-pool rules parsed offline</text>

    <rect x="40" y="206" width="220" height="82" rx="12" fill="#FCEBF2" stroke="#DFAEC2" stroke-width="1.5"/>
    <text x="58" y="234" font-size="14" font-weight="700" fill="#3B2330">SQLite Ledger &amp; Views</text>
    <text x="58" y="254" font-size="12" fill="#633D4E">sql/schema.sql + views</text>
    <text x="58" y="272" font-size="11" fill="#7C5165">Q1/Q2 BUs, drivers &amp; $8.4M pools</text>

    <rect x="40" y="306" width="220" height="78" rx="12" fill="#FFF7DF" stroke="#DFC387" stroke-width="1.5"/>
    <text x="58" y="334" font-size="14" font-weight="700" fill="#3B2330">Audit Policy Gate</text>
    <text x="58" y="354" font-size="12" fill="#5E4638">config/policy.json</text>
    <text x="58" y="370" font-size="11" fill="#7A5E4B">Drift, sign-flip &amp; shock limits</text>

    <rect x="330" y="126" width="270" height="236" rx="14" fill="#FFFFFF" stroke="#B65B82" stroke-width="2"/>
    <rect x="330" y="126" width="270" height="40" rx="14" fill="#9D3C66"/>
    <text x="465" y="152" text-anchor="middle" font-size="14" font-weight="700" fill="#FFFFFF">Allocation Engine (engine.py)</text>
    <text x="350" y="196" font-size="13" font-weight="700" fill="#2E1A24">1. Direct Allocation</text>
    <text x="350" y="214" font-size="11" fill="#5C3D4C">Ignores inter-pool service loops</text>
    <text x="350" y="246" font-size="13" font-weight="700" fill="#2E1A24">2. Step-Down (6 Permutations)</text>
    <text x="350" y="264" font-size="11" fill="#5C3D4C">Exposes $407,497 order spread</text>
    <text x="350" y="296" font-size="13" font-weight="700" fill="#2E1A24">3. Reciprocal Solver (I - A)x = b</text>
    <text x="350" y="314" font-size="11" fill="#5C3D4C">Exact Gaussian elimination</text>
    <text x="350" y="344" font-size="11" font-weight="700" fill="#8D3B5E">Conservation drift &lt;= $0.01</text>

    <rect x="670" y="126" width="210" height="106" rx="12" fill="#FCEBF2" stroke="#DFAEC2" stroke-width="1.5"/>
    <text x="688" y="156" font-size="14" font-weight="700" fill="#3B2330">Method Sign-Flip Audit</text>
    <text x="688" y="178" font-size="12" fill="#633D4E">Detects BUs crossing $0</text>
    <text x="688" y="198" font-size="12" fill="#633D4E">across Direct / Step / Recip</text>
    <text x="688" y="218" font-size="12" font-weight="700" fill="#8D3B5E">2/5 BUs flip profitability</text>

    <rect x="670" y="256" width="210" height="106" rx="12" fill="#FFF7DF" stroke="#DFC387" stroke-width="1.5"/>
    <text x="688" y="286" font-size="14" font-weight="700" fill="#3B2330">Phantom Shock Isolator</text>
    <text x="688" y="308" font-size="12" fill="#5E4638">Splits QoQ margin into</text>
    <text x="688" y="328" font-size="12" fill="#5E4638">Own Chg vs Peer Shock</text>
    <text x="688" y="348" font-size="12" font-weight="700" fill="#9A5B25">$253,611.31 peer erosion</text>

    <rect x="936" y="168" width="144" height="154" rx="12" fill="#3B2330"/>
    <text x="1008" y="202" text-anchor="middle" font-size="14" font-weight="700" fill="#FFF7DF">CLI Gate</text>
    <text x="1008" y="228" text-anchor="middle" font-size="12" fill="#F8D7E5">exit 2: fault</text>
    <text x="1008" y="248" text-anchor="middle" font-size="12" fill="#F8D7E5">exit 0: clean</text>
    <text x="1008" y="278" text-anchor="middle" font-size="11" fill="#FDE68A">JSON + Charts</text>
    <text x="1008" y="296" text-anchor="middle" font-size="11" fill="#FDE68A">Pages Explorer</text>
  </g>

  <line x1="260" y1="147" x2="328" y2="185" stroke="#8D3B5E" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="260" y1="247" x2="328" y2="247" stroke="#8D3B5E" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="260" y1="345" x2="328" y2="305" stroke="#8D3B5E" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="600" y1="196" x2="668" y2="179" stroke="#8D3B5E" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="600" y1="292" x2="668" y2="309" stroke="#8D3B5E" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="880" y1="179" x2="934" y2="220" stroke="#8D3B5E" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="880" y1="309" x2="934" y2="270" stroke="#8D3B5E" stroke-width="2" marker-end="url(#arrow)"/>
</svg>
'''
    (ROOT / "docs" / "architecture.svg").write_text(svg, encoding="utf-8")


def plot_charts() -> None:
    charts_dir = ROOT / "docs" / "charts"
    charts_dir.mkdir(parents=True, exist_ok=True)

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

    # Chart 1: Method Sensitivity (Direct vs Reciprocal vs Step-Down Min/Max)
    bus = [r["bu_code"].replace("BU-", "") for r in exp02["business_units"]]
    direct = [r["direct_post_margin_usd"] / 1000.0 for r in exp02["business_units"]]
    recip = [r["reciprocal_post_margin_usd"] / 1000.0 for r in exp02["business_units"]]
    sd_min = [r["step_down_min_margin_usd"] / 1000.0 for r in exp02["business_units"]]
    sd_max = [r["step_down_max_margin_usd"] / 1000.0 for r in exp02["business_units"]]

    fig, ax = plt.subplots(figsize=(10, 5.2), dpi=160)
    fig.patch.set_facecolor("#FFFDF9")
    ax.set_facecolor("#FFFDF9")
    x = np.arange(len(bus))
    w = 0.28

    ax.bar(x - w, direct, width=w, color="#E7A5BF", edgecolor="#9D3C66", label="Direct Method")
    ax.bar(x, recip, width=w, color="#9D3C66", edgecolor="#5E1D3B", label="Reciprocal (Exact)")
    ax.vlines(x + w, sd_min, sd_max, color="#C97B4B", linewidth=4.5, label="Step-Down 6-Order Range")
    ax.scatter(x + w, sd_min, color="#8A4B23", s=36, zorder=4)
    ax.scatter(x + w, sd_max, color="#8A4B23", s=36, zorder=4)
    ax.axhline(0, color="#3B2330", linewidth=1.2, linestyle="--")

    for i, r in enumerate(exp02["business_units"]):
        if r["profitability_sign_flipped"]:
            y_top = max(direct[i], recip[i], sd_max[i]) + 90
            ax.annotate(
                "SIGN FLIP",
                xy=(i, y_top),
                ha="center",
                fontsize=8.5,
                fontweight="bold",
                color="#9D3C66",
                bbox={"boxstyle": "round,pad=0.25", "fc": "#FCE7F0", "ec": "#9D3C66"},
            )

    ax.set_xticks(x)
    ax.set_xticklabels(bus, fontsize=9.5, color="#2E1A24", fontweight="bold")
    ax.set_ylabel("Q2 Post-Allocation Margin ($ Thousands)", fontsize=10, color="#2E1A24")
    ax.set_title(
        "Q2 Post-Allocation Margin by Method (Max Spread: $407,497 | 2/5 BUs Flip Sign)",
        fontsize=12,
        fontweight="bold",
        color="#2E1A24",
        pad=14,
    )
    ax.grid(axis="y", linestyle=":", alpha=0.5, color="#C9B3BF")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=True, facecolor="#FFFBF2", edgecolor="#E7D4C0")
    fig.tight_layout()
    fig.savefig(charts_dir / "method_sensitivity.png", dpi=160)
    plt.close(fig)

    # Chart 2: Phantom Margin Shock Decomposition (Own Operating Change vs Peer Denominator Shock)
    s_rows = exp01["shocks"]
    s_bus = [r["bu_code"].replace("BU-", "") for r in s_rows]
    own_chg = [r["own_operating_change_usd"] / 1000.0 for r in s_rows]
    peer_shock = [r["external_denominator_shock_usd"] / 1000.0 for r in s_rows]

    fig, ax = plt.subplots(figsize=(10, 5.2), dpi=160)
    fig.patch.set_facecolor("#FFFDF9")
    ax.set_facecolor("#FFFDF9")
    x = np.arange(len(s_bus))
    w = 0.34

    ax.bar(
        x - w / 2,
        own_chg,
        width=w,
        color="#E6C27A",
        edgecolor="#9A6B1F",
        label="Own Operating Change",
    )
    ax.bar(
        x + w / 2,
        peer_shock,
        width=w,
        color="#B24A75",
        edgecolor="#6B1E3E",
        label="Peer Denominator Shock",
    )
    ax.axhline(0, color="#3B2330", linewidth=1.2)

    for i, val in enumerate(peer_shock):
        offset = 18 if val >= 0 else -28
        ax.text(
            i + w / 2,
            val + offset,
            f"${val:+.1f}k",
            ha="center",
            fontsize=8.5,
            fontweight="bold",
            color="#6B1E3E",
        )

    ax.set_xticks(x)
    ax.set_xticklabels(s_bus, fontsize=9.5, color="#2E1A24", fontweight="bold")
    ax.set_ylabel("QoQ Post-Allocation Margin Impact ($ Thousands)", fontsize=10, color="#2E1A24")
    ax.set_title(
        "Phantom Margin Shock Decomposition (Q2 vs Q1: $253,611.31 Erosion on Unchanged BUs)",
        fontsize=12,
        fontweight="bold",
        color="#2E1A24",
        pad=14,
    )
    ax.grid(axis="y", linestyle=":", alpha=0.5, color="#C9B3BF")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=True, facecolor="#FFFBF2", edgecolor="#E7D4C0")
    fig.tight_layout()
    fig.savefig(charts_dir / "phantom_margin_shock.png", dpi=160)
    plt.close(fig)


def build_social_preview(metrics: dict) -> None:
    assets_dir = ROOT / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    wp_path = ROOT / "docs" / "bg-blush-buttercream.jpg"
    bg = Image.open(wp_path).convert("RGB").resize((1280, 640), Image.Resampling.LANCZOS)

    overlay = Image.new("RGBA", (1280, 640), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    draw.rounded_rectangle(
        (72, 72, 1208, 568),
        radius=28,
        fill=(255, 252, 248, 224),
        outline=(225, 185, 202, 255),
        width=3,
    )

    try:
        font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 48)
        font_sub = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 23)
        font_pill = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 19)
        font_tag = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
    except OSError:
        font_title = font_sub = font_pill = font_tag = ImageFont.load_default()

    draw.rounded_rectangle((120, 118, 365, 158), radius=20, fill=(248, 225, 234, 255))
    draw.text((146, 129), "FP&A ALLOCATION AUDIT", fill=(125, 41, 78, 255), font=font_tag)

    draw.text(
        (120, 186),
        "Cost Allocation Waterfall Auditor",
        fill=(46, 26, 36, 255),
        font=font_title,
    )
    draw.text(
        (120, 262),
        "Direct, Step-Down & Reciprocal Solver with Phantom Margin Shock Gate",
        fill=(92, 61, 76, 255),
        font=font_sub,
    )

    s = metrics["scope"]
    p = metrics["phantom_shock"]
    ms = metrics["method_sensitivity"]
    q = metrics["quality"]
    cards = [
        ("SHARED POOLS", f"${s['total_shared_cost_usd']:,.0f}"),
        ("PHANTOM EROSION", f"${p['total_phantom_shock_abs_usd']:,.2f}"),
        ("METHOD SIGN FLIPS", f"{ms['sign_flip_ratio']} BUs"),
        ("VERIFIED SUITE", f"{q['tests_passed']} Tests | {q['line_coverage_pct']:.2f}%"),
    ]
    cx = 120
    for label, val in cards:
        draw.rounded_rectangle(
            (cx, 354, cx + 242, 488),
            radius=16,
            fill=(255, 248, 240, 240),
            outline=(232, 198, 210, 255),
            width=2,
        )
        draw.text((cx + 20, 380), label, fill=(138, 75, 98, 255), font=font_tag)
        draw.text((cx + 20, 422), val, fill=(46, 26, 36, 255), font=font_pill)
        cx += 264

    composed = Image.alpha_composite(bg.convert("RGBA"), overlay).convert("RGB")
    composed = composed.filter(ImageFilter.SHARPEN)
    composed.save(assets_dir / "social-preview.png", format="PNG", optimize=True)


def main() -> int:
    metrics = json.loads((ROOT / "docs" / "metrics.json").read_text(encoding="utf-8"))
    write_banner_svg(metrics)
    write_architecture_svg()
    plot_charts()
    build_social_preview(metrics)
    print("Rendered banner.svg, architecture.svg, 2 charts, and social-preview.png.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
