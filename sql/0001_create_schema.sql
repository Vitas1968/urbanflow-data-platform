-- UrbanFlow Stage 0: SQL practice schema.
--
-- The ``learning`` schema holds tables used only for SQL practice. It is not
-- canonical UrbanFlow storage. Idempotent: creates the schema only if missing;
-- never drops anything.

CREATE SCHEMA IF NOT EXISTS learning;
