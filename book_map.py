"""Build the reading map data from the manually maintained CSV."""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "ward_country_sheet - Sheet1.csv"
OUTPUT = ROOT / "data/books.json"


def main():
    with SOURCE.open(newline="", encoding="utf-8-sig") as file:
        header, *rows = csv.reader(file)
    if header != ["Title", "Author", "Country"]:
        raise SystemExit("Expected Title,Author,Country columns")
    shapes = set(re.findall('data-country="([^"]+)"', (ROOT / "data/world.svg").read_text()))
    for title, name, country in rows:
        if country and country not in shapes:
            raise SystemExit(f"Missing country shape for {country}")
    OUTPUT.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n")
    print(len(rows), "books,", sum(not row[2] for row in rows), "without a country")


if __name__ == "__main__":
    main()
