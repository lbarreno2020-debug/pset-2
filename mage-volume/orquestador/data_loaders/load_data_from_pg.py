import io
import pandas as pd
from os import path
import requests
if 'data_loader' not in globals():
    from mage_ai.data_preparation.decorators import data_loader
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test
from mage_ai.settings.repo import get_repo_path
from mage_ai.io.config import ConfigFileLoader
from mage_ai.io.postgres import Postgres
import requests

@data_loader
def load_data_from_api(*args, **kwargs):
    """
    Template for loading data from API
    """
    config_path = path.join(get_repo_path(), 'io_config.yaml')
    config_profile = 'default'

    schema = 'raw'
    table_name = 'ny_taxi_trips'
    chunk_size = 250_000
    year = kwargs['year']
    month = kwargs['month']

    # query = f"SELECT * FROM {schema}.{table_name} LIMIT 100"
    query = f'SELECT * FROM "{schema}"."{table_name}" WHERE EXTRACT(YEAR FROM tpep_pickup_datetime) = {year} AND EXTRACT(MONTH FROM tpep_pickup_datetime) = {month}'

    result = pd.DataFrame()

    with Postgres.with_config(ConfigFileLoader(config_path, config_profile)) as loader:
        for chunk in loader.load(query, chunksize=chunk_size):
            print(f"Loaded chunk with {len(chunk)} rows")
            result = pd.concat([result, chunk], ignore_index=True)

    print(f'Finished loading data for cleanup year={year} month={month}')

    return result


@test
def test_output(output, *args) -> None:
    """
    Template code for testing the output of the block.
    """
    assert output is not None, 'The output is undefined'
