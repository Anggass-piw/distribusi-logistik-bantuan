"""Laporan alokasi dan rute distribusi bantuan dalam format Markdown."""
from milp_allocation import solve_allocation, load_data, ITEMS
from vrp_routing import build_routes


def build_report():
    alloc = solve_allocation()
    routes = build_routes()
    lines = ["# Laporan Distribusi Logistik Bantuan", "",
             f"- Status solver: {alloc['status']}",
             f"- Perkiraan biaya distribusi: Rp {alloc['total_cost']:,.0f}".replace(",", "."),
             f"- Jumlah pengiriman: {len(alloc['shipments'])}", "",
             "## Ringkasan Pengiriman per Item", "", "| Item | Total terkirim |", "|---|---|"]
    for i in ITEMS:
        total = sum(s["qty"] for s in alloc["shipments"] if s["item"] == i)
        lines.append(f"| {i} | {total:,.0f} |".replace(",", "."))
    lines += ["", "## Kekurangan (shortfall)", ""]
    lines += [f"- {s['camp']} - {s['item']}: {s['qty']:,.0f}".replace(",", ".") for s in alloc["shortfall"]] or ["- Tidak ada"]
    lines += ["", "## Rute Kendaraan", ""]
    for r in routes:
        lines.append(f"- **{r['depot']}** ({r['load_kg']} kg, {r['distance_km']} km): " + " -> ".join(r["stops"]))
    return "\n".join(lines)


if __name__ == "__main__":
    print(build_report())
