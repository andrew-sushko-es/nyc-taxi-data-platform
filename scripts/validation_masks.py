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