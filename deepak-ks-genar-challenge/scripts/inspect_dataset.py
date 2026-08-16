from pathlib import Path

import pandas as pd


DATASET_PATH = Path("data/Bisoprolol_icsr_sample_1068rows.xlsx")


def main() -> None:
    print(f"Dataset: {DATASET_PATH}")
    print(f"Exists: {DATASET_PATH.exists()}")

    workbook = pd.ExcelFile(DATASET_PATH)

    print("\nSheets:")
    for sheet in workbook.sheet_names:
        print(f"  - {sheet}")

    for sheet in workbook.sheet_names:
        df = pd.read_excel(DATASET_PATH, sheet_name=sheet)

        print("\n" + "=" * 80)
        print(f"SHEET: {sheet}")
        print("=" * 80)

        print(f"Rows: {len(df)}")
        print(f"Columns: {len(df.columns)}")

        print("\nColumns:")
        for column in df.columns:
            print(f"  - {column}")

        print("\nData types:")
        print(df.dtypes.to_string())

        print("\nMissing values:")
        print(df.isna().sum().to_string())

        print("\nFirst 5 rows:")
        print(df.head().to_string())

        if "safetyreportid" in df.columns:
            print("\nUnique safetyreportid:")
            print(df["safetyreportid"].nunique())

        print("\nDuplicate rows:")
        print(df.duplicated().sum())


if __name__ == "__main__":
    main()