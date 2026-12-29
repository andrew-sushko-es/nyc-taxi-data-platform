CREATE TABLE stg_yellow_taxi_trips(
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source_file TEXT NOT NULL,
    source_row_number BIGINT NOT NULL,
    tpep_pickup_datetime TIMESTAMP NOT NULL,
    tpep_dropoff_datetime TIMESTAMP NOT NULL,
    trip_distance DOUBLE PRECISION NOT NULL,
    fare_amount DOUBLE PRECISION NOT NULL,
    total_amount DOUBLE PRECISION NOT NULL,
    payment_type SMALLINT NOT NULL,
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_source_file_row_number UNIQUE(source_file, source_row_number),
    CONSTRAINT le_pickup_dropoff CHECK(tpep_pickup_datetime <= tpep_dropoff_datetime),
    CONSTRAINT valid_payment_type CHECK(payment_type BETWEEN 0 AND 6),
    CONSTRAINT positive_trip_distance CHECK(trip_distance >= 0)
);

CREATE TABLE rejected_yellow_taxi_trips(
    id INT AUTO_INCREMENT PRIMARY KEY,
    source_file TEXT NOT NULL,
    source_row_number BIGINT NOT NULL,
    tpep_pickup_datetime TIMESTAMP,
    tpep_dropoff_datetime TIMESTAMP,
    trip_distance DOUBLE PRECISION,
    fare_amount DOUBLE PRECISION,
    total_amount DOUBLE PRECISION,
    payment_type SMALLINT,
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    rejection_reason TEXT[] NOT NULL,
    CONSTRAINT uq_source_file_row_number UNIQUE(source_file, source_row_number),
    CONSTRAINT have_at_least_one_reason CHECK(cardinality(rejection_reason) > 0)
);