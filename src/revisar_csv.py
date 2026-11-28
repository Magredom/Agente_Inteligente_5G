
import pandas as pd
from pathlib import Path

CARPETA_PROYECTO = Path(__file__).resolve().parent.parent
CARPETA_RESULTADOS = CARPETA_PROYECTO / "data" / "resultados"

archivos = [
    "experimentos_detallados_ampliados.csv",
    "experimentos_resumen_ampliados.csv",
    "resultados_linea_base_ampliada.csv",
    "resultados_vns_ampliada.csv"
]

for nombre in archivos:
    ruta = CARPETA_RESULTADOS / nombre

    print("\n" + "=" * 60)
    print("ARCHIVO:", nombre)

    if ruta.exists():
        df = pd.read_csv(ruta)

        print("Columnas:")
        print(df.columns.tolist())

        print("\nPrimeras cinco filas:")
        print(df.head().to_string(index=False))

        print("\nCantidad de registros:", len(df))
    else:
        print("EL ARCHIVO NO EXISTE")
