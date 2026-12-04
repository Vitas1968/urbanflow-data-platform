-- Load the Taxi Zones lookup into learning.taxi_zones.
--
-- Run with psql from the repository root:
--   psql -U postgres -d urbanflow_learning -f sql/load_taxi_zones.sql
--
-- The source CSV header uses the original names (LocationID, Borough, Zone,
-- service_zone); HEADER true skips it and columns map positionally to the list.
-- Idempotent: TRUNCATE clears the table before the copy.

TRUNCATE learning.taxi_zones;

\copy learning.taxi_zones (location_id, borough, zone, service_zone) FROM 'downloads/nyc_tlc/taxi_zones/2026-12-04/taxi_zone_lookup.csv' WITH (FORMAT csv, HEADER true, NULL '')
