from pymongo import MongoClient
import json

client = MongoClient("mongodb://localhost:27017/")
db = client["ComparaPreciosRD"]

def exportar(nombre_coleccion):
    datos = list(db[nombre_coleccion].find({}, {"_id": 0}))

    with open(f"{nombre_coleccion}.json", "w", encoding="utf-8") as f:
        json.dump(
            datos,
            f,
            ensure_ascii=False,
            indent=4,
            default=str
        )

    print(f"{nombre_coleccion}.json exportado correctamente.")

exportar("productos")
exportar("precios")