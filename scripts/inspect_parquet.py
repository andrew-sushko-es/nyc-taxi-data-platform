import pyarrow.parquet as pq
import pyarrow.compute as pc
from pyarrow import RecordBatch
import pathlib

def inspect_parquet(src: pathlib.Path):
    parquet_file = pq.ParquetFile(src)
    row_groups = parquet_file.metadata.num_row_groups
    print(f"file_name: {src.name}")
    print(f"num_rows: {parquet_file.metadata.num_rows};")
    print(f"num_columns: {parquet_file.metadata.num_columns};")
    print(f"num_row_groups: {row_groups};")
    print(f"file_size: {src.stat().st_size}")
    print(parquet_file.schema)

    for group in range(row_groups):
        group_metadata = parquet_file.metadata.row_group(group)
        print(f"Group {group + 1}:")
        print(f"num_rows={group_metadata.num_rows}")
        print(f"total_byte_size={group_metadata.total_byte_size}")
        

def inspect_sample(src: pathlib.Path, sample_size: int = 10000):
    parquet_file = pq.ParquetFile(src)
    
    for batch in parquet_file.iter_batches(sample_size):
        print('slice: ', batch.slice(length=5))
        for [i, column] in enumerate(batch.schema):
            print(f"Column {column.name} with Type {column.type} have {batch.column(i).null_count} nulls")
        break
     
    
def profile_data(src: pathlib.Path, sample_size: int = 10000):
    parquet_file = pq.ParquetFile(src)
    for batch in parquet_file.iter_batches(sample_size, columns=["passenger_count", "trip_distance", "payment_type","fare_amount", "total_amount"]):
        for i, column in enumerate(batch.schema):
            column_info = batch.column(i)
            if column.name in ['fare_amount', 'total_amount']:
                filtered = column_info.filter(pc.less(column_info, 0))
                print(filtered)
            print(f"Column {column.name}")
            print(f"Null count: {column_info.null_count}")
            print("0 values count", pc.sum(pc.equal(column_info, 0)))
            print("Negative values count: ", pc.sum(pc.less(column_info, 0)))
            print("Min value: ", pc.min(column_info))
            print("Max value: ", pc.max(column_info))
               
        break

def investigate_negative_transactions(src: pathlib.Path, sample_size: int = 10000):
    parquet_file = pq.ParquetFile(src)
    for batch in parquet_file.iter_batches(sample_size, columns=["passenger_count", "trip_distance", "payment_type","fare_amount", "total_amount"]):
        mask = pc.or_(pc.less(batch["fare_amount"], 0), pc.less(batch["total_amount"], 0))
        filtered_batch = pc.filter(batch, mask)
        print(filtered_batch.slice(length=10))
        print("Rows count: ", filtered_batch.num_rows)
        counts = pc.value_counts(filtered_batch["payment_type"])
        for item in counts:
            print("payment_type: ", item["values"].as_py(), "count: ", item["counts"].as_py())

        print("fare_amount and total_amount < 0", pc.sum( pc.and_(pc.less(batch["fare_amount"], 0), pc.less(batch["total_amount"], 0))))
        print("fare_amount < 0", pc.sum(pc.less(batch["fare_amount"], 0)))
        print("total_amount < 0", pc.sum(pc.less(batch["total_amount"], 0)))
        break

def validate_timestamps(batch: RecordBatch):
    less_equal_mask = pc.less_equal(batch["tpep_pickup_datetime"], batch["tpep_dropoff_datetime"])
    not_null_mask = pc.and_(pc.invert(pc.is_null(batch["tpep_pickup_datetime"])), pc.invert(pc.is_null(batch["tpep_dropoff_datetime"])))
    return pc.fill_null(pc.and_(less_equal_mask, not_null_mask), False)

def inspect_batches(src: pathlib.Path, sample_size: int = 100000):
    parquet_file = pq.ParquetFile(src)
    sum_rows = 0
    for batch_number, batch in enumerate(parquet_file.iter_batches(sample_size)):
        print("Batch Number: ", batch_number)
        print("Rows Number: ", batch.num_rows)
        print("Columns Number: ", batch.num_columns)
        sum_rows += batch.num_rows
        print(validate_timestamps(batch))

    print("Total Sum rows: ", sum_rows)