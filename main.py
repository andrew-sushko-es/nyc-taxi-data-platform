import pathlib
from scripts.download_source import download_source
import pyarrow as pa
from scripts.validation_masks import validate_trip_distance, validate_timestamps

def main():
    source = "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2025-01.parquet"
    destination = pathlib.Path("data/raw/yellow_tripdata_2025-01.parquet")
    if not destination.exists():
        result = download_source(source, destination)

    pick_up_times = pa.array(["10:00", "10:00", "11:00", None, "10:00", None])
    drop_off_times = pa.array(["10:30", "10:00", "10:30", "10:30", None, None])
    names = ["tpep_pickup_datetime", "tpep_dropoff_datetime"]
    batch = pa.RecordBatch.from_arrays([pick_up_times, drop_off_times], names)
    print(validate_timestamps(batch))
    trip_distance=[12.5, 0, 0.001, -1.5, None]
    names=["trip_distance"]
    trip_batch = pa.RecordBatch.from_arrays([trip_distance], names)
    print(validate_trip_distance(trip_batch))


if __name__ == "__main__":
    main()
