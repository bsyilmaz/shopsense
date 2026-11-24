"""Tiny fake dataset so everyone can develop and test BEFORE the real ESCI data is ready.

    python -m src.data.toy      # writes data/products.parquet, queries.parquet, qrels.parquet

The real data (python -m src.data.prepare_esci) overwrites these files with the same columns.
Never report numbers measured on toy data.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

PRODUCTS = [
    ("p01", "Wireless sport earbuds with ear hooks, secure fit for running, sweatproof IPX7, 8h battery"),
    ("p02", "Over-ear studio headphones, wired, closed back, for mixing and recording"),
    ("p03", "Budget Bluetooth earbuds, wireless, charging case, 20h total playtime"),
    ("p04", "Noise cancelling over-ear headphones, Bluetooth, 30h battery, foldable"),
    ("p05", "Lightweight running shoes for men, breathable mesh, cushioned sole"),
    ("p06", "Trail running shoes, waterproof, grippy outsole for mud and rocks"),
    ("p07", "Stainless steel water bottle, insulated, keeps drinks cold 24 hours, 750 ml"),
    ("p08", "Plastic sports water bottle, BPA free, squeeze cap, 600 ml"),
    ("p09", "Yoga mat, non-slip, 6 mm thick, carrying strap included"),
    ("p10", "Adjustable dumbbells pair, 2 to 24 kg, quick weight change dial"),
    ("p11", "USB-C fast charger 65W, compact, for laptop and phone"),
    ("p12", "Phone charging cable USB-C to USB-C, braided, 2 m"),
    ("p13", "Laptop backpack 15.6 inch, water resistant, USB charging port"),
    ("p14", "Mechanical keyboard, hot-swappable switches, RGB backlight"),
    ("p15", "Wireless ergonomic mouse, silent clicks, rechargeable"),
    ("p16", "Ceramic coffee mug 350 ml, dishwasher safe"),
    ("p17", "French press coffee maker, glass, 1 litre"),
    ("p18", "Electric kettle 1.7 L, stainless steel, auto shut-off"),
    ("p19", "Kids bicycle helmet, adjustable, lightweight, with LED light"),
    ("p20", "Fitness tracker watch, heart rate monitor, step counter, waterproof"),
]

QUERIES = [
    (1, "earbuds that don't fall out while jogging"),
    (2, "headphones for music production"),
    (3, "cheap wireless earphones"),
    (4, "bottle that keeps water cold all day"),
    (5, "shoes for running on muddy trails"),
    (6, "fast charger for my laptop"),
    (7, "something to make coffee at home"),
    (8, "watch that tracks my workouts"),
]

# (query_id, product_id, relevance)  3=Exact 2=Substitute 1=Complement 0=Irrelevant
QRELS = [
    (1, "p01", 3), (1, "p03", 2), (1, "p02", 0),
    (2, "p02", 3), (2, "p04", 2), (2, "p03", 0),
    (3, "p03", 3), (3, "p01", 2), (3, "p04", 1),
    (4, "p07", 3), (4, "p08", 2), (4, "p16", 0),
    (5, "p06", 3), (5, "p05", 2), (5, "p09", 0),
    (6, "p11", 3), (6, "p12", 1), (6, "p13", 0),
    (7, "p17", 3), (7, "p16", 1), (7, "p18", 2),
    (8, "p20", 3), (8, "p01", 0), (8, "p10", 0),
]


def main(out: Path = Path("data")) -> None:
    out.mkdir(exist_ok=True)
    pd.DataFrame(PRODUCTS, columns=["product_id", "text"]).to_parquet(out / "products.parquet", index=False)
    pd.DataFrame(QUERIES, columns=["query_id", "query"]).to_parquet(out / "queries.parquet", index=False)
    pd.DataFrame(QRELS, columns=["query_id", "product_id", "relevance"]).to_parquet(out / "qrels.parquet", index=False)
    print(f"Toy data written to {out}/ ({len(PRODUCTS)} products, {len(QUERIES)} queries)")


if __name__ == "__main__":
    main()
