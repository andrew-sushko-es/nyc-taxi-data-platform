import pathlib
from scripts.download_source import download_source
import pyarrow as pa
from scripts.validation_masks import validate_batch
from scripts.inspect_parquet import update_validation_stats, Stats

def main():
    source = "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2025-01.parquet"
    destination = pathlib.Path("data/raw/yellow_tripdata_2025-01.parquet")
    if not destination.exists():
        result = download_source(source, destination)

    pick_up_times = pa.array(["10:00", "10:00", "11:00", None, "10:00", None])
    drop_off_times = pa.array(["10:30", "10:00", "10:30", "10:30", None, None])
    trip_distance=[12.5, 0, 0.001, -1.5, None, 12]
    fare_amount=[19, 0, 0.001, -1.5, None, 12]
    total_amount=[100, 50, 25, -5, None, -9]
    payment_type=[10, 1, 2, 0, None, 6]
    

    names = ["tpep_pickup_datetime", "tpep_dropoff_datetime", "trip_distance", "fare_amount", "total_amount", "payment_type"]
    batch = pa.RecordBatch.from_arrays([pick_up_times, drop_off_times, trip_distance, fare_amount, total_amount, payment_type], names)
    stats: Stats = {
        "total_rows": 0,
        "valid_rows": 0,
        "rejected_rows": 0,
        "negative_fare_amount": 0,
        "negative_total_amount": 0,
    }
    update_validation_stats(batch, stats)
    print(stats)

if __name__ == "__main__":
    main()
