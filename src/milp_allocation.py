"""Alokasi stok bantuan ke kamp pengungsi dengan MILP (PuLP)."""
import math
from pathlib import Path
import pandas as pd
import pulp

ROOT = Path(__file__).resolve().parents[1]
ITEMS = ["rice_kg", "water_l", "medicine_kit"]
STOCK_COL = {"rice_kg": "stock_rice_kg", "water_l": "stock_water_l", "medicine_kit": "stock_medicine_kit"}


def haversine(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def load_data():
    depots = pd.read_csv(ROOT / "data/depot_inventory.csv")
    camps = pd.read_csv(ROOT / "data/refugee_camps.csv")
    camps["demand_rice_kg"] = (camps["population"] * 0.4).round(0)
    camps["demand_water_l"] = (camps["population"] * 2.5).round(0)
    camps["demand_medicine_kit"] = (camps["population"] / 500).round(0)
    return depots, camps


def distance_table(depots, camps):
    return {(d.depot, c.camp): haversine(d.lat, d.lon, c.lat, c.lon)
            for _, d in depots.iterrows() for _, c in camps.iterrows()}


def solve_allocation(unmet_penalty=1e6, cost_per_km_kg=0.002):
    depots, camps = load_data()
    dist = distance_table(depots, camps)
    prob = pulp.LpProblem("alokasi_bantuan", pulp.LpMinimize)
    x = {(d, c, i): pulp.LpVariable(f"x_{d}_{c}_{i}", lowBound=0)
         for d in depots["depot"] for c in camps["camp"] for i in ITEMS}
    unmet = {(c, i): pulp.LpVariable(f"u_{c}_{i}", lowBound=0) for c in camps["camp"] for i in ITEMS}
    demand_col = {i: "demand_" + i for i in ITEMS}
    prob += (pulp.lpSum(x[d, c, i] * dist[d, c] * cost_per_km_kg for d, c, i in x)
             + pulp.lpSum(unmet[c, i] * unmet_penalty for c, i in unmet))
    for _, c in camps.iterrows():
        for i in ITEMS:
            prob += pulp.lpSum(x[d, c["camp"], i] for d in depots["depot"]) + unmet[c["camp"], i] == c[demand_col[i]]
    for _, d in depots.iterrows():
        for i in ITEMS:
            prob += pulp.lpSum(x[d["depot"], c, i] for c in camps["camp"]) <= d[STOCK_COL[i]]
    prob.solve(pulp.PULP_CBC_CMD(msg=False))
    shipments = [{"depot": d, "camp": c, "item": i, "qty": round(v.value() or 0.0, 1)}
                 for (d, c, i), v in x.items() if (v.value() or 0) > 1e-6]
    shortfall = [{"camp": c, "item": i, "qty": round(v.value() or 0.0, 1)}
                 for (c, i), v in unmet.items() if (v.value() or 0) > 1e-6]
    return {"status": pulp.LpStatus[prob.status], "shipments": shipments, "shortfall": shortfall,
            "total_cost": round(pulp.value(prob.objective), 2)}


if __name__ == "__main__":
    res = solve_allocation()
    print("status:", res["status"], "| biaya total:", res["total_cost"])
    print("jumlah pengiriman:", len(res["shipments"]), "| kekurangan:", len(res["shortfall"]))
