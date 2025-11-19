import requests
import pandas as pd
import psycopg2
from prefect import flow, task
import itertools


#CITIES = itertools.cycle(["Toronto", "Paris", "Tokyo", "London", "Delhi"])
 
def fetching_weather(city):
    api_key = "3ceb8e01ed0488867dcf78188de15c8a"
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}"

    response = requests.get(url)
    if response.status_code != 200:
        raise Exception("City not found or API error")
    print("done")
    return response.json()

def cleaning_data(json_data):
    df = pd.json_normalize(json_data)


    cleaned = {
        "city": str(df["name"].iloc[0]),
        "country": str(df["sys.country"].iloc[0]),
        "lat": float(df["coord.lat"].iloc[0]),
        "lon": float(df["coord.lon"].iloc[0]),
        "weather_condition": str(df["weather"].iloc[0][0]["main"]),
        "temp_celsius": float(df["main.temp"].iloc[0] - 273.15),
        "humidity": int(df["main.humidity"].iloc[0]),
        "wind_speed": float(df["wind.speed"].iloc[0]),
        "timestamp_utc": pd.to_datetime(df["dt"].iloc[0], unit="s").to_pydatetime()
    }
    print("done")
    return cleaned

def loading_db(cleaned):
    conn = psycopg2.connect(
        dbname="weatherdb",
        user="postgres",
        password="password",
        host="localhost"
    )
    cur = conn.cursor()

    cur.execute("""INSERT INTO Weather_Locations (city_name, country, latitude, longitude)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (city_name) DO NOTHING
    """, (cleaned["city"], cleaned["country"], cleaned["lat"],  cleaned["lon"]))

    # get location_id
    cur.execute("SELECT id FROM Weather_Locations WHERE city_name = %s", (cleaned["city"],))
    location_id = cur.fetchone()[0]

    # 2 - Insert weather reading
    cur.execute("""
        INSERT INTO Weather_Readings 
        (location_id, temp_celsius, weather_condition, humidity, wind_speed, timestamp_utc)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (
        location_id,
        cleaned["temp_celsius"],
        cleaned["weather_condition"],
        cleaned["humidity"],
        cleaned["wind_speed"],
        cleaned["timestamp_utc"]
    ))

    conn.commit()
    print("\n=== Weather_Locations Table ===")
    cur.execute("SELECT * FROM Weather_Locations")
    rows1 = cur.fetchall()
    for row in rows1:
        print(row)

    print("\n=== Weather_Readings Table ===")
    cur.execute("SELECT * FROM Weather_Readings")
    rows2 = cur.fetchall()
    for row in rows2:
        print(row)
    print("done")
    conn.close()
    

@flow
def weather_pipeline(city):
    raw = fetching_weather(city)
    cleaned = cleaning_data(raw)
    loading_db(cleaned)
    
# Schedule - Every 4 minutes



