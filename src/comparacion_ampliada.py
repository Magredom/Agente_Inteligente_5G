
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path


# ==================================================
# RUTAS
# ==================================================

CARPETA_PROYECTO = Path(__file__).resolve().parent.parent

CARPETA_RESULTADOS = (
    CARPETA_PROYECTO
    / "data"
    / "resultados"
)

ARCHIVO_RESUMEN = (
    CARPETA_RESULTADOS
    / "experimentos_resumen_ampliados.csv"
)

if not ARCHIVO_RESUMEN.exists():
    raise FileNotFoundError(
        f"No se encontró el archivo: {ARCHIVO_RESUMEN}"
    )


# ==================================================
# CARGAR RESULTADOS EXPERIMENTALES
# ==================================================

datos = pd.read_csv(ARCHIVO_RESUMEN)

if datos.empty:
    raise ValueError("El archivo de resultados está vacío.")

escenarios = ["E1", "E2", "E3", "E4", "E5"]

datos = datos[
    datos["escenario"].isin(escenarios)
].copy()

base = (
    datos[datos["algoritmo"] == "LINEA_BASE"]
    .set_index("escenario")
    .reindex(escenarios)
)

vns = (
    datos[datos["algoritmo"] == "VNS"]
    .set_index("escenario")
    .reindex(escenarios)
)

if base.isnull().all().all() or vns.isnull().all().all():
    raise ValueError(
        "No se encontraron los resultados de ambos algoritmos."
    )

# Verificar que existan las 30 repeticiones por escenario.
for escenario in escenarios:
    if base.loc[escenario, "repeticiones"] != 30:
        raise ValueError(
            f"Línea Base no tiene 30 repeticiones en {escenario}"
        )

    if vns.loc[escenario, "repeticiones"] != 30:
        raise ValueError(
            f"VNS no tiene 30 repeticiones en {escenario}"
        )


# ==================================================
# TABLA COMPARATIVA
# ==================================================

comparacion = pd.DataFrame({
    "escenario": escenarios,

    "servicios_base": base[
        "servicios_restaurados_media"
    ].values,

    "servicios_vns": vns[
        "servicios_restaurados_media"
    ].values,

    "desviacion_servicios_vns": vns[
        "servicios_restaurados_desviacion"
    ].values,

    "capacidad_base_mbps": base[
        "capacidad_recuperada_mbps_media"
    ].values,

    "capacidad_vns_mbps": vns[
        "capacidad_recuperada_mbps_media"
    ].values,

    "desviacion_capacidad_vns": vns[
        "capacidad_recuperada_mbps_desviacion"
    ].values,

    "tiempo_base": base[
        "tiempo_segundos_media"
    ].values,

    "tiempo_vns": vns[
        "tiempo_segundos_media"
    ].values,

    "objetivo_vns": vns[
        "valor_objetivo_medio"
    ].values
})

comparacion["diferencia_servicios"] = (
    comparacion["servicios_vns"]
    - comparacion["servicios_base"]
)

comparacion["diferencia_capacidad_mbps"] = (
    comparacion["capacidad_vns_mbps"]
    - comparacion["capacidad_base_mbps"]
)


print("\n========== COMPARACIÓN EXPERIMENTAL ==========")
print("30 repeticiones por algoritmo y escenario")
print("Total: 300 ejecuciones\n")

print(
    comparacion.round(3).to_string(index=False)
)


# ==================================================
# GUARDAR TABLA
# ==================================================

ARCHIVO_COMPARACION = (
    CARPETA_RESULTADOS
    / "comparacion_experimental_ampliada.csv"
)

comparacion.to_csv(
    ARCHIVO_COMPARACION,
    index=False,
    encoding="utf-8"
)


# ==================================================
# FUNCIÓN PARA GENERAR GRÁFICAS
# ==================================================

def generar_grafica(
    valores_base,
    valores_vns,
    desviacion_vns,
    etiqueta_y,
    titulo,
    nombre_archivo
):

    posiciones = range(len(escenarios))
    ancho = 0.35

    plt.figure(figsize=(10, 5))

    plt.bar(
        [p - ancho / 2 for p in posiciones],
        valores_base,
        width=ancho,
        label="Línea Base"
    )

    plt.bar(
        [p + ancho / 2 for p in posiciones],
        valores_vns,
        width=ancho,
        yerr=desviacion_vns,
        capsize=4,
        label="VNS"
    )

    plt.xticks(list(posiciones), escenarios)
    plt.xlabel("Escenario")
    plt.ylabel(etiqueta_y)
    plt.title(titulo)

    plt.legend()
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        CARPETA_RESULTADOS / nombre_archivo,
        dpi=300
    )

    plt.close()

    print(f"Gráfica generada: {nombre_archivo}")


# ==================================================
# GRÁFICA 1: SERVICIOS RESTAURADOS
# ==================================================

generar_grafica(
    comparacion["servicios_base"],
    comparacion["servicios_vns"],
    comparacion["desviacion_servicios_vns"],
    "Servicios restaurados (promedio)",
    "Promedio de servicios restaurados por algoritmo",
    "servicios_promedio_ampliada.png"
)


# ==================================================
# GRÁFICA 2: CAPACIDAD RECUPERADA
# ==================================================

generar_grafica(
    comparacion["capacidad_base_mbps"],
    comparacion["capacidad_vns_mbps"],
    comparacion["desviacion_capacidad_vns"],
    "Capacidad recuperada (Mbps)",
    "Capacidad promedio recuperada por algoritmo",
    "capacidad_promedio_ampliada.png"
)


# ==================================================
# GRÁFICA 3: TIEMPO DE EJECUCIÓN
# ==================================================

generar_grafica(
    comparacion["tiempo_base"],
    comparacion["tiempo_vns"],
    None,
    "Tiempo promedio (segundos)",
    "Tiempo promedio de ejecución por algoritmo",
    "tiempo_promedio_ampliada.png"
)


# ==================================================
# GRÁFICA 4: VALOR OBJETIVO DE VNS
# ==================================================

plt.figure(figsize=(9, 5))

plt.bar(
    escenarios,
    comparacion["objetivo_vns"],
    label="VNS"
)

plt.xlabel("Escenario")
plt.ylabel("Valor objetivo promedio")
plt.title("Valor objetivo promedio obtenido por VNS")

plt.legend()
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(
    CARPETA_RESULTADOS / "objetivo_vns_ampliada.png",
    dpi=300
)

plt.close()

print("Gráfica generada: objetivo_vns_ampliada.png")


# ==================================================
# RESUMEN DE DIFERENCIAS
# ==================================================

print("\n========== DIFERENCIAS PROMEDIO DE VNS ==========")

for _, fila in comparacion.iterrows():

    print(
        f"{fila['escenario']}: "
        f"{fila['diferencia_servicios']:+.2f} servicios | "
        f"{fila['diferencia_capacidad_mbps']:+.2f} Mbps"
    )

print("\n========== PROCESO COMPLETADO ==========")
print("Tabla:", ARCHIVO_COMPARACION)
