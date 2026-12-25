import pyarrow.parquet as pq
import pyarrow.compute as pc
from pyarrow import  BooleanArray, RecordBatch
import pathlib
from typing import TypedDict
from .validation_masks import validate_batch, flag_negative_amounts, get_rejection_reasons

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

def inspect_batches(src: pathlib.Path, sample_size: int = 100000):
    parquet_file = pq.ParquetFile(src)
    sum_rows = 0
    for batch_number, batch in enumerate(parquet_file.iter_batches(sample_size)):
        print("Batch Number: ", batch_number)
        print("Rows Number: ", batch.num_rows)
        print("Columns Number: ", batch.num_columns)
        sum_rows += batch.num_rows

    print("Total Sum rows: ", sum_rows)


def count_mask_values(mask: BooleanArray):
    return pc.sum(mask).as_py()

class Stats(TypedDict):
    total_rows: int
    valid_rows: int
    rejected_rows: int
    negative_fare_amount: int
    negative_total_amount: int

def update_validation_stats(batch: RecordBatch, stats: Stats):
    valid_batch_mask = validate_batch(batch)
    negative_amounts_masks = flag_negative_amounts(batch)
    stats["total_rows"] += batch.num_rows
    stats["valid_rows"] += count_mask_values(valid_batch_mask)
    stats["rejected_rows"] += count_mask_values(pc.invert(valid_batch_mask))
    stats["negative_fare_amount"] += count_mask_values(negative_amounts_masks["negative_fare_amount_mask"])
    stats["negative_total_amount"] += count_mask_values(negative_amounts_masks["negative_total_amount_mask"])


def split_valid_rejected(batch: RecordBatch):
    return {"valid_batch": pc.filter(batch, validate_batch(batch)), "rejected_batch": pc.filter(batch, pc.invert(validate_batch(batch)))}
    

def validate_parquet_file(src: pathlib.Path, batch_size: int = 10000):
    parquet_file = pq.ParquetFile(src)
    stats: Stats = {
        "total_rows": 0,
        "valid_rows": 0,
        "rejected_rows": 0,
        "negative_fare_amount": 0,
        "negative_total_amount": 0,
    }
    columns = ["tpep_pickup_datetime", "tpep_dropoff_datetime", "trip_distance", "fare_amount", "total_amount", "payment_type"]

    reasons_stats = {}
    rejected_records = []

    for batch in parquet_file.iter_batches(batch_size, columns=columns):
        update_validation_stats(batch, stats)
        split_operation = split_valid_rejected(batch)
        reasons = get_rejection_reasons(batch)
        for key in reasons:
            if key not in reasons_stats:
                reasons_stats[key] = 0

            reasons_stats[key] += count_mask_values(reasons[key])
        rejected_records += split_operation["rejected_batch"].to_pylist()


    return {"stats": stats, "reasons_stats": reasons_stats, "rejected_records": rejected_records }




