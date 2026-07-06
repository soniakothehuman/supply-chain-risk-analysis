import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent
nodes = pd.read_csv(ROOT / "supply_nodes.csv")
edges = pd.read_csv(ROOT / "supply_edges.csv")

node = nodes.set_index("node_id").to_dict("index")
products = nodes[nodes["layer"] == "product"].set_index("node_id")
raws = nodes[nodes["layer"] == "raw_material"].copy()

supplies = edges[edges["rel"] == "SUPPLIES"].copy()
composes = edges[edges["rel"] == "COMPOSES"].copy()

raw_to_intermediates = supplies.groupby("source")["target"].apply(list).to_dict()
intermediate_to_products = composes.groupby("source")["target"].apply(list).to_dict()
compose_attr = {
    (r["source"], r["target"]): r.to_dict()
    for _, r in composes.iterrows()
}


def norm(series):
    series = series.astype(float)
    lo, hi = series.min(), series.max()
    if hi == lo:
        return series * 0
    return (series - lo) / (hi - lo)


rows = []
for _, raw in raws.iterrows():
    raw_id = raw["node_id"]
    supply_edges = supplies[supplies["source"] == raw_id]
    intermediates = raw_to_intermediates.get(raw_id, [])

    hard_products = set()
    potential_products = set()
    non_sub_edges = 0
    compose_edges = 0
    criticalities = []
    quantities = []

    for _, s in supply_edges.iterrows():
        criticalities.append(float(s["criticality"]))
        quantities.append(float(s["quantity_per_unit"]))
        im = s["target"]
        for pd_id in intermediate_to_products.get(im, []):
            attr = compose_attr[(im, pd_id)]
            compose_edges += 1
            potential_products.add(pd_id)
            if int(attr.get("substitutable", 0)) == 0:
                hard_products.add(pd_id)
                non_sub_edges += 1

    hard_revenue = float(products.loc[list(hard_products), "revenue_share"].sum()) if hard_products else 0.0
    potential_revenue = float(products.loc[list(potential_products), "revenue_share"].sum()) if potential_products else 0.0
    non_sub_ratio = non_sub_edges / compose_edges if compose_edges else 0.0

    rows.append(
        {
            "node_id": raw_id,
            "name": raw["name"],
            "country": raw["country"],
            "supplier_count": int(raw["supplier_count"]),
            "lead_time": float(raw["lead_time"]),
            "single_source": int(raw["single_source"]),
            "out_intermediates": len(set(intermediates)),
            "hard_products": len(hard_products),
            "hard_product_names": ", ".join(products.loc[list(hard_products), "name"].sort_values()) if hard_products else "",
            "hard_revenue_share": hard_revenue,
            "potential_products": len(potential_products),
            "potential_revenue_share": potential_revenue,
            "avg_criticality": sum(criticalities) / len(criticalities) if criticalities else 0.0,
            "avg_quantity": sum(quantities) / len(quantities) if quantities else 0.0,
            "non_sub_ratio": non_sub_ratio,
        }
    )

result = pd.DataFrame(rows)
result["risk_score"] = (
    0.35 * norm(result["hard_revenue_share"])
    + 0.20 * norm(result["hard_products"])
    + 0.15 * result["single_source"]
    + 0.10 * norm(result["lead_time"])
    + 0.10 * norm(result["avg_criticality"])
    + 0.10 * result["non_sub_ratio"]
) * 100
result = result.sort_values("risk_score", ascending=False)

payload = {
    "top10": result.head(10).round(4).to_dict("records"),
    "summary": {
        "node_count": int(len(nodes)),
        "edge_count": int(len(edges)),
        "raw_material_count": int(len(raws)),
        "product_count": int(len(products)),
        "total_revenue": float(products["revenue_share"].sum()),
    },
}
print(json.dumps(payload, ensure_ascii=False, indent=2))
