
import os
import pandas as pd
from datetime import datetime

DATA_DIR = "data"

OUTPUT_DIR = "processed_data"
LOG_FILE = "etl_log.txt"


def log_message(message):
    with open(LOG_FILE, "a") as logf:
        logf.write(f"{datetime.now().isoformat()} - {message}\n")

def extract_csv_files(data_dir):
    files = [f for f in os.listdir(data_dir) if f.endswith('.csv')]
    dataframes = {}
    for file in files:
        path = os.path.join(data_dir, file)
        df = pd.read_csv(path)
        dataframes[file.replace('.csv', '')] = df
        log_message(f"EXTRACTED: {file} - {len(df)} records")
    return dataframes


def transform_data(dataframes):
    transformed = {}
    for name, df in dataframes.items():
        before = len(df)
        df_clean = df.dropna()
        after = len(df_clean)
        log_message(f"TRANSFORMED: {name} - {before} -> {after} records (dropped {before - after} rows with NA)")
        transformed[name] = df_clean
    return transformed


def load_data(dataframes, output_dir):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    for name, df in dataframes.items():
        out_path = os.path.join(output_dir, f"{name}.pkl")
        df.to_pickle(out_path)
        log_message(f"LOADED: {name}.pkl - {len(df)} records saved to {out_path}")


def main():
    # Clear previous log
    with open(LOG_FILE, "w") as logf:
        logf.write(f"ETL LOG STARTED {datetime.now().isoformat()}\n")
    dataframes = extract_csv_files(DATA_DIR)
    for name, df in dataframes.items():
        log_message(f"TOTAL: {name} - {len(df)} records in source")
    transformed = transform_data(dataframes)
    load_data(transformed, OUTPUT_DIR)
    print("ETL process completed. Processed files are in:", OUTPUT_DIR)
    print(f"Log written to {LOG_FILE}")

if __name__ == "__main__":
    main()