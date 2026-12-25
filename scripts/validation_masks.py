import pyarrow.compute as pc
from pyarrow import RecordBatch, BooleanArray
import pyarrow as pa
from typing import Literal

def validate_trip_distance(batch: RecordBatch):
    distance_column = batch["trip_distance"]

    non_negative_distance_mask = pc.greater_equal(distance_column, 0)
    not_null_mask = pc.invert(pc.is_null(distance_column))

    return pc.fill_null(pc.and_(non_negative_distance_mask, not_null_mask), False)



def validate_dropoff_after_pickup(batch: RecordBatch):
    pick_up_column = batch["tpep_pickup_datetime"]
    drop_off_column = batch["tpep_dropoff_datetime"]
    return pc.less_equal(pick_up_column, drop_off_column)

def validate_pickup_timestamp(batch: RecordBatch):
    pick_up_column = batch["tpep_pickup_datetime"]
    return pc.invert(pc.is_null(pick_up_column))

def validate_dropoff_timestamp(batch: RecordBatch):
    drop_off_column = batch["tpep_dropoff_datetime"]
    return pc.invert(pc.is_null(drop_off_column))

def validate_pickup_after_dropoff(batch: RecordBatch):
    pick_up_column = batch["tpep_pickup_datetime"]
    drop_off_column = batch["tpep_dropoff_datetime"]
    
    return pc.and_(pc.and_(validate_pickup_timestamp(batch), validate_dropoff_timestamp(batch)), pc.less(drop_off_column, pick_up_column))

def validate_timestamps(batch: RecordBatch):
    less_equal_mask = validate_dropoff_after_pickup(batch)
    not_null_mask = pc.and_(validate_pickup_timestamp(batch), validate_dropoff_timestamp(batch))

    return pc.fill_null(pc.and_(less_equal_mask, not_null_mask), False)

def validate_amounts(batch: RecordBatch):
    fare_amount_column = batch["fare_amount"]
    total_amount_column = batch["total_amount"]

    return pc.and_(
            pc.invert(pc.is_null(fare_amount_column)), pc.invert(pc.is_null(total_amount_column))
            )

def flag_negative_amounts(batch: RecordBatch) -> dict[Literal["negative_fare_amount_mask" , "negative_total_amount_mask"], BooleanArray]:
    fare_amount_column = batch["fare_amount"]
    total_amount_column = batch["total_amount"]

    negative_fare_amount_mask = pc.fill_null(pc.less(fare_amount_column, 0), False)
    negative_total_amount_mask = pc.fill_null(pc.less(total_amount_column, 0), False)

    return {
        "negative_fare_amount_mask": negative_fare_amount_mask,
        "negative_total_amount_mask": negative_total_amount_mask
    }

def validate_payment_type(batch: RecordBatch):
    valid_types = pa.array([0, 1, 2, 3, 4, 5, 6])
    payment_type_column = batch["payment_type"]
    return pc.fill_null(pc.is_in(payment_type_column, value_set=valid_types),False)

def get_rejection_reasons(batch: RecordBatch):
    reasons = {
        "invalid_timestamps":  pc.invert(validate_timestamps(batch)),
        "missing_pickup_timestamp": pc.invert(validate_pickup_timestamp(batch)),
        "missing_dropoff_timestamp": pc.invert(validate_dropoff_timestamp(batch)),
        "pickup_after_dropoff": validate_pickup_after_dropoff(batch),
        "invalid_trip_distance": pc.invert(validate_trip_distance(batch)),
        "invalid_amounts": pc.invert(validate_amounts(batch)),
        "invalid_payment_type": pc.invert(validate_payment_type(batch)),
    }
    return reasons

def validate_batch(batch: RecordBatch):
    valid_timestamps_and_distance_mask = pc.and_(validate_timestamps(batch), validate_trip_distance(batch))
    with_valid_amounts_mask = pc.and_(validate_amounts(batch), valid_timestamps_and_distance_mask)
    with_valid_payment_type_mask = pc.and_(validate_payment_type(batch), with_valid_amounts_mask)

    return with_valid_payment_type_mask