-- Create database schema for the Weather ETL Project

-- 1️⃣ Create table to store locations
CREATE TABLE IF NOT EXISTS Weather_Locations (
    id SERIAL PRIMARY KEY,
    city_name VARCHAR(100) UNIQUE NOT NULL,
    country VARCHAR(10),
    latitude FLOAT,
    longitude FLOAT
);

-- 2️⃣ Create table to store weather readings
CREATE TABLE IF NOT EXISTS Weather_Readings (
    id SERIAL PRIMARY KEY,
    location_id INT REFERENCES Weather_Locations(id) ON DELETE CASCADE,
    temp_celsius FLOAT,
    weather_condition VARCHAR(100),
    humidity INT,
    wind_speed FLOAT,
    timestamp_utc TIMESTAMP
);
