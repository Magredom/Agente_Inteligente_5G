
import csv
import statistics
import time

from pathlib import Path

from evaluacion_ampliada import (
    cargar_escenarios,
    construir_red
)

from linea_base import restaurar_servicios
from vns import ejecutar_vns


# ==========================================
# CONFIGURACIÓN
# ==========================================

CARPETA_PROYECTO = Path(__file__).resolve().parent.parent

CARPETA_RESULTADOS = (
    CARPETA_PROYECTO
    / "data"
    / "resultados"
)

CARPETA_RESULTADOS.mkdir(parents=True, exist_ok=True)

NUM_REPETICIONES = 30
ITERACIONES_VNS = 100
K_MAX = 3
SEMILLA_INICIAL = 42


# ==========================================
# EVALUACIÓN DE LÍNEA BASE
# ==========================================

def ejecutar_linea_base(escenario):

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

    capacidad = sum(
        resultado["demanda"]
        for resultado in resultados
        if resultado["estado"] == "RESTAURADO"
    )

    rechazados = len(servicios) - restaurados

    return {
        "servicios_restaurados": restaurados,
        "servicios_rechazados": rechazados,
        "porcentaje_restaurado": round(
            restaurados / len(servicios) * 100, 2
        ),
        "capacidad_recuperada_mbps": capacidad,
        "tiempo_segundos": tiempo
    }


# ==========================================
# EVALUACIÓN DE VNS
# ==========================================

def ejecutar_algoritmo_vns(escenario, semilla):

    red = construir_red(escenario)
    servicios = escenario["servicios"]

    inicio = time.perf_counter()

    solucion, valor = ejecutar_vns(
        red,
        servicios,
        max_iteraciones=ITERACIONES_VNS,
        k_max=K_MAX,
        semilla=semilla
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
        "servicios_restaurados": restaurados,
        "servicios_rechazados": rechazados,
        "porcentaje_restaurado": round(
            restaurados / len(servicios) * 100, 2
        ),
        "capacidad_recuperada_mbps": capacidad,
        "valor_objetivo": valor[0],
        "tiempo_segundos": tiempo
    }


# ==========================================
# GUARDAR RESULTADOS
# ==========================================


def guardar_csv(nombre_archivo, resultados):

    ruta = CARPETA_RESULTADOS / nombre_archivo

    if not resultados:
        print("No hay resultados para guardar.")
        return

    # Reunir todas las columnas utilizadas
    campos = list(dict.fromkeys(
        campo
        for resultado in resultados
        for campo in resultado.keys()
    ))

    with open(ruta, "w", newline="", encoding="utf-8") as archivo:

        escritor = csv.DictWriter(
            archivo,
            fieldnames=campos,
            extrasaction="ignore"
        )

        escritor.writeheader()
        escritor.writerows(resultados)

    print("\nArchivo guardado:", ruta)



# ==========================================
# CALCULAR ESTADÍSTICAS
# ==========================================

def calcular_estadisticas(resultados):

    resumen = []

    escenarios = sorted(
        set(r["escenario"] for r in resultados)
    )

    algoritmos = ["LINEA_BASE", "VNS"]

    metricas = [
        "servicios_restaurados",
        "capacidad_recuperada_mbps",
        "porcentaje_restaurado",
        "tiempo_segundos"
    ]

    for escenario in escenarios:

        for algoritmo in algoritmos:

            grupo = [
                r for r in resultados
                if r["escenario"] == escenario
                and r["algoritmo"] == algoritmo
            ]

            if not grupo:
                continue

            fila = {
                "escenario": escenario,
                "algoritmo": algoritmo,
                "repeticiones": len(grupo)
            }

            for metrica in metricas:

                valores = [
                    float(r[metrica])
                    for r in grupo
                ]

                fila[f"{metrica}_media"] = round(
                    statistics.mean(valores), 6
                )

                fila[f"{metrica}_desviacion"] = round(
                    statistics.stdev(valores), 6
                ) if len(valores) > 1 else 0

                fila[f"{metrica}_minimo"] = round(
                    min(valores), 6
                )

                fila[f"{metrica}_maximo"] = round(
                    max(valores), 6
                )

            if algoritmo == "VNS":

                objetivos = [
                    float(r["valor_objetivo"])
                    for r in grupo
                ]

                fila["valor_objetivo_medio"] = round(
                    statistics.mean(objetivos), 6
                )

                fila["valor_objetivo_desviacion"] = round(
                    statistics.stdev(objetivos), 6
                ) if len(objetivos) > 1 else 0

            resumen.append(fila)

    return resumen


# ==========================================
# EJECUTAR EXPERIMENTOS
# ==========================================

def ejecutar_experimentos():

    escenarios = cargar_escenarios()

    resultados = []

    total_ejecuciones = (
        len(escenarios)
        * NUM_REPETICIONES
        * 2
    )

    contador = 0

    print("\n==========================================")
    print(" EXPERIMENTOS REPETIDOS - G5")
    print("==========================================")

    print("Escenarios:", len(escenarios))
    print("Repeticiones por algoritmo:", NUM_REPETICIONES)
    print("Total de ejecuciones:", total_ejecuciones)

    for escenario in escenarios:

        print("\n------------------------------------------")
        print(
            f"{escenario['id']}: "
            f"{escenario['nombre']}"
        )
        print("------------------------------------------")

        for repeticion in range(NUM_REPETICIONES):

            # ----------------------------------
            # LÍNEA BASE
            # ----------------------------------

            contador += 1

            resultado_base = ejecutar_linea_base(
                escenario
            )

            resultados.append({
                "escenario": escenario["id"],
                "algoritmo": "LINEA_BASE",
                "repeticion": repeticion + 1,
                "semilla": "",
                **resultado_base
            })

            # ----------------------------------
            # VNS
            # ----------------------------------

            contador += 1

            semilla = SEMILLA_INICIAL + repeticion

            resultado_vns = ejecutar_algoritmo_vns(
                escenario,
                semilla
            )

            resultados.append({
                "escenario": escenario["id"],
                "algoritmo": "VNS",
                "repeticion": repeticion + 1,
                "semilla": semilla,
                **resultado_vns
            })

            print(
                f"Repetición {repeticion + 1:02d}/"
                f"{NUM_REPETICIONES} | "
                f"Progreso: {contador}/{total_ejecuciones} | "
                f"Base: "
                f"{resultado_base['servicios_restaurados']} servicios | "
                f"VNS: "
                f"{resultado_vns['servicios_restaurados']} servicios"
            )

    # ======================================
    # GUARDAR RESULTADOS INDIVIDUALES
    # ======================================

    guardar_csv(
        "experimentos_detallados_ampliados.csv",
        resultados
    )

    # ======================================
    # CALCULAR Y GUARDAR RESUMEN
    # ======================================

    resumen = calcular_estadisticas(resultados)

    guardar_csv(
        "experimentos_resumen_ampliados.csv",
        resumen
    )

    # ======================================
    # MOSTRAR RESUMEN
    # ======================================

    print("\n==========================================")
    print(" RESUMEN ESTADÍSTICO DE LOS EXPERIMENTOS")
    print("==========================================")

    for fila in resumen:

        print(
            f"\nEscenario: {fila['escenario']} | "
            f"Algoritmo: {fila['algoritmo']}"
        )

        print(
            "Promedio de servicios restaurados:",
            fila["servicios_restaurados_media"]
        )

        print(
            "Desviación de servicios restaurados:",
            fila["servicios_restaurados_desviacion"]
        )

        print(
            "Promedio de capacidad recuperada:",
            fila["capacidad_recuperada_mbps_media"],
            "Mbps"
        )

        print(
            "Promedio de tiempo:",
            fila["tiempo_segundos_media"],
            "segundos"
        )

        if fila["algoritmo"] == "VNS":

            print(
                "Promedio del valor objetivo:",
                fila["valor_objetivo_medio"]
            )

    print("\n==========================================")
    print(" EXPERIMENTOS FINALIZADOS")
    print("==========================================")


if __name__ == "__main__":
    ejecutar_experimentos()
