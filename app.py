import streamlit as st
import psycopg2
import pandas as pd
from weather_pipeline import weather_pipeline 
from sqlalchemy import create_engine

def get_latest_weather():
    engine = create_engine("postgresql+psycopg2://postgres:password@localhost/weatherdb")

    query = """
        SELECT wl.city_name, wr.temp_celsius, wr.weather_condition,
       wr.humidity, wr.wind_speed, wr.timestamp_utc
        FROM Weather_Readings wr
        JOIN Weather_Locations wl ON wr.location_id = wl.id
        ORDER BY wr.timestamp_utc DESC
        LIMIT 1;
        """

    df = pd.read_sql(query, engine)
    engine.dispose()
    return df
def updating_dashboard():
    st.title("🌤 Live Weather Dashboard")
    df = get_latest_weather()
    st.metric("City", df["city_name"][0])
    st.metric("Temperature (°C)", round(df["temp_celsius"][0], 2))
    st.metric("Condition", df["weather_condition"][0])
    st.metric("Humidity (%)", df["humidity"][0])
    st.metric("Wind (m/s)", df["wind_speed"][0])
    st.write("Updated at:", df["timestamp_utc"][0])


#CITIES = ["Toronto", "Vancouver", "Montreal", "Paris", "Tokyo", "Dubai"]

#if "index" not in st.session_state:
    #st.session_state.index = 0

#city = CITIES[st.session_state.index]

# Update index for next refresh
#st.session_state.index = (st.session_state.index + 1) % len(CITIES)


weather_pipeline("paris")
updating_dashboard()

