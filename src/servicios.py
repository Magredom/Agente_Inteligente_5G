
import networkx as nx

from grafo import crear_red, construir_grafo_residual


def crear_servicios():
    """
    Define los servicios que necesitan restauración.
    """

    servicios = [
        {
            "id": "S1",
            "origen": "A",
            "destino": "E",
            "demanda": 50,
            "prioridad": "alta",
            "peso": 3
        },
        {
            "id": "S2",
            "origen": "B",
            "destino": "E",
            "demanda": 40,
            "prioridad": "media",
            "peso": 2
        },
        {
            "id": "S3",
            "origen": "A",
            "destino": "D",
            "demanda": 70,
            "prioridad": "baja",
            "peso": 1
        }
    ]

    return servicios


def buscar_ruta_factible(red, servicio):
    """
    Busca una ruta que tenga capacidad suficiente
    para transportar el servicio.
    """

    red_temporal = red.copy()

    demanda = servicio["demanda"]

    # Excluir enlaces que no tienen capacidad suficiente
    for u, v, datos in list(red_temporal.edges(data=True)):

        if datos["disponible"] < demanda:
            red_temporal.remove_edge(u, v)

    try:
        ruta = nx.shortest_path(
            red_temporal,
            source=servicio["origen"],
            target=servicio["destino"]
        )

        return ruta

    except nx.NetworkXNoPath:
        return None

    except nx.NodeNotFound:
        return None


if __name__ == "__main__":

    # Crear la red original
    red = crear_red()

    # Simular una falla
    enlaces_afectados = [("A", "B")]

    # Construir la red residual
    red_residual = construir_grafo_residual(
        red,
        enlaces_afectados
    )

    # Crear servicios
    servicios = crear_servicios()

    print("\n===== SERVICIOS POR RESTAURAR =====")

    for servicio in servicios:

        print(
            f"\nServicio: {servicio['id']}"
            f"\nOrigen: {servicio['origen']}"
            f"\nDestino: {servicio['destino']}"
            f"\nDemanda: {servicio['demanda']} Mbps"
            f"\nPrioridad: {servicio['prioridad']}"
        )

        ruta = buscar_ruta_factible(
            red_residual,
            servicio
        )

        if ruta:
            print("Ruta alternativa encontrada:", " -> ".join(ruta))
        else:
            print("No se encontró una ruta factible.")
