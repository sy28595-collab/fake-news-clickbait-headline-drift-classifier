from pathlib import Path
import json
import pandas as pd
from sklearn.model_selection import train_test_split

# --------------------------------------------------
# PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

INPUT_DIR = BASE_DIR / "data" / "processed" / "final_ready"
OUTPUT_DIR = BASE_DIR / "data" / "processed" / "model_datasets"

RANDOM_STATE = 42

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# HELPERS
# --------------------------------------------------

def load_csv(filename):
    path = INPUT_DIR / filename

    if not path.exists():
        print(f"[SKIP] File not found: {filename}", flush=True)
        return None

    print(f"[READ] {filename}", flush=True)

    return pd.read_csv(path, low_memory=False)


def clean_text(df):
    df = df.copy()

    for col in ["headline", "article"]:
        if col in df.columns:
            df[col] = df[col].astype("string").fillna("").str.strip()

    return df


def save_csv(df, folder, filename):
    path = OUTPUT_DIR / folder
    path.mkdir(parents=True, exist_ok=True)

    output_file = path / filename
    df.to_csv(output_file, index=False, encoding="utf-8-sig")

    print(f"[SAVED] {output_file} | Rows: {len(df)}", flush=True)


def stratified_split(df, folder):
    """
    70% train, 15% validation, 15% test.
    Requires a sufficiently populated label column.
    """

    df = df.copy()

    if "label" not in df.columns:
        raise ValueError("label column missing")

    df = df.dropna(subset=["label"])

    if df["label"].nunique() < 2:
        raise ValueError("At least two classes are required")

    train, temp = train_test_split(
        df,
        test_size=0.30,
        random_state=RANDOM_STATE,
        stratify=df["label"]
    )

    validation, test = train_test_split(
        temp,
        test_size=0.50,
        random_state=RANDOM_STATE,
        stratify=temp["label"]
    )

    save_csv(train, folder, "train.csv")
    save_csv(validation, folder, "validation.csv")
    save_csv(test, folder, "test.csv")

    save_csv(df, folder, "all.csv")


def make_dataset(df, label, language, task):
    df = clean_text(df)

    df["label"] = label
    df["language"] = language
    df["task"] = task

    return df


# --------------------------------------------------
# 1. CLICKBAIT DATASET
# --------------------------------------------------

print("\n========== CLICKBAIT DATASET ==========", flush=True)

df = load_csv("clickbait_clickbait_data.csv")

if df is not None:
    df = clean_text(df)

    if "raw_label" not in df.columns:
        raise ValueError("Clickbait raw_label column not found")

    df["label"] = pd.to_numeric(df["raw_label"], errors="coerce")
    df = df.dropna(subset=["label"])

    df["label"] = df["label"].astype(int)

    # Preserve numeric source labels.
    # Verify source documentation before assigning semantic names.
    df = df[df["label"].isin([0, 1])]

    df["language"] = "en"
    df["task"] = "clickbait_detection"

    stratified_split(df, "clickbait")


# --------------------------------------------------
# 2. ENGLISH FAKE NEWS DATASETS
# --------------------------------------------------

print("\n========== ENGLISH FAKE NEWS ==========", flush=True)

english_datasets = []

# ISOT Fake
fake_df = load_csv("fake-real-news_Fake.csv")

if fake_df is not None:
    fake_df = make_dataset(
        fake_df,
        label=0,
        language="en",
        task="fake_news_detection"
    )
    english_datasets.append(fake_df)

# ISOT True
true_df = load_csv("fake-real-news_True.csv")

if true_df is not None:
    true_df = make_dataset(
        true_df,
        label=1,
        language="en",
        task="fake_news_detection"
    )
    english_datasets.append(true_df)

# WELFake
wel_df = load_csv("welfake_WELFake_Dataset.csv")

if wel_df is not None:
    wel_df = clean_text(wel_df)

    wel_df["label"] = pd.to_numeric(
        wel_df["raw_label"], errors="coerce"
    )

    wel_df = wel_df.dropna(subset=["label"])
    wel_df["label"] = wel_df["label"].astype(int)

    # Keep numeric labels; verify source mapping before
    # interpreting 0 and 1 as Fake and Real.
    wel_df = wel_df[wel_df["label"].isin([0, 1])]
    wel_df["language"] = "en"
    wel_df["task"] = "fake_news_detection"

    english_datasets.append(wel_df)

if english_datasets:
    english = pd.concat(english_datasets, ignore_index=True)

    english = english[
        (english["headline"].str.len() > 0) |
        (english["article"].str.len() > 0)
    ]

    english = english.drop_duplicates(
        subset=["headline", "article", "label"]
    )

    save_csv(english, "fake_news/english", "all.csv")

    # Split the combined ISOT + WELFake pool.
    # TALLIP is kept separate to avoid mixing its official splits.
    stratified_split(english, "fake_news/english")

# --------------------------------------------------
# 2B. WELFAKE DATASET
# --------------------------------------------------

print("\n========== WELFAKE DATASET ==========", flush=True)

wel_path = (
    BASE_DIR / "data" / "raw" / "welfake" / "WELFake_Dataset.csv"
)

if wel_path.exists():

    print("[READ] Raw WELFake dataset", flush=True)

    wel_df = pd.read_csv(wel_path, low_memory=False)

    print(f"[INFO] Original rows: {len(wel_df)}", flush=True)

    # Standardize source columns
    wel_df = wel_df.rename(columns={
        "title": "headline",
        "text": "article",
        "label": "raw_label"
    })

    wel_df = clean_text(wel_df)

    wel_df["label"] = pd.to_numeric(
        wel_df["raw_label"], errors="coerce"
    )

    wel_df = wel_df.dropna(subset=["label"])

    wel_df["label"] = wel_df["label"].astype(int)

    wel_df = wel_df[wel_df["label"].isin([0, 1])]

    # Keep records having at least headline or article.
    wel_df = wel_df[
        (wel_df["headline"].str.len() > 0) |
        (wel_df["article"].str.len() > 0)
    ]

    wel_df["language"] = "en"
    wel_df["task"] = "fake_news_detection"

    # Remove exact duplicate content with same label.
    wel_df = wel_df.drop_duplicates(
        subset=["headline", "article", "label"]
    )

    print(f"[INFO] Clean rows: {len(wel_df)}", flush=True)

    print(
        "[INFO] Label distribution:",
        wel_df["label"].value_counts().to_dict(),
        flush=True
    )

    stratified_split(wel_df, "fake_news/welfake")

else:

    print("[ERROR] WELFake raw file not found!", flush=True)

# --------------------------------------------------
# HINFAKENEWS DATASET
# --------------------------------------------------

print("\n========== HINFAKENEWS DATASET ==========", flush=True)

hin_df = load_csv(
    "hindi_hindi-fake-news_HinFakeNews-V1_Real&Fake Combined.csv"
)

if hin_df is not None:

    hin_df = clean_text(hin_df)

    hin_df["label"] = pd.to_numeric(
        hin_df["raw_label"],
        errors="coerce"
    )

    hin_df = hin_df.dropna(subset=["label"])
    hin_df["label"] = hin_df["label"].astype(int)

    # Official mapping: 0 = Fake, 1 = Real
    hin_df = hin_df[hin_df["label"].isin([0, 1])]

    hin_df["language"] = "hi"
    hin_df["task"] = "fake_news_detection"

    # Remove rows with neither headline nor article
    hin_df = hin_df[
        (hin_df["headline"].str.len() > 0) |
        (hin_df["article"].str.len() > 0)
    ]

    hin_df = hin_df.drop_duplicates(
        subset=["headline", "article", "label"]
    )

    print(
        "[INFO] HinFakeNews rows:",
        len(hin_df),
        flush=True
    )

    print(
        "[INFO] Label distribution:",
        hin_df["label"].value_counts().to_dict(),
        flush=True
    )

    stratified_split(
        hin_df,
        "fake_news/hinfakenews"
    )

# --------------------------------------------------
# 3. HINDI AUTHENTIC / FAKE DATASETS
# --------------------------------------------------

print("\n========== HINDI FAKE NEWS ==========", flush=True)

hindi_datasets = []

# Authentic dataset
auth_df = load_csv("hindi_hinfakenews_authentic_Sheet1.csv")

if auth_df is not None:
    auth_df = make_dataset(
        auth_df,
        label=1,
        language="hi",
        task="fake_news_detection"
    )
    hindi_datasets.append(auth_df)

# Fake dataset
fake_hindi_df = load_csv("hindi_hinfakenews_fake_file1.csv")

if fake_hindi_df is not None:
    fake_hindi_df = make_dataset(
        fake_hindi_df,
        label=0,
        language="hi",
        task="fake_news_detection"
    )
    hindi_datasets.append(fake_hindi_df)

if hindi_datasets:
    hindi = pd.concat(hindi_datasets, ignore_index=True)

    hindi = hindi[
        (hindi["headline"].str.len() > 0) |
        (hindi["article"].str.len() > 0)
    ]

    hindi = hindi.drop_duplicates(
        subset=["headline", "article", "label"]
    )

    save_csv(hindi, "fake_news/hindi", "all.csv")
    stratified_split(hindi, "fake_news/hindi")


# --------------------------------------------------
# 4. TALLIP OFFICIAL SPLITS
# --------------------------------------------------

print("\n========== TALLIP DATASETS ==========", flush=True)

tallip_files = [
    "hindi_tallip_English_Train_train_English_Data_Complete_FakeNews.csv",
    "hindi_tallip_English_Test_test_English_Data_Complete_FakeNews.csv",
    "hindi_tallip_Hindi_Train_train_Hindi_Data_Complete_FakeNews.csv",
    "hindi_tallip_Hindi_Test_test_Hindi_Data_Complete_FakeNews.csv",
    "hindi_tallip_Multilingual_Train_train_Data_Complete_FakeNews.csv",
    "hindi_tallip_Multilingual_Test_test_Data_Complete_FakeNews.csv",
]

for filename in tallip_files:
    df = load_csv(filename)

    if df is None:
        continue

    df = clean_text(df)

    if "raw_label" not in df.columns:
        print(f"[SKIP] No raw_label: {filename}", flush=True)
        continue

    # TALLIP textual labels: Fake and Legit.
    label_map = {
        "fake": 0,
        "legit": 1
    }

    df["label"] = (
        df["raw_label"]
        .astype(str)
        .str.strip()
        .str.lower()
        .map(label_map)
    )

    df = df.dropna(subset=["label"])
    df["label"] = df["label"].astype(int)

    # TALLIP is article-level data; it does not provide
    # a separate headline in these Complete_FakeNews files.
    df["task"] = "article_fake_news_detection"

    if "English" in filename:
        df["language"] = "en"
        folder = "fake_news/tallip_english"

    elif "Hindi" in filename:
        df["language"] = "hi"
        folder = "fake_news/tallip_hindi"

    else:
        df["language"] = "multilingual"
        folder = "fake_news/tallip_multilingual"

    output_name = (
        "train.csv" if "_Train_" in filename else "test.csv"
    )

    save_csv(df, folder, output_name)


# --------------------------------------------------
# 5. FNC-1 STANCE DATASET
# --------------------------------------------------

print("\n========== FNC-1 STANCE DATASET ==========", flush=True)

fnc_files = {
    "train": "fnc1_train.csv",
    "validation": "fnc1_validation.csv",
    "test": "fnc1_test.csv"
}

fnc_output = OUTPUT_DIR / "stance"
fnc_output.mkdir(parents=True, exist_ok=True)

for split, filename in fnc_files.items():

    df = load_csv(filename)

    if df is None:
        continue

    df = clean_text(df)

    df["label"] = pd.to_numeric(
        df["raw_label"], errors="coerce"
    )

    df = df.dropna(subset=["label"])
    df["label"] = df["label"].astype(int)

    df["language"] = "en"
    df["task"] = "stance_detection"

    # Standard FNC-1 stance encoding:
    # 0 = agree, 1 = disagree, 2 = discuss, 3 = unrelated.
    df.to_csv(
        fnc_output / f"{split}.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print(
        f"[SAVED] FNC-1 {split}: {len(df)} rows",
        flush=True
    )


# --------------------------------------------------
# 6. REPORT
# --------------------------------------------------

print("\n========== GENERATING REPORT ==========", flush=True)

report = {
    "project": "Fake News and Clickbait Headline Drift Classifier",
    "random_state": RANDOM_STATE,
    "datasets": {},
    "notes": [
        "Clickbait numeric labels are preserved; verify their meaning from source documentation.",
        "WELFake numeric label semantics must be checked against its source documentation.",
        "HinFakeNews BOOL dataset is excluded because its label mapping is unverified.",
        "FNC-1 is a stance dataset, not a fake-news truth dataset.",
        "TALLIP official train/test splits are preserved separately.",
        "TALLIP files contain article text, not a separate headline."
    ]
}

for csv_file in OUTPUT_DIR.rglob("*.csv"):
    if csv_file.name == "all.csv":
        continue

    try:
        df = pd.read_csv(csv_file, low_memory=False)

        report["datasets"][str(csv_file.relative_to(OUTPUT_DIR))] = {
            "rows": int(len(df)),
            "columns": list(df.columns),
            "label_distribution": (
                df["label"].value_counts().to_dict()
                if "label" in df.columns else {}
            )
        }

    except Exception as error:
        print(f"[WARNING] Could not inspect {csv_file}: {error}")

report_path = OUTPUT_DIR / "model_dataset_report.json"

with open(report_path, "w", encoding="utf-8") as file:
    json.dump(report, file, indent=4, ensure_ascii=False)

print("\n========== COMPLETED ==========", flush=True)
print(f"Output directory: {OUTPUT_DIR}", flush=True)
print(f"Report: {report_path}", flush=True)