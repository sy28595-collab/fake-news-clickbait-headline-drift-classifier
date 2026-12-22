from pathlib import Path
import pandas as pd
import json
import hashlib

BASE = Path(__file__).resolve().parent
ROOT = BASE / "data" / "processed" / "model_datasets"

REPORT = ROOT / "FINAL_DATASET_READINESS_REPORT.json"

results = {
    "datasets": {},
    "leakage": {},
    "warnings": [],
    "summary": {}
}


def normalize(value):
    if pd.isna(value):
        return ""
    return " ".join(str(value).lower().split())


def row_hash(row):
    headline = normalize(row.get("headline", ""))
    article = normalize(row.get("article", ""))

    if not headline and not article:
        return None

    text = headline + " || " + article
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


print("\n========== FINAL DATASET AUDIT ==========\n")

total_rows = 0
total_files = 0

for folder in ROOT.rglob("*"):

    if not folder.is_dir():
        continue

    files = {
        p.stem: p
        for p in folder.glob("*.csv")
        if p.stem in ["train", "validation", "test"]
    }

    if not files:
        continue

    group = str(folder.relative_to(ROOT))
    results["datasets"][group] = {}

    split_hashes = {}

    for split, path in files.items():

        print(f"[AUDIT] {group}/{split}", flush=True)

        df = pd.read_csv(path, low_memory=False)

        total_rows += len(df)
        total_files += 1

        item = {
            "rows": len(df),
            "missing_values": {
                str(k): int(v)
                for k, v in df.isna().sum().items()
                if v > 0
            },
            "duplicate_rows": int(df.duplicated().sum()),
            "empty_headlines": 0,
            "empty_articles": 0,
            "label_distribution": {}
        }

        if "headline" in df.columns:
            item["empty_headlines"] = int(
                df["headline"].map(normalize).eq("").sum()
            )

        if "article" in df.columns:
            item["empty_articles"] = int(
                df["article"].map(normalize).eq("").sum()
            )

        if "label" in df.columns:
            item["label_distribution"] = {
                str(k): int(v)
                for k, v in df["label"].value_counts().items()
            }

        results["datasets"][group][split] = item

        hashes = set()

        for _, row in df.iterrows():
            h = row_hash(row)
            if h:
                hashes.add(h)

        split_hashes[split] = hashes

        print(
            f"Rows={len(df)}, "
            f"Duplicates={item['duplicate_rows']}, "
            f"Empty headlines={item['empty_headlines']}, "
            f"Empty articles={item['empty_articles']}",
            flush=True
        )

        del df

    if "train" in split_hashes:

        results["leakage"][group] = {}

        for other in ["validation", "test"]:

            if other in split_hashes:

                overlap = (
                    split_hashes["train"] &
                    split_hashes[other]
                )

                results["leakage"][group][
                    f"train_vs_{other}"
                ] = len(overlap)

        if "validation" in split_hashes and "test" in split_hashes:

            overlap = (
                split_hashes["validation"] &
                split_hashes["test"]
            )

            results["leakage"][group][
                "validation_vs_test"
            ] = len(overlap)


results["summary"] = {
    "split_files_audited": total_files,
    "total_split_records": total_rows
}

with open(REPORT, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=4, ensure_ascii=False)

print("\n========== AUDIT COMPLETE ==========")
print("Files audited:", total_files)
print("Total split records:", total_rows)
print("Report:", REPORT)