
# Agente Inteligente G5

## Descripción

Agente inteligente para la restauración de servicios
de red ante fallas de conectividad.

El proyecto utiliza Variable Neighborhood Search (VNS)
como metaheurística para buscar rutas alternativas
que permitan recuperar los servicios afectados.

## Objetivo

Encontrar soluciones de restauración que maximicen
la capacidad recuperada ponderada por prioridad,
respetando las capacidades disponibles de los enlaces.

## Arquitectura

- Construcción de topología.
- Definición de servicios.
- Detección y simulación de fallas.
- Algoritmo de línea base.
- Algoritmo VNS.
- Validación de soluciones.
- Evaluación experimental.
- Comparación de algoritmos.

## Metaheurística

Variable Neighborhood Search (VNS).

## Tecnologías

- Python
- NetworkX
- JSON
- CSV
- Matplotlib

## Ejecución

Desde la raíz del proyecto:

```bash
python main.py
```

## Datos

Los escenarios se almacenan en:

data/escenarios/

Los resultados experimentales se almacenan en:

data/resultados/

## Integración futura

Se contempla la comunicación con OpenDaylight
mediante una API REST para recibir información
de la topología, procesar fallas y entregar
propuestas de restauración.
