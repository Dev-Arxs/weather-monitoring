import json

from pathlib import Path
from datetime import datetime
from pymongo import MongoClient, ASCENDING, DESCENDING, ReplaceOne


# Configuración de MongoDB
MONGO_URI = "mongodb://admin:admin123@localhost:27017/?authSource=admin"
DATABASE_NAME = "weather_monitoring"

# Directorio de datos
DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def connect_mongodb():
    client = MongoClient(
        MONGO_URI,
        serverSelectionTimeoutMS=5000
    )

    client.admin.command("ping")

    print("Conexión con MongoDB")

    return client


def load_json(filename):
    filepath = DATA_DIR / filename

    with open(filepath, "r", encoding="utf-8") as file:
        return json.load(file)


def create_collections(db):
    existing_collections = db.list_collection_names()

    for collection in ["stations", "measurements"]:
        if collection not in existing_collections:
            db.create_collection(collection)
            print(f"Colección creada: {collection}")
        else:
            print(f"Colección existente: {collection}")


def create_indexes(db):

    # Mediciones por estación y fecha
    db.measurements.create_index(
        [
            ("station_id", ASCENDING),
            ("timestamp", DESCENDING)
        ],
        unique=True,
        name="idx_station_timestamp"
    )

    # Consultas por periodos temporales
    db.measurements.create_index(
        [("timestamp", ASCENDING)],
        name="idx_timestamp"
    )

    print("Índices creados correctamente.")


def load_stations(db, stations):

    operations = [
        ReplaceOne(
            {"_id": station["_id"]},
            station,
            upsert=True
        )
        for station in stations
    ]

    result = db.stations.bulk_write(operations)

    print(f"Estaciones insertadas: {result.upserted_count}")
    print(f"Estaciones modificadas: {result.modified_count}")


def load_measurements(db, measurements):

    operations = []

    for measurement in measurements:

        # Convertir texto ISO 8601 a datetime
        measurement["timestamp"] = datetime.fromisoformat(
            measurement["timestamp"]
        )

        operations.append(
            ReplaceOne(
                {
                    "station_id": measurement["station_id"],
                    "timestamp": measurement["timestamp"]
                },
                measurement,
                upsert=True
            )
        )

    result = db.measurements.bulk_write(operations)

    print(f"Mediciones insertadas: {result.upserted_count}")
    print(f"Mediciones modificadas: {result.modified_count}")


def verify_data(db):

    print("\n--- Verificación de datos ---")

    print(
        f"Total de estaciones: "
        f"{db.stations.count_documents({})}"
    )

    print(
        f"Total de mediciones: "
        f"{db.measurements.count_documents({})}"
    )

    print("\nEstaciones por ciudad:")

    pipeline = [
        {
            "$group": {
                "_id": "$location.city",
                "total": {"$sum": 1}
            }
        },
        {"$sort": {"_id": 1}}
    ]

    for result in db.stations.aggregate(pipeline):
        print(f"{result['_id']}: {result['total']}")


def main():

    stations = load_json("stations.json")
    measurements = load_json("measurements.json")

    client = connect_mongodb()

    try:
        db = client[DATABASE_NAME]

        print("\n--- Creación de colecciones ---")
        create_collections(db)

        print("\n--- Creación de índices ---")
        create_indexes(db)

        print("\n--- Carga de estaciones ---")
        load_stations(db, stations)

        print("\n--- Carga de mediciones ---")
        load_measurements(db, measurements)

        verify_data(db)

        print("\nCarga finalizada correctamente.")

    finally:
        client.close()


if __name__ == "__main__":
    main()
