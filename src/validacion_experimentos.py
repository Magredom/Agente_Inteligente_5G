import csv
from pathlib import Path
from collections import defaultdict

from evaluacion_ampliada import cargar_escenarios, construir_red
from vns import ejecutar_vns


# Configuración
CARPETA_PROYECTO = Path(__file__).resolve().parent.parent
CARPETA_RESULTADOS = CARPETA_PROYECTO / "data" / "resultados"

ARCHIVO_SALIDA = (
    CARPETA_RESULTADOS / "validacion_30_ejecuciones.csv"
)

SEMILLAS = range(42, 72)  # 30 ejecuciones: 42 hasta 71


def validar_solucion(red, servicios, solucion):
    """
    Comprueba que las rutas de la solución VNS cumplan
    las restricciones de conectividad y capacidad.
    """

    errores = []
    demanda_por_enlace = defaultdict(float)

    servicios_restaurados = 0

    for servicio in servicios:

        id_servicio = servicio["id"]
        origen = servicio["origen"]
        destino = servicio["destino"]
        demanda = servicio["demanda"]

        ruta = solucion.get(id_servicio)

        # Servicio rechazado
        if ruta is None:
            continue

        servicios_restaurados += 1

        # Comprobar que la ruta tenga al menos dos nodos
        if not isinstance(ruta, (list, tuple)) or len(ruta) < 2:
            errores.append(
                f"{id_servicio}: ruta vacía o inválida"
            )
            continue

        # Comprobar origen y destino
        if ruta[0] != origen or ruta[-1] != destino:
            errores.append(
                f"{id_servicio}: origen o destino incorrecto"
            )
            continue

        # Comprobar que no existan nodos repetidos
        if len(ruta) != len(set(ruta)):
            errores.append(
                f"{id_servicio}: la ruta contiene nodos repetidos"
            )
            continue

        ruta_valida = True

        # Comprobar disponibilidad de los enlaces
        for i in range(len(ruta) - 1):

            u = ruta[i]
            v = ruta[i + 1]

            if not red.has_edge(u, v):
                errores.append(
                    f"{id_servicio}: utiliza enlace no disponible {u}-{v}"
                )
                ruta_valida = False

        if not ruta_valida:
            continue

        # Acumular demanda por enlace
        for i in range(len(ruta) - 1):

            u = ruta[i]
            v = ruta[i + 1]

            enlace = frozenset((u, v))
            demanda_por_enlace[enlace] += demanda

    # Comprobar capacidad acumulada de cada enlace
    for enlace, demanda_total in demanda_por_enlace.items():

        u, v = tuple(enlace)

        capacidad = red[u][v]["capacidad"]

        if demanda_total > capacidad:
            errores.append(
                f"Enlace {u}-{v}: demanda {demanda_total} Mbps "
                f"supera capacidad {capacidad} Mbps"
            )

    return servicios_restaurados, errores


def ejecutar_validacion():

    escenarios = cargar_escenarios()

    resultados = []

    total_ejecuciones = 0
    total_correctas = 0
    total_incorrectas = 0

    print("\nVALIDACIÓN DE LAS 30 EJECUCIONES DE VNS")
    print("=" * 55)

    for escenario in escenarios:

        id_escenario = escenario["id"]

        print(f"\nEscenario: {id_escenario}")
        print("-" * 45)

        for semilla in SEMILLAS:

            total_ejecuciones += 1

            # Construir la red del escenario
            red = construir_red(escenario)

            # Obtener servicios
            servicios = escenario["servicios"]

            # Ejecutar VNS con una semilla diferente
            solucion, objetivo = ejecutar_vns(
                red,
                servicios,
                max_iteraciones=100,
                k_max=3,
                semilla=semilla
            )

            # Validar la solución obtenida
            cantidad_restaurada, errores = validar_solucion(
                red,
                servicios,
                solucion
            )

            estado = "CORRECTA" if not errores else "INCORRECTA"

            if not errores:
                total_correctas += 1
            else:
                total_incorrectas += 1

            resultados.append({
                "escenario": id_escenario,
                "semilla": semilla,
                "estado": estado,
                "servicios_restaurados": cantidad_restaurada,
                "cantidad_errores": len(errores),
                "errores": " | ".join(errores),
                "valor_objetivo": str(objetivo)
            })

            print(
                f"Semilla {semilla}: {estado} | "
                f"Servicios restaurados: {cantidad_restaurada} | "
                f"Errores: {len(errores)}"
            )

    # Guardar resultados
    CARPETA_RESULTADOS.mkdir(parents=True, exist_ok=True)

    with open(
        ARCHIVO_SALIDA,
        "w",
        newline="",
        encoding="utf-8"
    ) as archivo:

        campos = [
            "escenario",
            "semilla",
            "estado",
            "servicios_restaurados",
            "cantidad_errores",
            "errores",
            "valor_objetivo"
        ]

        escritor = csv.DictWriter(
            archivo,
            fieldnames=campos
        )

        escritor.writeheader()
        escritor.writerows(resultados)

    # Resumen final
    porcentaje = (
        total_correctas / total_ejecuciones * 100
        if total_ejecuciones > 0 else 0
    )

    print("\nRESUMEN GENERAL")
    print("=" * 55)
    print(f"Total de ejecuciones: {total_ejecuciones}")
    print(f"Ejecuciones correctas: {total_correctas}")
    print(f"Ejecuciones incorrectas: {total_incorrectas}")
    print(f"Porcentaje de validación: {porcentaje:.2f}%")

    print("\nArchivo generado:")
    print(ARCHIVO_SALIDA)


if __name__ == "__main__":
    ejecutar_validacion()