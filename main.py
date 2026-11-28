
from pathlib import Path
import sys
import time

# Permitir importar los módulos de src
CARPETA_PROYECTO = Path(__file__).resolve().parent
CARPETA_SRC = CARPETA_PROYECTO / "src"

sys.path.insert(0, str(CARPETA_SRC))

from evaluacion_ampliada import cargar_escenarios, construir_red
from vns import ejecutar_vns, es_factible


def ejecutar_agente(identificador_escenario="E5"):

    print("\n==========================================")
    print("          AGENTE INTELIGENTE G5")
    print("     RESTAURACIÓN DE SERVICIOS DE RED")
    print("==========================================")

    # 1. Cargar los escenarios oficiales
    escenarios = cargar_escenarios()

    escenario = next(
        (
            e for e in escenarios
            if e["id"] == identificador_escenario
        ),
        None
    )

    if escenario is None:
        raise ValueError(
            f"No se encontró el escenario {identificador_escenario}"
        )

    servicios = escenario["servicios"]

    # 2. Construir el grafo residual
    red = construir_red(escenario)

    print(f"\nEscenario: {escenario['id']} - {escenario['nombre']}")

    print("\nEnlaces afectados:")
    for enlace in escenario["enlaces_afectados"]:
        print(f"  {enlace[0]} - {enlace[1]}")

    print("\nEstado del grafo residual:")
    print("  Nodos:", red.number_of_nodes())
    print("  Enlaces disponibles:", red.number_of_edges())

    # 3. Mostrar servicios y prioridades
    print("\nServicios que debe atender el agente:")

    for servicio in servicios:
        print(
            f"  {servicio['id']} | "
            f"{servicio['origen']} -> {servicio['destino']} | "
            f"{servicio['demanda']} Mbps | "
            f"Prioridad: {servicio['prioridad']}"
        )

    # 4. Ejecutar VNS
    print("\nEjecutando algoritmo VNS...")

    inicio = time.perf_counter()

    solucion, valor = ejecutar_vns(
        red,
        servicios,
        max_iteraciones=100,
        k_max=3,
        semilla=42
    )

    tiempo = time.perf_counter() - inicio

    # 5. Validar solución
    valida = es_factible(
        red,
        servicios,
        solucion
    )

    # 6. Mostrar resultados
    restaurados = 0
    capacidad_recuperada = 0

    print("\n========== RESULTADOS DEL AGENTE ==========")

    for servicio in servicios:

        ruta = solucion.get(servicio["id"])

        if ruta is not None:
            estado = "RESTAURADO"
            restaurados += 1
            capacidad_recuperada += servicio["demanda"]
            ruta_texto = " -> ".join(ruta)
        else:
            estado = "NO RESTAURADO"
            ruta_texto = "Sin ruta disponible"

        print(
            f"\n{servicio['id']} | "
            f"Prioridad: {servicio['prioridad']} | "
            f"Estado: {estado}"
        )
        print("Ruta:", ruta_texto)

    print("\n========== RESUMEN ==========")
    print(f"Servicios restaurados: {restaurados}/{len(servicios)}")
    print(f"Capacidad recuperada: {capacidad_recuperada} Mbps")
    print("Valor objetivo:", valor)
    print(f"Tiempo de ejecución: {tiempo:.6f} segundos")
    print("Solución factible:", valida)

    if not valida:
        raise RuntimeError(
            "El agente produjo una solución que no cumple las restricciones."
        )

    print("\nAGENTE G5: EJECUCIÓN FINALIZADA CORRECTAMENTE")

    return solucion


def main():
    ejecutar_agente("E5")


if __name__ == "__main__":
    main()
