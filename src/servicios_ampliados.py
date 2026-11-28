
def crear_servicios_ampliados():
    servicios = [
        {
            "id": "S1",
            "origen": "A",
            "destino": "J",
            "demanda": 40,
            "prioridad": "alta",
            "peso": 3
        },
        {
            "id": "S2",
            "origen": "B",
            "destino": "I",
            "demanda": 35,
            "prioridad": "alta",
            "peso": 3
        },
        {
            "id": "S3",
            "origen": "C",
            "destino": "H",
            "demanda": 30,
            "prioridad": "media",
            "peso": 2
        },
        {
            "id": "S4",
            "origen": "A",
            "destino": "G",
            "demanda": 50,
            "prioridad": "media",
            "peso": 2
        },
        {
            "id": "S5",
            "origen": "D",
            "destino": "J",
            "demanda": 45,
            "prioridad": "media",
            "peso": 2
        },
        {
            "id": "S6",
            "origen": "B",
            "destino": "F",
            "demanda": 40,
            "prioridad": "baja",
            "peso": 1
        },
        {
            "id": "S7",
            "origen": "E",
            "destino": "I",
            "demanda": 35,
            "prioridad": "baja",
            "peso": 1
        },
        {
            "id": "S8",
            "origen": "C",
            "destino": "J",
            "demanda": 60,
            "prioridad": "baja",
            "peso": 1
        }
    ]

    return servicios


def mostrar_servicios(servicios):
    print("\n========== SERVICIOS DE LA RED AMPLIADA ==========")

    for servicio in servicios:
        print(
            f"{servicio['id']} | "
            f"{servicio['origen']} -> {servicio['destino']} | "
            f"Demanda: {servicio['demanda']} Mbps | "
            f"Prioridad: {servicio['prioridad']} | "
            f"Peso: {servicio['peso']}"
        )


if __name__ == "__main__":
    servicios = crear_servicios_ampliados()
    mostrar_servicios(servicios)
