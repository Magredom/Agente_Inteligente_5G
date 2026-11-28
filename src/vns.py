import random
import networkx as nx


# ==========================================================
# 1. GENERACIÓN DE RUTAS POSIBLES
# ==========================================================

def obtener_rutas_posibles(red, servicio):
    """
    Encuentra todas las rutas simples disponibles entre
    el origen y el destino de un servicio.
    """

    try:
        rutas = list(
            nx.all_simple_paths(
                red,
                source=servicio["origen"],
                target=servicio["destino"],
                cutoff=max(1, len(red.nodes) - 1)
            )
        )

        return sorted(rutas, key=lambda ruta: (len(ruta), ruta))

    except (nx.NetworkXNoPath, nx.NodeNotFound):
        return []


# ==========================================================
# 2. COMPROBACIÓN DE FACTIBILIDAD
# ==========================================================

def es_factible(red, servicios, solucion):
    """
    Comprueba que:
    - Las rutas correspondan al origen y destino.
    - Los enlaces utilizados existan en la red disponible.
    - La demanda acumulada no supere la capacidad disponible.
    """

    uso = {}

    for servicio in servicios:

        ruta = solucion.get(servicio["id"])

        if ruta is None:
            continue

        if len(ruta) < 2:
            return False

        if len(ruta) != len(set(ruta)):
            return False

        if ruta[0] != servicio["origen"]:
            return False

        if ruta[-1] != servicio["destino"]:
            return False

        demanda = servicio["demanda"]

        if not isinstance(demanda, (int, float)):
            return False

        if demanda <= 0:
            return False

        for i in range(len(ruta) - 1):

            u, v = ruta[i], ruta[i + 1]

            if not red.has_edge(u, v):
                return False

            if "disponible" not in red[u][v]:
                return False

            enlace = frozenset((u, v))

            uso[enlace] = uso.get(enlace, 0) + demanda

            if uso[enlace] > red[u][v]["disponible"]:
                return False

    return True


# ==========================================================
# 3. FUNCIÓN OBJETIVO
# ==========================================================

def evaluar_solucion(servicios, solucion):
    """
    Evalúa una solución mediante cuatro criterios:

    1. Maximizar la capacidad recuperada ponderada
       por la prioridad.
    2. Maximizar el número de servicios restaurados.
    3. Minimizar el número total de saltos.
    4. Maximizar la capacidad total recuperada.

    La comparación es lexicográfica.
    """

    valor = 0
    restaurados = 0
    capacidad = 0
    saltos = 0

    for servicio in servicios:

        ruta = solucion.get(servicio["id"])

        if ruta is not None:

            restaurados += 1
            capacidad += servicio["demanda"]

            valor += (
                servicio["peso"] * servicio["demanda"]
            )

            saltos += len(ruta) - 1

    return valor, restaurados, -saltos, capacidad


# ==========================================================
# 4. CONSTRUCCIÓN DE LA SOLUCIÓN INICIAL
# ==========================================================

def crear_solucion_inicial(red, servicios, rutas_posibles):
    """
    Construye una solución inicial utilizando una estrategia
    voraz: primero intenta restaurar los servicios prioritarios.
    """

    solucion = {
        servicio["id"]: None
        for servicio in servicios
    }

    ordenados = sorted(
        servicios,
        key=lambda s: (s["peso"], s["demanda"]),
        reverse=True
    )

    for servicio in ordenados:

        identificador = servicio["id"]

        for ruta in rutas_posibles[identificador]:

            solucion[identificador] = ruta

            if es_factible(red, servicios, solucion):
                break

        else:
            solucion[identificador] = None

    return solucion


# ==========================================================
# 5. BÚSQUEDA LOCAL: VECINDAD N1
# ==========================================================

def busqueda_local(red, servicios, solucion, rutas_posibles):
    """
    Explora alternativas cambiando la ruta de un servicio
    a la vez.

    Acepta la mejor modificación que mejore la función objetivo.
    Repite el proceso hasta que no encuentre mejoras.
    """

    solucion_actual = solucion.copy()

    while True:

        mejor_solucion = solucion_actual.copy()

        mejor_valor = evaluar_solucion(
            servicios,
            solucion_actual
        )

        for servicio in servicios:

            identificador = servicio["id"]

            opciones = rutas_posibles[identificador] + [None]

            for ruta in opciones:

                candidato = solucion_actual.copy()

                candidato[identificador] = ruta

                if not es_factible(
                    red,
                    servicios,
                    candidato
                ):
                    continue

                valor = evaluar_solucion(
                    servicios,
                    candidato
                )

                if valor > mejor_valor:

                    mejor_valor = valor
                    mejor_solucion = candidato

        if mejor_valor > evaluar_solucion(
            servicios,
            solucion_actual
        ):

            solucion_actual = mejor_solucion

        else:
            break

    return solucion_actual


# ==========================================================
# 6. PERTURBACIÓN: EXPLORACIÓN DE VECINDADES
# ==========================================================

def perturbar(
    red,
    servicios,
    solucion,
    rutas_posibles,
    intensidad,
    rng
):
    """
    Retira temporalmente varias asignaciones y vuelve
    a intentar restaurarlas por rutas alternativas.

    La intensidad k determina cuántos servicios se modifican.
    """

    nueva_solucion = solucion.copy()

    cantidad = min(intensidad, len(servicios))

    seleccionados = rng.sample(
        servicios,
        cantidad
    )

    # Se liberan las rutas de los servicios seleccionados.
    for servicio in seleccionados:

        nueva_solucion[servicio["id"]] = None

    # Se reinsertan priorizando los servicios más importantes.
    ordenados = sorted(
        seleccionados,
        key=lambda s: (s["peso"], s["demanda"]),
        reverse=True
    )

    for servicio in ordenados:

        identificador = servicio["id"]

        opciones = rutas_posibles[identificador].copy()

        # Se mezclan las rutas para explorar alternativas.
        rng.shuffle(opciones)

        nueva_solucion[identificador] = None

        for ruta in opciones:

            candidato = nueva_solucion.copy()

            candidato[identificador] = ruta

            if es_factible(
                red,
                servicios,
                candidato
            ):

                nueva_solucion = candidato
                break

    return nueva_solucion


# ==========================================================
# 7. ALGORITMO VNS
# ==========================================================

def ejecutar_vns(
    red,
    servicios,
    max_iteraciones=100,
    k_max=3,
    semilla=42
):
    """
    Ejecuta Variable Neighborhood Search.

    Etapas:
    1. Generar solución inicial.
    2. Aplicar búsqueda local.
    3. Perturbar la solución según la vecindad k.
    4. Aplicar búsqueda local a la candidata.
    5. Comparar con la mejor solución.
    6. Reiniciar k si hay mejora o pasar a la siguiente
       vecindad si no hay mejora.

    El proceso continúa hasta alcanzar max_iteraciones.
    """

    if max_iteraciones < 1:
        raise ValueError(
            "max_iteraciones debe ser mayor que cero."
        )

    if k_max < 1:
        raise ValueError(
            "k_max debe ser mayor que cero."
        )

    rng = random.Random(semilla)

    rutas_posibles = {
        servicio["id"]: obtener_rutas_posibles(
            red,
            servicio
        )
        for servicio in servicios
    }

    # Paso 1: solución inicial.
    solucion = crear_solucion_inicial(
        red,
        servicios,
        rutas_posibles
    )

    # Paso 2: optimización inicial.
    solucion = busqueda_local(
        red,
        servicios,
        solucion,
        rutas_posibles
    )

    mejor_solucion = solucion.copy()

    k = 1
    iteracion = 0

    # Paso 3: ciclo principal de VNS.
    while iteracion < max_iteraciones:

        # Exploración de la vecindad k.
        candidata = perturbar(
            red,
            servicios,
            mejor_solucion,
            rutas_posibles,
            k,
            rng
        )

        # Optimización de la candidata.
        candidata = busqueda_local(
            red,
            servicios,
            candidata,
            rutas_posibles
        )

        valor_candidata = evaluar_solucion(
            servicios,
            candidata
        )

        valor_mejor = evaluar_solucion(
            servicios,
            mejor_solucion
        )

        # Criterio de aceptación.
        if valor_candidata > valor_mejor:

            mejor_solucion = candidata.copy()

            # Si encontramos una mejora, volvemos a N1.
            k = 1

        else:

            # Si no mejora, exploramos una vecindad mayor.
            k += 1

            # Al superar k_max, volvemos a N1.
            if k > k_max:
                k = 1

        iteracion += 1

    return (
        mejor_solucion,
        evaluar_solucion(
            servicios,
            mejor_solucion
        )
    )


# ==========================================================
# 8. PRESENTACIÓN DE RESULTADOS
# ==========================================================

def mostrar_resultados_vns(servicios, solucion, valor):

    print(
        "\n========== RESULTADOS DEL ALGORITMO VNS =========="
    )

    for servicio in servicios:

        ruta = solucion.get(servicio["id"])

        print(f"\nServicio: {servicio['id']}")
        print("Prioridad:", servicio["prioridad"])
        print("Demanda:", servicio["demanda"], "Mbps")

        if ruta is not None:

            print("Estado: RESTAURADO")
            print("Ruta:", " -> ".join(ruta))

        else:

            print("Estado: RECHAZADO")
            print("Ruta: No disponible")

    print("\n========== RESUMEN VNS ==========")

    print(
        "Valor de la función objetivo:",
        valor[0]
    )

    print(
        "Servicios restaurados:",
        valor[1]
    )

    print(
        "Saltos totales:",
        -valor[2]
    )

    print(
        "Capacidad recuperada:",
        valor[3],
        "Mbps"
    )


# ==========================================================
# 9. PRUEBA INDIVIDUAL DEL ALGORITMO
# ==========================================================

if __name__ == "__main__":

    from grafo import crear_red, construir_grafo_residual
    from servicios import crear_servicios

    red = crear_red()

    red = construir_grafo_residual(
        red,
        [("A", "B")]
    )

    servicios = crear_servicios()

    solucion, valor = ejecutar_vns(
        red,
        servicios,
        max_iteraciones=100,
        k_max=3,
        semilla=42
    )

    mostrar_resultados_vns(
        servicios,
        solucion,
        valor
    )