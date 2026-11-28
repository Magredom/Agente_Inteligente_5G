
import json
from pathlib import Path

from grafo_ampliado import crear_red_ampliada
from servicios_ampliados import crear_servicios_ampliados


def crear_escenarios_ampliados():
    red = crear_red_ampliada()
    servicios = crear_servicios_ampliados()

    # Guardamos la información original de los enlaces.
    enlaces_originales = []

    for origen, destino, datos in red.edges(data=True):
        enlaces_originales.append({
            "origen": origen,
            "destino": destino,
            "capacidad": datos["capacidad"],
            "srlg": datos["srlg"]
        })

    escenarios = []

    # Función para construir cada escenario.
    def agregar_escenario(
        identificador,
        nombre,
        descripcion,
        enlaces_afectados,
        reducciones=None
    ):
        reducciones = reducciones or {}

        enlaces_escenario = []

        for enlace in enlaces_originales:
            origen = enlace["origen"]
            destino = enlace["destino"]

            clave = tuple(sorted((origen, destino)))
            capacidad = reducciones.get(
                clave,
                enlace["capacidad"]
            )

            enlaces_escenario.append({
                "origen": origen,
                "destino": destino,
                "capacidad": capacidad,
                "srlg": enlace["srlg"]
            })

        escenarios.append({
            "id": identificador,
            "nombre": nombre,
            "descripcion": descripcion,
            "enlaces_afectados": enlaces_afectados,
            "enlaces": enlaces_escenario,
            "servicios": servicios
        })

    # E1: fallo de un enlace.
    agregar_escenario(
        "E1",
        "Fallo individual",
        "Fallo del enlace A-B.",
        [["A", "B"]]
    )

    # E2: fallo correlacionado de un grupo SRLG.
    enlaces_srlg1 = [
        [enlace["origen"], enlace["destino"]]
        for enlace in enlaces_originales
        if enlace["srlg"] == "SRLG1"
    ]

    agregar_escenario(
        "E2",
        "Fallo correlacionado",
        "Fallo de todos los enlaces pertenecientes al SRLG1.",
        enlaces_srlg1
    )

    # E3: fallo individual y reducción de capacidades.
    agregar_escenario(
        "E3",
        "Fallo y capacidad reducida",
        "Fallo A-B y reducción de capacidad en varios enlaces.",
        [["A", "B"]],
        {
            ("A", "C"): 60,
            ("C", "D"): 65,
            ("D", "G"): 40,
            ("G", "J"): 60,
            ("E", "H"): 45,
            ("H", "I"): 40
        }
    )

    # E4: dos fallos simultáneos en grupos de riesgo diferentes.
    agregar_escenario(
        "E4",
        "Fallos simultáneos",
        "Fallo simultáneo de A-C y E-H.",
        [
            ["A", "C"],
            ["E", "H"]
        ]
    )

    # E5: fallo y condiciones de capacidad más restrictivas.
    agregar_escenario(
        "E5",
        "Congestión y fallo",
        "Fallo B-D y reducción de capacidad en varios enlaces.",
        [["B", "D"]],
        {
            ("B", "E"): 40,
            ("C", "F"): 35,
            ("D", "G"): 45,
            ("E", "F"): 35,
            ("F", "G"): 45,
            ("G", "J"): 50
        }
    )

    return escenarios


def guardar_dataset(escenarios):
    # Ubicación del proyecto, independientemente del directorio de ejecución.
    carpeta = (
        Path(__file__).resolve().parent.parent
        / "data"
        / "escenarios"
    )

    carpeta.mkdir(parents=True, exist_ok=True)

    archivo = carpeta / "dataset_ampliado.json"

    with open(archivo, "w", encoding="utf-8") as f:
        json.dump(
            escenarios,
            f,
            indent=4,
            ensure_ascii=False
        )

    print("\n========== DATASET AMPLIADO GENERADO ==========")
    print("Cantidad de escenarios:", len(escenarios))
    print("Archivo guardado en:", archivo)

    for escenario in escenarios:
        print(
            f"\n{escenario['id']} - {escenario['nombre']}"
        )
        print(
            "Enlaces afectados:",
            escenario["enlaces_afectados"]
        )
        print(
            "Cantidad de enlaces:",
            len(escenario["enlaces"])
        )
        print(
            "Cantidad de servicios:",
            len(escenario["servicios"])
        )


if __name__ == "__main__":
    escenarios = crear_escenarios_ampliados()
    guardar_dataset(escenarios)
