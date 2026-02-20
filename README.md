# A01797139 - Actividad 6.2

Repositorio con la implementación en Python del ejercicio de programación:
**Reservation System**.

## Requisitos

- Python 3.11+ (probado en Python 3.14)
- `pip`

## Instalación

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Estructura

- `src/reservation_system/`: implementación del sistema.
- `tests/`: pruebas unitarias con `unittest`.
- `data/`: archivos de datos para pruebas manuales.
- `docs/results.md`: evidencia de ejecución y resultados.

## Ejecutar pruebas

```bash
source .venv/bin/activate
coverage run -m unittest discover -s tests -v
coverage report -m
```

## Ejecutar análisis estático

```bash
source .venv/bin/activate
flake8 src tests
pylint src tests
```

