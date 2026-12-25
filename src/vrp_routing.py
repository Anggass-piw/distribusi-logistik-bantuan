"""Perencanaan rute kendaraan (VRP) per depot: nearest neighbour + 2-opt."""
from pathlib import Path
import math
import numpy as np
import pandas as pd
from milp_allocation import load_data, solve_allocation, haversine, ITEMS

ROOT = Path(__file__).resolve().parents[1]


def total_route_distance(camps, order):
    coords = [(camps.loc[i, "lat"], camps.loc[i, "lon"]) for i in order]
    return sum(haversine(*coords[k], *coords[k + 1]) for k in range(len(coords) - 1))


def two_opt(camps, order):
    best = list(order); improved = True
    while improved:
        improved = False
        for i in range(1, len(best) - 1):
            for k in range(i + 1, len(best)):
                cand = best[:i] + best[i:k + 1][::-1] + best[k + 1:]
                if total_route_distance(camps, cand) < total_route_distance(camps, best) - 1e-9:
                    best = cand; improved = True
    return best


def build_routes(capacity_kg=30000.0):
    depots, camps = load_data()
    alloc = solve_allocation()
    camps = camps.set_index("camp")
    weight = {c: 0.0 for c in camps.index}
    item_kg = {"rice_kg": 1.0, "water_l": 1.0, "medicine_kit": 5.0}
    for s in alloc["shipments"]:
        weight[s["camp"]] += s["qty"] * item_kg[s["item"]]
    routes = []
    for _, d in depots.iterrows():
        camps_d = [c for c in camps.index if weight[c] > 0 and any(s["depot"] == d["depot"] and s["camp"] == c for s in alloc["shipments"])]
        remaining = set(camps_d)
        while remaining:
            cur = (d["lat"], d["lon"]); load = 0.0; order = []
            while True:
                cand = [c for c in remaining if load + weight[c] <= capacity_kg]
                if not cand:
                    break
                nxt = min(cand, key=lambda c: haversine(*cur, camps.loc[c, "lat"], camps.loc[c, "lon"]))
                order.append(nxt); load += weight[nxt]; remaining.remove(nxt)
                cur = (camps.loc[nxt, "lat"], camps.loc[nxt, "lon"])
            order = two_opt(camps, order)
            dist = haversine(d["lat"], d["lon"], camps.loc[order[0], "lat"], camps.loc[order[0], "lon"]) + total_route_distance(camps, order)
            routes.append({"depot": d["depot"], "stops": order, "load_kg": round(load, 1), "distance_km": round(dist, 1)})
    return routes


if __name__ == "__main__":
    for r in build_routes():
        print(r["depot"], "->", " -> ".join(r["stops"]), f"| muatan {r['load_kg']} kg | {r['distance_km']} km")
