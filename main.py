from scripts.inspect_parquet import inspect_batches, inspect_parquet, inspect_sample, profile_data, investigate_negative_transactions
import pathlib
from scripts.download_source import download_source

def main():
    # path = pathlib.Path('data/yellow_tripdata_2025-01.parquet')
    # inspect_parquet(path)
    # inspect_sample(path)
    # profile_data(path)
    # investigate_negative_transactions(path)
    source = "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2025-01.parquet"
    destination = pathlib.Path("data/raw/yellow_tripdata_2025-01.parquet")
    if not destination.exists():
        result = download_source(source, destination)
    
    inspect_batches(destination)


if __name__ == "__main__":
    main()
