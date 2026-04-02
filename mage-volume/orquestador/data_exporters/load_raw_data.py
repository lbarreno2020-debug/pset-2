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
    # Extract year and month from pipeline parameters for idempotency
    year = kwargs.get('year')
    month = kwargs.get('month')
    if year is None or month is None:
        raise ValueError("Both 'year' and 'month' must be provided as pipeline parameters.")

    chunk_size = 50_000
    num_chunks = math.ceil(len(data) / chunk_size)
    try:
        with Postgres.with_config(ConfigFileLoader(config_path, config_profile)) as loader:
            loader.execute(f'CREATE SCHEMA IF NOT EXISTS "{schema_name}";')
            # Delete existing data for the specific year and month to ensure idempotency
            check_table_query = (
                f"SELECT EXISTS ("
                f"SELECT FROM information_schema.tables "
                f"WHERE table_schema = '{schema_name}' "
                f"AND table_name = '{table_name}'"
                f");"
            )

            result = loader.load(check_table_query)
            print(result)
            table_exists = result.iloc[0, 0] if not result.empty else False

            if table_exists:
                delete_query = (
                    f'DELETE FROM "{schema_name}"."{table_name}" '
                    f"WHERE EXTRACT(YEAR FROM tpep_pickup_datetime) = {int(year)} "
                    f"AND EXTRACT(MONTH FROM tpep_pickup_datetime) = {int(month)};"
                )
                print(f"Deleting existing data for {year}-{month:02d} to ensure idempotency.")
                loader.execute(delete_query)

            for i in range(num_chunks):
                start = i * chunk_size
                end = start + chunk_size
                chunk = data.iloc[start:end].copy()
                # Convert pd.NA to None for PostgreSQL compatibility
                chunk = chunk.where(chunk.notna(), None)
                loader.export(
                    chunk,
                    schema_name,
                    table_name,
                    index=False,
                    if_exists='append',
                )

        print(f"Data successfully exported to PostgreSQL in {num_chunks} chunks for {year}-{month:02d}")
        print(200 * '-')

    except Exception as e:
        print(f"An error occurred while exporting data to PostgreSQL: {e}")
        raise
