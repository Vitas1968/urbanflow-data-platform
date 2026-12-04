-- UrbanFlow Stage 0: SQL practice tables.
--
-- Column types preserve Arrow semantics:
--   int32          -> integer
--   int64          -> bigint
--   double         -> double precision
--   large_string   -> text
--   timestamp[us]  -> timestamp without time zone
--                     (local time, interpreted in America/New_York)
--
-- Idempotent: CREATE TABLE IF NOT EXISTS; never drops or alters existing tables.
-- Column names are a mechanical snake_case of the source names; no data cleaning
-- or business validation is applied here.

CREATE TABLE IF NOT EXISTS learning.yellow_trips (
    vendor_id               integer,
    tpep_pickup_datetime    timestamp without time zone,
    tpep_dropoff_datetime   timestamp without time zone,
    passenger_count         bigint,
    trip_distance           double precision,
    ratecode_id             bigint,
    store_and_fwd_flag      text,
    pu_location_id          integer,
    do_location_id          integer,
    payment_type            bigint,
    fare_amount             double precision,
    extra                   double precision,
    mta_tax                 double precision,
    tip_amount              double precision,
    tolls_amount            double precision,
    improvement_surcharge   double precision,
    total_amount            double precision,
    congestion_surcharge    double precision,
    airport_fee             double precision
);

CREATE TABLE IF NOT EXISTS learning.taxi_zones (
    location_id    integer,
    borough        text,
    zone           text,
    service_zone   text
);
