from scripts.inspect_parquet import inspect_parquet, inspect_sample, profile_data
import pathlib

def main():
    path = pathlib.Path('data/yellow_tripdata_2025-01.parquet')
    # inspect_parquet(path)
    # inspect_sample(path)
    profile_data(path)


if __name__ == "__main__":
    main()
