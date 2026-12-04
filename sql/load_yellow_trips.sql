-- Load the Yellow Taxi sample into learning.yellow_trips.
--
-- Run with psql from the repository root:
--   psql -U postgres -d urbanflow_learning -f sql/load_yellow_trips.sql
--
-- Idempotent: TRUNCATE clears the table before the copy, so re-running reloads
-- the same rows instead of duplicating them. It never drops the table.

TRUNCATE learning.yellow_trips;

\copy learning.yellow_trips (vendor_id, tpep_pickup_datetime, tpep_dropoff_datetime, passenger_count, trip_distance, ratecode_id, store_and_fwd_flag, pu_location_id, do_location_id, payment_type, fare_amount, extra, mta_tax, tip_amount, tolls_amount, improvement_surcharge, total_amount, congestion_surcharge, airport_fee) FROM 'data/samples/yellow_tripdata_2024-01-19.csv' WITH (FORMAT csv, HEADER true, NULL '')
