import json
import random
import math

from datetime import datetime, timedelta, timezone
from pathlib import Path


# Configuración general
random.seed(42)

START_DATE = datetime(2026, 11, 1, tzinfo=timezone.utc)
DAYS = 30
HOURS_PER_DAY = 24
STATIONS_PER_CITY = 2

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)


# Configuración ambiental simulada por ciudad
CITIES = [
    {
        "city": "Riobamba",
        "province": "Chimborazo",
        "latitude": -1.6635,
        "longitude": -78.6546,
        "altitude": 2754,
        "temperature": [8, 20],
        "humidity": [45, 85],
        "rain_probability": 0.20
    },
    {
        "city": "Quito",
        "province": "Pichincha",
        "latitude": -0.1807,
        "longitude": -78.4678,
        "altitude": 2850,
        "temperature": [9, 22],
        "humidity": [50, 90],
        "rain_probability": 0.30
    },
    {
        "city": "Cuenca",
        "province": "Azuay",
        "latitude": -2.9001,
        "longitude": -79.0059,
        "altitude": 2560,
        "temperature": [10, 23],
        "humidity": [50, 90],
        "rain_probability": 0.35
    },
    {
        "city": "Guayaquil",
        "province": "Guayas",
        "latitude": -2.1894,
        "longitude": -79.8891,
        "altitude": 4,
        "temperature": [23, 34],
        "humidity": [65, 95],
        "rain_probability": 0.25
    },
    {
        "city": "Ambato",
        "province": "Tungurahua",
        "latitude": -1.2491,
        "longitude": -78.6168,
        "altitude": 2580,
        "temperature": [9, 21],
        "humidity": [40, 85],
        "rain_probability": 0.18
    }
]


# Sensores obligatorios y opcionales
REQUIRED_SENSORS = [
    "temperature",
    "humidity",
    "precipitation"
]

OPTIONAL_SENSORS = [
    "wind_speed",
    "solar_radiation",
    "pm25"
]


def generate_stations():
    stations = []
    station_number = 1

    for city in CITIES:
        for zone in ["Norte", "Sur"][:STATIONS_PER_CITY]:

            sensors = REQUIRED_SENSORS + random.sample(
                OPTIONAL_SENSORS,
                k=random.randint(1, len(OPTIONAL_SENSORS))
            )

            station = {
                "_id": f"EST-{station_number:03d}",
                "name": f"Estación {city['city']} {zone}",
                "location": {
                    "city": city["city"],
                    "province": city["province"],
                    "latitude": round(
                        city["latitude"] + random.uniform(-0.02, 0.02), 6
                    ),
                    "longitude": round(
                        city["longitude"] + random.uniform(-0.02, 0.02), 6
                    ),
                    "altitude": max(
                        0, city["altitude"] + random.randint(-30, 30)
                    )
                },
                "sensors": sensors,
                "active": True
            }

            stations.append(station)
            station_number += 1

    return stations


def generate_measurements(stations):
    measurements = []

    city_config = {
        city["city"]: city for city in CITIES
    }

    for station in stations:

        city = city_config[station["location"]["city"]]

        for hour in range(DAYS * HOURS_PER_DAY):

            timestamp = START_DATE + timedelta(hours=hour)

            # Hora local de Ecuador continental (UTC-5)
            local_hour = (timestamp.hour - 5) % 24

            values = {}

            for sensor in station["sensors"]:

                if sensor == "temperature":

                    min_temp, max_temp = city["temperature"]

                    # Variación de temperatura durante el día
                    daily_cycle = (
                        1 + math.cos(
                            2 * math.pi * (local_hour - 14) / 24
                        )
                    ) / 2

                    temperature = (
                        min_temp
                        + (max_temp - min_temp) * daily_cycle
                        + random.uniform(-1.5, 1.5)
                    )

                    values[sensor] = round(temperature, 2)

                elif sensor == "humidity":

                    values[sensor] = round(
                        random.uniform(*city["humidity"]), 2
                    )

                elif sensor == "precipitation":

                    if random.random() < city["rain_probability"]:
                        values[sensor] = round(
                            random.uniform(0.1, 8.0), 2
                        )
                    else:
                        values[sensor] = 0.0

                elif sensor == "wind_speed":

                    values[sensor] = round(
                        random.uniform(0, 35), 2
                    )

                elif sensor == "solar_radiation":

                    if 6 <= local_hour <= 18:
                        radiation = 900 * math.sin(
                            math.pi * (local_hour - 6) / 12
                        )

                        values[sensor] = round(
                            max(0, radiation + random.uniform(-50, 50)),
                            2
                        )
                    else:
                        values[sensor] = 0.0

                elif sensor == "pm25":

                    values[sensor] = round(
                        random.uniform(5, 45), 2
                    )

            measurement = {
                "station_id": station["_id"],
                "timestamp": timestamp.isoformat(),
                "measurements": values
            }

            measurements.append(measurement)

    return measurements


def save_json(filename, data):
    filepath = DATA_DIR / filename

    with open(filepath, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

    print(f"Archivo generado: {filepath}")
    print(f"Total de registros: {len(data)}")


def main():

    print("Generando estaciones meteorológicas...")

    stations = generate_stations()

    print("\nGenerando mediciones ambientales...")

    measurements = generate_measurements(stations)

    print("\nGuardando datos...")

    save_json("stations.json", stations)
    save_json("measurements.json", measurements)

    print("\nGeneración finalizada correctamente.")


if __name__ == "__main__":
    main()
