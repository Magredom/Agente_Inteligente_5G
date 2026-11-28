
import networkx as nx
import matplotlib.pyplot as plt


def crear_red():
    """
    Crea una topología de red óptica de ejemplo.
    Cada enlace tiene capacidad y un grupo SRLG.
    """

    red = nx.Graph()

    # Enlaces: nodo inicial, nodo final, capacidad y SRLG
    enlaces = [
        ("A", "B", 100, "SRLG1"),
        ("A", "C", 80, "SRLG2"),
        ("B", "D", 70, "SRLG1"),
        ("C", "D", 100, "SRLG3"),
        ("C", "E", 60, "SRLG2"),
        ("D", "E", 90, "SRLG4"),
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


def construir_grafo_residual(red, enlaces_afectados):
    """
    Construye una copia de la red sin los enlaces afectados.
    """

    grafo_residual = red.copy()

    for origen, destino in enlaces_afectados:
        if grafo_residual.has_edge(origen, destino):
            grafo_residual.remove_edge(origen, destino)

    return grafo_residual


def visualizar_red(red, titulo):
    posiciones = nx.spring_layout(red, seed=42)

    nx.draw(
        red,
        posiciones,
        with_labels=True,
        node_color="lightblue",
        node_size=1500,
        font_size=12
    )

    etiquetas = {
        (u, v): f"{datos['disponible']} Mbps"
        for u, v, datos in red.edges(data=True)
    }

    nx.draw_networkx_edge_labels(
        red,
        posiciones,
        edge_labels=etiquetas
    )

    plt.title(titulo)
    plt.show()


if __name__ == "__main__":

    red = crear_red()

    print("RED ORIGINAL")
    print("Nodos:", red.nodes())
    print("Enlaces:", list(red.edges()))

    visualizar_red(red, "Topología original")

    # Simulamos una falla en el enlace A-B
    enlaces_afectados = [("A", "B")]

    grafo_residual = construir_grafo_residual(
        red,
        enlaces_afectados
    )

    print("\nRED DESPUÉS DE LA FALLA")
    print("Enlaces disponibles:", list(grafo_residual.edges()))

    visualizar_red(
        grafo_residual,
        "Red residual después de la falla"
    )
