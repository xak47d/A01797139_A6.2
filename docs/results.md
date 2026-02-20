# Evidencia de ejecución

## Comandos ejecutados

```bash
coverage run -m unittest discover -s tests -v
coverage report -m
flake8 src tests
pylint src tests
```

## Resultados

### `unittest` + cobertura

- Pruebas ejecutadas: `13`
- Pruebas exitosas: `13`
- Cobertura total: `98%`

Desglose:

- `src/reservation_system/__init__.py`: 100%
- `src/reservation_system/models.py`: 100%
- `src/reservation_system/service.py`: 97%
- `src/reservation_system/storage.py`: 100%

### `flake8`

- Resultado: sin errores ni advertencias.

### `pylint`

- Resultado: `10.00/10`.

## Conclusión

La implementación cumple con:

- PEP-8 (validado con `flake8`).
- Ausencia de problemas reportados por `pylint`.
- Cobertura mínima requerida (`>=85%`) con resultado de `98%`.
- Manejo de datos inválidos en archivos con continuidad de ejecución.
