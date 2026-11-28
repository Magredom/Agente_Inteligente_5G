
import json
import time
import csv
import networkx as nx

from pathlib import Path

from linea_base import restaurar_servicios
from vns import ejecutar_vns


# Rutas de los archivos del proyecto
CARPETA_PROYECTO = Path(__file__).resolve().parent.parent

ARCHIVO_DATASET = (
    CARPETA_PROYECTO
    / "data"
    / "escenarios"
    / "dataset_ampliado.json"
)

CARPETA_RESULTADOS = (
    CARPETA_PROYECTO
    / "data"
    / "resultados"
)

CARPETA_RESULTADOS.mkdir(parents=True, exist_ok=True)


def cargar_escenarios():
    with open(ARCHIVO_DATASET, "r", encoding="utf-8") as archivo:
        return json.load(archivo)


def construir_red(escenario):
    red = nx.Graph()

    # Crear los enlaces con sus capacidades.
    for enlace in escenario["enlaces"]:
        red.add_edge(
            enlace["origen"],
            enlace["destino"],
            capacidad=enlace["capacidad"],
            disponible=enlace["capacidad"],
            srlg=enlace["srlg"]
        )

    # Eliminar los enlaces afectados por el fallo.
    for origen, destino in escenario["enlaces_afectados"]:
        if red.has_edge(origen, destino):
            red.remove_edge(origen, destino)

    return red


def evaluar_linea_base(escenario):
    red = construir_red(escenario)
    servicios = escenario["servicios"]

    inicio = time.perf_counter()

    resultados, red = restaurar_servicios(
        red,
        servicios
    )

    tiempo = time.perf_counter() - inicio

    restaurados = sum(
        1 for resultado in resultados
        if resultado["estado"] == "RESTAURADO"
    )

    rechazados = len(servicios) - restaurados

    capacidad = sum(
        resultado["demanda"]
        for resultado in resultados
        if resultado["estado"] == "RESTAURADO"
    )

    return {
        "escenario": escenario["id"],
        "nombre": escenario["nombre"],
        "servicios_restaurados": restaurados,
        "servicios_rechazados": rechazados,
        "porcentaje_restaurado": round(
            restaurados / len(servicios) * 100, 2
        ),
        "capacidad_recuperada_mbps": capacidad,
        "tiempo_segundos": tiempo
    }, resultados


def evaluar_vns(escenario):
    red = construir_red(escenario)
    servicios = escenario["servicios"]

    inicio = time.perf_counter()

    solucion, valor = ejecutar_vns(
        red,
        servicios,
        max_iteraciones=100,
        k_max=3,
        semilla=42
    )

    tiempo = time.perf_counter() - inicio

    restaurados = sum(
        1 for servicio in servicios
        if solucion.get(servicio["id"]) is not None
    )

    rechazados = len(servicios) - restaurados

    capacidad = sum(
        servicio["demanda"]
        for servicio in servicios
        if solucion.get(servicio["id"]) is not None
    )

    return {
        "escenario": escenario["id"],
        "nombre": escenario["nombre"],
        "servicios_restaurados": restaurados,
        "servicios_rechazados": rechazados,
        "porcentaje_restaurado": round(
            restaurados / len(servicios) * 100, 2
        ),
        "capacidad_recuperada_mbps": capacidad,
        "valor_objetivo": valor[0],
        "tiempo_segundos": tiempo
    }, solucion


def guardar_csv(nombre_archivo, resultados):
    ruta = CARPETA_RESULTADOS / nombre_archivo

    with open(ruta, "w", newline="", encoding="utf-8") as archivo:
        campos = resultados[0].keys()

        escritor = csv.DictWriter(
            archivo,
            fieldnames=campos
        )

        escritor.writeheader()
        escritor.writerows(resultados)

    print("\nArchivo guardado:", ruta)


def ejecutar_evaluacion():
    escenarios = cargar_escenarios()

    resultados_base = []
    resultados_vns = []

    print("\n==========================================")
    print(" EVALUACIÓN DE LA RED AMPLIADA - G5")
    print("==========================================")

    for escenario in escenarios:
        print("\n\n##########################################")
        print(
            f"ESCENARIO {escenario['id']}: "
            f"{escenario['nombre']}"
        )
        print("##########################################")

        print("\n--- LÍNEA BASE ---")

        resultado_base, rutas_base = evaluar_linea_base(
            escenario
        )

        resultados_base.append(resultado_base)

        for resultado in rutas_base:
            print(
                f"{resultado['id']}: "
                f"{resultado['estado']} | "
                f"Ruta: {resultado['ruta']}"
            )

        print(
            "Servicios restaurados:",
            resultado_base["servicios_restaurados"]
        )

        print(
            "Capacidad recuperada:",
            resultado_base["capacidad_recuperada_mbps"],
            "Mbps"
        )

        print("\n--- VNS ---")

        resultado_vns, solucion_vns = evaluar_vns(
            escenario
        )

        resultados_vns.append(resultado_vns)

        for servicio in escenario["servicios"]:
            ruta = solucion_vns.get(servicio["id"])

            estado = (
                "RESTAURADO"
                if ruta is not None
                else "RECHAZADO"
            )

            print(
                f"{servicio['id']}: "
                f"{estado} | Ruta: {ruta}"
            )

        print(
            "Servicios restaurados:",
            resultado_vns["servicios_restaurados"]
        )

        print(
            "Capacidad recuperada:",
            resultado_vns["capacidad_recuperada_mbps"],
            "Mbps"
        )

        print(
            "Valor objetivo:",
            resultado_vns["valor_objetivo"]
        )

    guardar_csv(
        "resultados_linea_base_ampliada.csv",
        resultados_base
    )

    guardar_csv(
        "resultados_vns_ampliada.csv",
        resultados_vns
    )

    print("\n==========================================")
    print(" RESUMEN DE LA EVALUACIÓN")
    print("==========================================")

    print("\nLÍNEA BASE")

    for resultado in resultados_base:
        print(
            f"{resultado['escenario']}: "
            f"{resultado['servicios_restaurados']}/8 servicios | "
            f"{resultado['capacidad_recuperada_mbps']} Mbps | "
            f"{resultado['tiempo_segundos']:.6f} s"
        )

    print("\nVNS")

    for resultado in resultados_vns:
        print(
            f"{resultado['escenario']}: "
            f"{resultado['servicios_restaurados']}/8 servicios | "
            f"{resultado['capacidad_recuperada_mbps']} Mbps | "
            f"{resultado['tiempo_segundos']:.6f} s"
        )


if __name__ == "__main__":
    ejecutar_evaluacion()
