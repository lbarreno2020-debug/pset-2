import io
import pandas as pd
from mage_ai.orchestration.triggers.api import trigger_pipeline
import requests
if 'data_loader' not in globals():
    from mage_ai.data_preparation.decorators import data_loader
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test


@data_loader
def load_data_from_api(*args, **kwargs):
    """
    Executa los dos pipelines: de carga cruda y limpieza de datos.
    Incluye la possibilidad de pasar anos tambien, en teoria sin cargar todos los datos en memoria al mismo tiempo, pero esto no se ha probado.
    """
    results = []
    month = None
    try:
        # solo un ano para ver la terminacion del proceso(como prueba), luego se cambia a 5 meses
        for year in range(2025, 2026):
            for month in range(1, 7):
                trigger_pipeline(
                    'cargar_datos_crudos',
                    variables={'month': month, 'year': year},
                    check_status=True,
                    error_on_failure=True,
                )

                trigger_pipeline(
                    'limpiar_datos',
                    variables={'month': month, 'year': year},
                    check_status=True,
                    error_on_failure=True,
                )
                results.append({'month': month, 'year': year, 'status': 'success'})
    except Exception as e:
        raise RuntimeError(f'Pipeline execution failed at month {month}: {e}')

    return pd.DataFrame(results)


@test
def test_output(output, *args) -> None:
    """
    Template code for testing the output of the block.
    """
    assert output is not None, 'The output is undefined'
