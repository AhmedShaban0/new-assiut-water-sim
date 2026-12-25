import os
from doc_styles import CSS, img_data_uri
from doc_part1 import build_front_matter, build_chapter_1, build_chapter_2, build_chapter_3, build_chapter_4
from doc_part2 import build_chapter_5, build_chapter_6, build_chapter_7, build_chapter_8_and_9

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRATCH_SHOTS = r"C:\Users\ahmed\.gemini\antigravity\brain\eb4a72e1-edaa-4a6c-8926-e928a1b69178\scratch\screenshots"
UNI_LOGO = r"C:\Users\ahmed\.gemini\antigravity\brain\eb4a72e1-edaa-4a6c-8926-e928a1b69178\.user_uploaded\media_1798058644440_93cef481.png"
BRAND_LOGO = os.path.join(ROOT, "web", "public", "images", "new-assiut-flow-light.png")

def main():
    uni_logo_uri = img_data_uri(UNI_LOGO)
    brand_logo_uri = img_data_uri(BRAND_LOGO)
    map_nile_uri = img_data_uri(os.path.join(ROOT, "maps", "network_with_nile.png"))
    map_city_uri = img_data_uri(os.path.join(ROOT, "maps", "network_city_detail.png"))

    fig_dir = os.path.join(ROOT, "simulation", "figures")
    figs = {
        "fig1": img_data_uri(os.path.join(fig_dir, "fig1_tanks_7days.png")),
        "fig2": img_data_uri(os.path.join(fig_dir, "fig2_warmup.png")),
        "fig3": img_data_uri(os.path.join(fig_dir, "fig3_hist_dmas_short.png")),
        "fig4": img_data_uri(os.path.join(fig_dir, "fig4_sensitivity.png")),
        "fig5": img_data_uri(os.path.join(fig_dir, "fig5_pressure_hours.png")),
        "fig6": img_data_uri(os.path.join(fig_dir, "fig6_mc_distributions.png")),
        "fig7": img_data_uri(os.path.join(fig_dir, "fig7_scenario_ci_comparison.png")),
        "fig_p5": img_data_uri(os.path.join(fig_dir, "fig_phase5_tanks_week.png")),
    }

    shots = {
        "landing": img_data_uri(os.path.join(SCRATCH_SHOTS, "landing.png")),
        "twin_3d": img_data_uri(os.path.join(SCRATCH_SHOTS, "twin_3d_map.png")),
        "analytics": img_data_uri(os.path.join(SCRATCH_SHOTS, "dashboard_overview.png")),
        "dashboard": img_data_uri(os.path.join(SCRATCH_SHOTS, "dashboard_workspace.png")),
        "break13": img_data_uri(os.path.join(SCRATCH_SHOTS, "dashboard_break13.png")),
    }

    missing = [k for k, v in {**figs, **shots, "uni_logo": uni_logo_uri, "brand_logo": brand_logo_uri, "map_nile": map_nile_uri, "map_city": map_city_uri}.items() if not v]
    if missing:
        raise RuntimeError(f"Missing required image assets: {missing}")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>New Assiut Water Digital Twin — Graduation Project Documentation</title>
  <style>{CSS}</style>
</head>
<body>
  {build_front_matter(uni_logo_uri, brand_logo_uri)}
  {build_chapter_1()}
  {build_chapter_2()}
  {build_chapter_3(map_nile_uri, map_city_uri)}
  {build_chapter_4()}
  {build_chapter_5(figs)}
  {build_chapter_6(shots)}
  {build_chapter_7()}
  {build_chapter_8_and_9()}
</body>
</html>
"""
    out_html = os.path.join(ROOT, "docs", "documentation_source.html")
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Wrote {out_html} ({len(html) / 1024 / 1024:.2f} MB)")

if __name__ == "__main__":
    main()
