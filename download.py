"""Optional: re-download the raw files. run_all.py does NOT need this, the raw files are already in data/raw.
Warning: both sources are live. Re-downloading later gives newer rows (late filers, new ONS releases), so numbers will drift from ERROR_LOG.md.
Usage: python download.py [--out DIR]   (default: data/raw)"""
import argparse
import csv
import io
import time
import urllib.request
from pathlib import Path

FILES = {
    "gpg_2023.csv": "https://gender-pay-gap.service.gov.uk/viewing/download-data/2023",
    "gpg_2024.csv": "https://gender-pay-gap.service.gov.uk/viewing/download-data/2024",
    "gpg_2025.csv": "https://gender-pay-gap.service.gov.uk/viewing/download-data/2025",
    "ons_retail_j5ek.csv": "https://www.ons.gov.uk/generator?format=csv&uri=/businessindustryandtrade/retailindustry/timeseries/j5ek/drsi",
    "ons_retail_j5ec_mom.csv": "https://www.ons.gov.uk/generator?format=csv&uri=/businessindustryandtrade/retailindustry/timeseries/j5ec/drsi",
}


def redact_responsible_person(data):
    """The gender pay gap files name a responsible person (with an email address) for each employer.
    That is personal data about private individuals, and the Open Government Licence does not cover personal data.
    I blank that one column in the copies I keep. Nothing else in the file changes."""
    rows = list(csv.reader(io.StringIO(data.decode("utf-8"), newline="")))
    col = rows[0].index("ResponsiblePerson")
    for r in rows[1:]:
        r[col] = ""
    out = io.StringIO(newline="")
    csv.writer(out, quoting=csv.QUOTE_ALL, lineterminator="\r\n").writerows(rows)
    return out.getvalue().encode("utf-8")


ap = argparse.ArgumentParser()
ap.add_argument("--out", default=str(Path(__file__).parent / "data" / "raw"))
out = Path(ap.parse_args().out)
out.mkdir(parents=True, exist_ok=True)
for name, url in FILES.items():
    req = urllib.request.Request(url, headers={"User-Agent": "portfolio-project-downloader"})
    data = urllib.request.urlopen(req, timeout=90).read()
    if name.startswith("gpg_"):
        data = redact_responsible_person(data)
    (out / name).write_bytes(data)
    print(f"{name}: {len(data):,} bytes")
    time.sleep(3)  # the ONS site rate-limits fast repeat requests
