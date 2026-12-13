"""Builds the exact text a typical chat assistant would see when a user pastes a quick look at the data.
Limits (fixed on purpose): column names, first 50 rows, and a summary of those 50 rows only.
Writes ai_input/ai_sample.md. No other data is shown to the answerer."""
import io
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).parent
RAW = ROOT / "data" / "raw"
DROP = ["Address", "CompanyLinkToGPGInfo", "ResponsiblePerson", "CurrentName"]  # long free-text fields, left out to keep the paste short


def gpg_block(year):
    df = pd.read_csv(RAW / f"gpg_{year}.csv", nrows=50).drop(columns=DROP)
    buf = io.StringIO()
    df.to_csv(buf, index=False, lineterminator="\n")
    desc = df.describe().round(2).to_string()
    return (f"### File: gpg_{year}.csv  (UK gender pay gap reporting, first 50 rows, {len(df.columns)} columns shown)\n\n"
            f"Columns: {', '.join(df.columns)}\n\n```csv\n{buf.getvalue()}```\n\n"
            f"Summary of these 50 rows (pandas describe):\n\n```\n{desc}\n```\n\n"
            f"Missing values in these 50 rows:\n\n```\n{df.isna().sum().to_string()}\n```\n")


def ons_block(name, label):
    lines = (RAW / name).read_text(encoding="utf-8").splitlines()[:58]  # 8 header lines + first 50 rows
    vals = pd.to_numeric([l.split(",")[1].strip('"') for l in lines[8:]], errors="coerce")
    desc = pd.Series(vals).describe().round(2).to_string()
    return (f"### File: {name}  ({label}, first 58 lines = 8 header lines + 50 rows)\n\n```csv\n" + "\n".join(lines) +
            f"\n```\n\nSummary of the 50 value rows:\n\n```\n{desc}\n```\n")


out = ["# What the user pasted\n",
       "The user has several CSV files from UK public sources. For each file they pasted the column names, "
       "the first 50 rows, and a summary of those 50 rows. Nothing else is available.\n"]
for y in (2023, 2024, 2025):
    out.append(gpg_block(y))
out.append(ons_block("ons_retail_j5ek.csv", "ONS retail sales volume index, seasonally adjusted, all retailers including fuel"))
out.append(ons_block("ons_retail_j5ec_mom.csv", "ONS retail sales volume, month on previous month % change"))
OUT = ROOT / "ai_input" / "ai_sample.md"
with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(out))
print("wrote ai_input/ai_sample.md", sum(len(x) for x in out), "chars")
