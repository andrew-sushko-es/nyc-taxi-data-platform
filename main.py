import pathlib
from scripts.download_source import download_source
import pyarrow as pa
from scripts.inspect_parquet import validate_parquet_file

def main():
    source = "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2025-01.parquet"
    destination = pathlib.Path("data/raw/yellow_tripdata_2025-01.parquet")
    if not destination.exists():
        result = download_source(source, destination)
  
    print(validate_parquet_file(destination))

if __name__ == "__main__":
    main()
