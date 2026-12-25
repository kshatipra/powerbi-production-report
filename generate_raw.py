"""Makes the invented raw data: what three production lines might export every day.

It contains typical mistakes on purpose (rows exported twice, line names written in different ways,
a result that is impossible), so that the cleaning in clean.sql has something to do.
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

RAW = Path(__file__).parent / "raw"
LINES = {"Line A": 0.03, "Line B": 0.05, "Line C": 0.04}  # name: usual share of failed units
PRODUCTS = {"P100": "Sensor board", "P200": "Motor controller", "P300": "Display unit"}
DEFECTS = {"Solder joint": 45, "Wrong part": 20, "Scratch": 15, "No power": 12, "Loose cable": 8}
START, DAYS = date(2026, 1, 1), 181  # January to June


def main() -> None:
    rng = random.Random(7)
    batches, defects = [], []
    for offset in range(DAYS):
        day = START + timedelta(days=offset)
        if day.weekday() >= 5:
            continue
        for line, fail_rate in LINES.items():
            if line == "Line B" and day.month == 4:
                fail_rate *= 2.5  # the problem that the report should make visible
            for shift in ("early", "late"):
                number = f"B{len(batches) + 1:05d}"
                tested = rng.randint(80, 160)
                failed = sum(rng.random() < fail_rate for _ in range(tested))
                batches.append([number, day.isoformat(), line, shift, rng.choice(list(PRODUCTS)),
                                tested, failed])
                found = rng.choices(list(DEFECTS), DEFECTS.values(), k=failed)
                defects += [[number, name, found.count(name)] for name in DEFECTS if name in found]

    for row in rng.sample(batches, 25):
        row[2] = rng.choice([row[2].upper(), row[2].lower(), f" {row[2]} ", row[2].replace(" ", "-")])
    batches += [list(row) for row in rng.sample(batches, 12)]                   # exported twice
    batches.append(["B99999", "2026-05-04", "Line A", "early", "P100", 100, 130])  # impossible
    batches.sort(key=lambda row: row[1])

    RAW.mkdir(exist_ok=True)
    write("batches.csv", ["batch", "day", "line", "shift", "product", "tested", "failed"], batches)
    write("defects.csv", ["batch", "defect", "units"], defects)
    write("products.csv", ["product", "name"], PRODUCTS.items())


def write(name: str, header: list[str], rows) -> None:
    with open(RAW / name, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


if __name__ == "__main__":
    main()
