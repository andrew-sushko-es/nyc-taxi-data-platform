import pyarrow.compute as pc
from pyarrow import RecordBatch

def validate_trip_distance(batch: RecordBatch):
    distance_column = batch["trip_distance"]

    positive_distance_mask = pc.greater_equal(distance_column, 0)
    not_null_mask = pc.invert(pc.is_null(distance_column))

    return pc.fill_null(pc.and_(positive_distance_mask, not_null_mask), False)

def validate_timestamps(batch: RecordBatch):
    pick_up_column = batch["tpep_pickup_datetime"]
    drop_off_column = batch["tpep_dropoff_datetime"]

    less_equal_mask = pc.less_equal(pick_up_column, drop_off_column)
    not_null_mask = pc.and_(pc.invert(pc.is_null(pick_up_column)), pc.invert(pc.is_null(drop_off_column)))

    return pc.fill_null(pc.and_(less_equal_mask, not_null_mask), False)

def validate_amounts(batch: RecordBatch):
    fare_amount_column = batch["fare_amount"]
    total_amount_column = batch["total_amount"]

    return pc.fill_null(
        pc.and_(
            pc.invert(pc.is_null(fare_amount_column)), pc.invert(pc.is_null(total_amount_column))
            ), False
        )

def validate_batch(batch: RecordBatch):
    return pc.and_(
        pc.and_(validate_timestamps(batch), validate_trip_distance(batch)), 
        validate_amounts(batch)
        )