-- Runs once when the Docker volume is first created.
-- A separate database for automated tests, so tests can freely create and
-- drop tables without touching development data.
CREATE DATABASE capefix_test OWNER capefix;
