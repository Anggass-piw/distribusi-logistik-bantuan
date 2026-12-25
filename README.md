# distribusi-logistik-bantuan

Optimasi distribusi bantuan bencana: alokasi stok depot ke kamp pengungsi dengan MILP, perencanaan rute VRP (nearest neighbour + 2-opt), dan laporan Markdown.

## Struktur Proyek

```
distribusi-logistik-bantuan/
├── .gitignore
├── README.md
├── requirements.txt
├── data/
│   ├── depot_inventory.csv
│   ├── refugee_camps.csv
├── src/
│   ├── milp_allocation.py
│   ├── report_generator.py
│   ├── vrp_routing.py
```

## Cara Menjalankan

```bash
pip install -r requirements.txt
python src/milp_allocation.py
python src/vrp_routing.py
python src/report_generator.py
```


## Catatan Data

Data di folder `data/` adalah data sintetis/contoh yang dihasilkan dengan seed tetap
agar proyek dapat dijalankan langsung. Ganti dengan data asli (BMKG, BPS, OpenStreetMap,
dsb.) dengan skema kolom yang sama.

## Lisensi

MIT
