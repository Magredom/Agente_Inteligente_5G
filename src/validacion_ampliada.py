
import json
import networkx as nx

from pathlib import Path

from linea_base import restaurar_servicios
from vns import ejecutar_vns


CARPETA_PROYECTO = Path(__file__).resolve().parent.parent

ARCHIVO_DATASET = (
    CARPETA_PROYECTO
    / "data"
    / "escenarios"
    / "dataset_ampliado.json"
)


def cargar_escenarios():
    with open(ARCHIVO_DATASET, "r", encoding="utf-8") as archivo:
        return json.load(archivo)


def construir_red(escenario):
    red = nx.Graph()

    for enlace in escenario["enlaces"]:
        red.add_edge(
            enlace["origen"],
            enlace["destino"],
            capacidad=enlace["capacidad"],
            disponible=enlace["capacidad"],
            srlg=enlace["srlg"]
        )

    for origen, destino in escenario["enlaces_afectados"]:
        if red.has_edge(origen, destino):
            red.remove_edge(origen, destino)

    return red


def validar_solucion(red_original, servicios, solucion, nombre_algoritmo):
    errores = []

    # Acumulador de demanda por enlace.
    cargas = {}

    for servicio in servicios:
        identificador = servicio["id"]
        ruta = solucion.get(identificador)

        # Un servicio rechazado no necesita validación de ruta.
        if ruta is None:
            continue

        # Comprobar origen y destino.
        if (
            ruta[0] != servicio["origen"]
            or ruta[-1] != servicio["destino"]
        ):
            errores.append(
                f"{identificador}: origen o destino incorrecto."
            )
            continue

        # Comprobar que la ruta no repita nodos.
        if len(ruta) != len(set(ruta)):
            errores.append(
                f"{identificador}: la ruta contiene nodos repetidos."
            )

        # Comprobar enlaces y acumular demanda.
        for i in range(len(ruta) - 1):
            u = ruta[i]
            v = ruta[i + 1]

            if not red_original.has_edge(u, v):
                errores.append(
                    f"{identificador}: utiliza el enlace inexistente "
                    f"{u}-{v}."
                )
                continue

            clave = tuple(sorted((u, v)))

            cargas[clave] = (
                cargas.get(clave, 0) + servicio["demanda"]
            )

    # Comprobar capacidad acumulada.
    for (u, v), demanda_total in cargas.items():
        capacidad = red_original[u][v]["capacidad"]

        if demanda_total > capacidad:
            errores.append(
                f"Enlace {u}-{v}: demanda {demanda_total} Mbps "
                f"supera capacidad {capacidad} Mbps."
            )

    if errores:
        print(f"\n{nombre_algoritmo}: SE ENCONTRARON ERRORES")

        for error in errores:
            print(" -", error)

        return False

    print(f"{nombre_algoritmo}: TODAS LAS RESTRICCIONES SE CUMPLEN")
    return True


def ejecutar_validacion():
    escenarios = cargar_escenarios()

    total_correctos = 0
    total_errores = 0

    print("\n==========================================")
    print(" VALIDACIÓN DE LA RED AMPLIADA - G5")
    print("==========================================")

    for escenario in escenarios:
        print(
            f"\n========== {escenario['id']}: "
            f"{escenario['nombre']} =========="
        )

        servicios = escenario["servicios"]

        # Grafo residual sin modificar para validar capacidades.
        red_residual = construir_red(escenario)

        # Validar línea base.
        red_base = red_residual.copy()

        resultados_base, _ = restaurar_servicios(
            red_base,
            servicios
        )

        solucion_base = {
            resultado["id"]: resultado["ruta"]
            for resultado in resultados_base
        }

        correcto = validar_solucion(
            red_residual,
            servicios,
            solucion_base,
            "LÍNEA BASE"
        )

        if correcto:
            total_correctos += 1
        else:
            total_errores += 1

        # Validar VNS.
        solucion_vns, valor = ejecutar_vns(
            red_residual.copy(),
            servicios,
            max_iteraciones=100,
            k_max=3,
            semilla=42
        )

        correcto = validar_solucion(
            red_residual,
            servicios,
            solucion_vns,
            "VNS"
        )

        if correcto:
            total_correctos += 1
        else:
            total_errores += 1

    print("\n==========================================")
    print(" RESUMEN DE VALIDACIÓN")
    print("==========================================")
    print("Soluciones correctas:", total_correctos)
    print("Soluciones con errores:", total_errores)

    if total_errores == 0:
        print("\nVALIDACIÓN SUPERADA")
    else:
        print("\nVALIDACIÓN NO SUPERADA")


if __name__ == "__main__":
    ejecutar_validacion()
