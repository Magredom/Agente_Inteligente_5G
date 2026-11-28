
import networkx as nx


def crear_red_ampliada():
    red = nx.Graph()

    # origen, destino, capacidad Mbps, grupo de riesgo
    enlaces = [
        ("A", "B", 100, "SRLG1"),
        ("A", "C", 80, "SRLG2"),
        ("B", "D", 70, "SRLG1"),
        ("B", "E", 90, "SRLG3"),
        ("C", "D", 100, "SRLG4"),
        ("C", "F", 60, "SRLG2"),
        ("D", "E", 80, "SRLG5"),
        ("D", "G", 90, "SRLG6"),
        ("E", "F", 70, "SRLG3"),
        ("E", "H", 100, "SRLG7"),
        ("F", "G", 80, "SRLG8"),
        ("F", "I", 90, "SRLG9"),
        ("G", "H", 70, "SRLG6"),
        ("G", "J", 100, "SRLG10"),
        ("H", "I", 80, "SRLG7"),
        ("I", "J", 90, "SRLG9")
    ]

    for origen, destino, capacidad, srlg in enlaces:
        red.add_edge(
            origen,
            destino,
            capacidad=capacidad,
            disponible=capacidad,
            srlg=srlg
        )

    return red


def mostrar_informacion_red(red):
    print("\n========== TOPOLOGÍA AMPLIADA ==========")

    print("Cantidad de nodos:", red.number_of_nodes())
    print("Cantidad de enlaces:", red.number_of_edges())

    print("\nNodos:")
    print(list(red.nodes()))

    print("\nEnlaces y capacidades:")

    for u, v, datos in red.edges(data=True):
        print(
            f"{u} - {v}: "
            f"{datos['capacidad']} Mbps | "
            f"{datos['srlg']}"
        )


if __name__ == "__main__":
    red = crear_red_ampliada()
    mostrar_informacion_red(red)
