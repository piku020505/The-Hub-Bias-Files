"""Build docs/previous.html from page/template.html, docs/shipments.json and data/df_temporal_analysis.csv."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    ships = json.loads((ROOT / "docs/shipments.json").read_text())
    with open(ROOT / "data/df_temporal_analysis.csv") as f:
        quarters = [{k: (float(v) if k not in ("Quarter", "Bias_Strength") else v) for k, v in r.items()}
                    for r in csv.DictReader(f)]
    data = {"ships": ships, "quarters": quarters}
    html = (ROOT / "page/template.html").read_text().replace("__DATA__", json.dumps(data, separators=(",", ":")))
    (ROOT / "docs/previous.html").write_text(html)
    print("wrote docs/previous.html", len(html))


if __name__ == "__main__":
    main()
