from pathlib import Path
import pandas as pd
import json
import re

ROOT = Path("backend/data/processed")
OUTPUT = ROOT / "final_ready"
OUTPUT.mkdir(parents=True, exist_ok=True)

SKIP = {"training_ready", "final_audit_report", "final_ready"}

def clean_text(value):
    if pd.isna(value):
        return None
    value = re.sub(r"\s+", " ", str(value)).strip()
    return value if value else None

def find_column(df, names):
    mapping = {str(c).lower(): c for c in df.columns}
    for name in names:
        if name.lower() in mapping:
            return mapping[name.lower()]
    return None

def detect_language(text):
    if not text:
        return "unknown"

    hindi = len(re.findall(r"[\u0900-\u097F]", text))
    english = len(re.findall(r"[A-Za-z]", text))

    if hindi > english * 1.5:
        return "hindi"
    if english > hindi * 1.5:
        return "english"
    return "mixed"

def prepare(df, source, split="unknown"):
    headline_col = find_column(
        df, ["headline", "title", "TITLE", "Headline"]
    )
    article_col = find_column(
        df, ["articleBody", "text", "CONTENT", "News", "Summary"]
    )
    label_col = find_column(
        df, ["clickbait", "label", "BOOL", "Stance", "Label"]
    )

    result = pd.DataFrame()

    result["headline"] = (
        df[headline_col].apply(clean_text)
        if headline_col else None
    )

    result["article"] = (
        df[article_col].apply(clean_text)
        if article_col else None
    )

    result["raw_label"] = (
        df[label_col].astype("string")
        if label_col else None
    )

    result["dataset"] = source
    result["split"] = split

    result["language"] = result.apply(
        lambda row: detect_language(
            row["headline"] or row["article"]
            if isinstance(row["headline"] or row["article"], str)
            else None
        ),
        axis=1
    )

    result["source_label_mapping"] = "preserved_not_assumed"

    # Preserve records having either headline or article
    result = result[
        result["headline"].notna() | result["article"].notna()
    ].copy()

    # Exact duplicate removal
    result = result.drop_duplicates(
        subset=["headline", "article", "raw_label"],
        keep="first"
    )

    return result

report = []

for path in ROOT.rglob("*"):
    if not path.is_file():
        continue

    relative = path.relative_to(ROOT)

    if any(part in SKIP for part in relative.parts):
        continue

    ext = path.suffix.lower()

    if ext not in [".csv", ".xlsx", ".txt"]:
        continue

    try:
        if ext == ".csv":
            sources = {"data": pd.read_csv(path)}

        elif ext == ".xlsx":
            sources = pd.read_excel(path, sheet_name=None)

        else:
            sources = {
                "data": pd.read_csv(
                    path, sep="\t", on_bad_lines="warn"
                )
            }

        for sheet, df in sources.items():
            split = "unknown"

            if re.search(r"train", str(path), re.I):
                split = "train"
            elif re.search(r"validation", str(path), re.I):
                split = "validation"
            elif re.search(r"test", str(path), re.I):
                split = "test"

            source = str(relative.with_suffix("")).replace("\\", "_")
            source = source.replace("/", "_")

            if sheet != "data":
                source += "_" + str(sheet)

            prepared = prepare(df, source, split)

            destination = OUTPUT / f"{source}.csv"
            prepared.to_csv(
                destination, index=False, encoding="utf-8-sig"
            )

            report.append({
                "dataset": source,
                "original_rows": len(df),
                "final_rows": len(prepared),
                "duplicates_or_empty_removed":
                    len(df) - len(prepared),
                "language_distribution":
                    prepared["language"].value_counts().to_dict(),
                "label_distribution":
                    prepared["raw_label"].value_counts(
                        dropna=False
                    ).to_dict(),
                "output": str(destination),
                "status": "success"
            })

    except Exception as e:
        report.append({
            "dataset": str(relative),
            "status": "failed",
            "error": str(e)
        })

with open(
    OUTPUT / "final_dataset_manifest.json",
    "w",
    encoding="utf-8"
) as f:
    json.dump(report, f, indent=4, ensure_ascii=False)

successful = [x for x in report if x["status"] == "success"]
failed = [x for x in report if x["status"] == "failed"]

print("\n========== FINAL DATASET PREPARATION ==========")
print("Datasets prepared:", len(successful))
print("Failed:", len(failed))
print("Total final records:",
      sum(x["final_rows"] for x in successful))

for x in successful:
    print(
        x["dataset"],
        "| Rows:", x["final_rows"],
        "| Languages:", x["language_distribution"]
    )

print("\nOutput folder:", OUTPUT)
print("Manifest: final_dataset_manifest.json")
