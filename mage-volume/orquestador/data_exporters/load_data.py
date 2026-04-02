from mage_ai.settings.repo import get_repo_path
from mage_ai.io.config import ConfigFileLoader
from mage_ai.io.postgres import Postgres
from pandas import DataFrame
from os import path
import math

if 'data_exporter' not in globals():
    from mage_ai.data_preparation.decorators import data_exporter


@data_exporter
def export_data_to_postgres(data: DataFrame, **kwargs) -> None:
    """
    Template for exporting data to a PostgreSQL database.
    Specify your configuration settings in 'io_config.yaml'.

    Docs: https://docs.mage.ai/design/data-loading#postgresql
    """
    schema_name = 'raw'
    table_name = 'ny_taxi_trips'
    config_path = path.join(get_repo_path(), 'io_config.yaml')
    config_profile = 'default'

    chunk_size = 50_000
    num_chunks = math.ceil(len(data) / chunk_size)

    with Postgres.with_config(ConfigFileLoader(config_path, config_profile)) as loader:
        loader.execute(f'CREATE SCHEMA IF NOT EXISTS "{schema_name}";')
        # Truncate table before loading to ensure idempotency
        loader.execute(f'TRUNCATE TABLE "{schema_name}"."{table_name}";')
        for i in range(num_chunks):
            start = i * chunk_size
            end = start + chunk_size
            loader.export(
                data.iloc[start:end],
                schema_name,
                table_name,
                index=False,
                if_exists='append',
            )
