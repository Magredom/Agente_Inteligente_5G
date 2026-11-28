
import networkx as nx

from grafo import crear_red, construir_grafo_residual
from servicios import crear_servicios


def restaurar_servicios(red, servicios):
    """
    Línea base:
    Restauración secuencial mediante la ruta factible más corta.
    """

    # Ordenar servicios: alta, media y baja
    orden_prioridad = {
        "alta": 3,
        "media": 2,
        "baja": 1
    }

    servicios_ordenados = sorted(
        servicios,
        key=lambda s: orden_prioridad[s["prioridad"]],
        reverse=True
    )

    resultados = []

    # Procesar los servicios uno por uno
    for servicio in servicios_ordenados:

        demanda = servicio["demanda"]

        # Crear una copia temporal para buscar rutas
        red_temporal = red.copy()

        # Excluir enlaces cuya capacidad sea insuficiente
        for u, v, datos in list(red_temporal.edges(data=True)):

            if datos["disponible"] < demanda:
                red_temporal.remove_edge(u, v)

        try:
            # Buscar la ruta más corta
            ruta = nx.shortest_path(
                red_temporal,
                source=servicio["origen"],
                target=servicio["destino"]
            )

            # Reservar ancho de banda en los enlaces utilizados
            for i in range(len(ruta) - 1):

                u = ruta[i]
                v = ruta[i + 1]

                red[u][v]["disponible"] -= demanda

            resultados.append({
                "id": servicio["id"],
                "prioridad": servicio["prioridad"],
                "demanda": demanda,
                "estado": "RESTAURADO",
                "ruta": ruta
            })

        except (nx.NetworkXNoPath, nx.NodeNotFound):

            resultados.append({
                "id": servicio["id"],
                "prioridad": servicio["prioridad"],
                "demanda": demanda,
                "estado": "RECHAZADO",
                "ruta": None
            })

    return resultados, red


def mostrar_resultados(resultados, red):

    print("\n========== RESULTADOS DE LA LINEA BASE ==========")

    restaurados = 0
    rechazados = 0
    capacidad_recuperada = 0

    for resultado in resultados:

        print(f"\nServicio: {resultado['id']}")
        print(f"Prioridad: {resultado['prioridad']}")
        print(f"Demanda: {resultado['demanda']} Mbps")
        print(f"Estado: {resultado['estado']}")

        if resultado["estado"] == "RESTAURADO":

            print("Ruta:", " -> ".join(resultado["ruta"]))

            restaurados += 1
            capacidad_recuperada += resultado["demanda"]

        else:
            print("No existe una ruta factible.")

            rechazados += 1

    total = len(resultados)

    porcentaje = (
        restaurados / total * 100
        if total > 0 else 0
    )

    print("\n========== RESUMEN ==========")
    print("Total de servicios:", total)
    print("Servicios restaurados:", restaurados)
    print("Servicios rechazados:", rechazados)
    print("Porcentaje restaurado:", round(porcentaje, 2), "%")
    print("Capacidad recuperada:", capacidad_recuperada, "Mbps")

    print("\n========== CAPACIDAD FINAL DE ENLACES ==========")

    for u, v, datos in red.edges(data=True):

        print(
            f"{u} - {v}: "
            f"{datos['disponible']} Mbps disponibles"
        )


if __name__ == "__main__":

    # Crear red original
    red = crear_red()

    # Simular falla
    enlaces_afectados = [("A", "B")]

    # Construir red residual
    red_residual = construir_grafo_residual(
        red,
        enlaces_afectados
    )

    # Crear servicios
    servicios = crear_servicios()

    # Ejecutar línea base
    resultados, red_final = restaurar_servicios(
        red_residual,
        servicios
    )

    # Mostrar resultados
    mostrar_resultados(resultados, red_final)
