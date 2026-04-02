from mage_ai.settings.repo import get_repo_path
from mage_ai.io.config import ConfigFileLoader
from mage_ai.io.postgres import Postgres
from pandas import DataFrame
from os import path
import math

from orquestador.utils.taxi_zone_lookup import get_taxi_zone_lookup

if 'data_exporter' not in globals():
    from mage_ai.data_preparation.decorators import data_exporter


def _build_dim_location_insert(schema: str) -> str:
    """Genera el INSERT para dim_location a partir de taxi_zone_lookup."""
    df = get_taxi_zone_lookup()
    values = []
    for _, row in df.iterrows():
        loc_id = int(row["location_id"])
        borough = row["borough"].replace("'", "''")
        zone = row["zone"].replace("'", "''")
        service_zone = row["service_zone"].replace("'", "''")
        values.append(f"({loc_id}, '{borough}', '{zone}', '{service_zone}')")

    values_str = ",\n".join(values)
    return (
        f'INSERT INTO "{schema}".dim_location (location_id, borough, zone, service_zone)\n'
        f"VALUES {values_str}\n"
        f"ON CONFLICT (location_id) DO NOTHING;"
    )


DIMENSION_TABLES_SQL = """
-- Tabla de dimensión: vendors
CREATE TABLE IF NOT EXISTS "{schema}".dim_vendor (
    vendor_id INTEGER PRIMARY KEY,
    vendor_name VARCHAR(50)
);
INSERT INTO "{schema}".dim_vendor (vendor_id, vendor_name)
VALUES (1, 'Creative Mobile Technologies'), (2, 'VeriFone Inc.')
ON CONFLICT (vendor_id) DO NOTHING;

-- Tabla de dimensión: payment_type
CREATE TABLE IF NOT EXISTS "{schema}".dim_payment_type (
    payment_type INTEGER PRIMARY KEY,
    description VARCHAR(50)
);
INSERT INTO "{schema}".dim_payment_type (payment_type, description)
VALUES (1, 'Credit card'), (2, 'Cash'), (3, 'No charge'), (4, 'Dispute'), (5, 'Unknown'), (6, 'Voided trip')
ON CONFLICT (payment_type) DO NOTHING;

-- Tabla de dimensión: locations (pickup y dropoff comparten la misma)
CREATE TABLE IF NOT EXISTS "{schema}".dim_location (
    location_id INTEGER PRIMARY KEY,
    borough VARCHAR(100),
    zone VARCHAR(200),
    service_zone VARCHAR(50)
);
"""

FK_CONSTRAINTS = [
    """
    DO $$ BEGIN
        IF NOT EXISTS (
            SELECT 1 FROM information_schema.table_constraints
            WHERE constraint_name = 'fk_vendor_id' AND table_schema = '{schema}'
        ) THEN
            ALTER TABLE "{schema}"."{table}"
                ADD CONSTRAINT fk_vendor_id
                FOREIGN KEY (vendor_id) REFERENCES "{schema}".dim_vendor(vendor_id);
        END IF;
    END $$;
    """,
    """
    DO $$ BEGIN
        IF NOT EXISTS (
            SELECT 1 FROM information_schema.table_constraints
            WHERE constraint_name = 'fk_payment_type' AND table_schema = '{schema}'
        ) THEN
            ALTER TABLE "{schema}"."{table}"
                ADD CONSTRAINT fk_payment_type
                FOREIGN KEY (payment_type) REFERENCES "{schema}".dim_payment_type(payment_type);
        END IF;
    END $$;
    """,
    """
    DO $$ BEGIN
        IF NOT EXISTS (
            SELECT 1 FROM information_schema.table_constraints
            WHERE constraint_name = 'fk_pu_location_id' AND table_schema = '{schema}'
        ) THEN
            ALTER TABLE "{schema}"."{table}"
                ADD CONSTRAINT fk_pu_location_id
                FOREIGN KEY (pu_location_id) REFERENCES "{schema}".dim_location(location_id);
        END IF;
    END $$;
    """,
    """
    DO $$ BEGIN
        IF NOT EXISTS (
            SELECT 1 FROM information_schema.table_constraints
            WHERE constraint_name = 'fk_do_location_id' AND table_schema = '{schema}'
        ) THEN
            ALTER TABLE "{schema}"."{table}"
                ADD CONSTRAINT fk_do_location_id
                FOREIGN KEY (do_location_id) REFERENCES "{schema}".dim_location(location_id);
        END IF;
    END $$;
    """,
]


@data_exporter
def export_data_to_postgres(data: DataFrame, **kwargs) -> None:
    """
    Template for exporting data to a PostgreSQL database.
    Specify your configuration settings in 'io_config.yaml'.

    Docs: https://docs.mage.ai/design/data-loading#postgresql
    """
    schema_name = 'clean'
    table_name = 'facts_ny_taxi_trips'
    config_path = path.join(get_repo_path(), 'io_config.yaml')
    config_profile = 'default'

    chunk_size = 250_000
    num_chunks = math.ceil(len(data) / chunk_size)

    year = kwargs.get('year')
    month = kwargs.get('month')

    with Postgres.with_config(ConfigFileLoader(config_path, config_profile)) as loader:
        loader.execute(f'CREATE SCHEMA IF NOT EXISTS "{schema_name}";')

        # Crear tablas de dimensión antes de cargar datos
        dim_sql = DIMENSION_TABLES_SQL.format(schema=schema_name)
        for statement in dim_sql.split(';'):
            statement = statement.strip()
            if statement:
                loader.execute(statement + ';')

        # Insertar datos de taxi_zone_lookup en dim_location
        dim_location_insert = _build_dim_location_insert(schema_name)
        loader.execute(dim_location_insert)

        # delete when data already existe to make it idempotent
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
            loader.export(
                data.iloc[start:end],
                schema_name,
                table_name,
                index=False,
                if_exists='append',
            )

        # Crear foreign keys después de que la tabla principal exista
        for fk_statement in FK_CONSTRAINTS:
            sql = fk_statement.format(schema=schema_name, table=table_name)
            loader.execute(sql)
            loader.commit()

        # Verify FK constraints were created
        verify_sql = (
            f"SELECT constraint_name, constraint_type "
            f"FROM information_schema.table_constraints "
            f"WHERE table_schema = '{schema_name}' "
            f"AND table_name = '{table_name}' "
            f"AND constraint_type = 'FOREIGN KEY';"
        )
        fk_result = loader.load(verify_sql)
        print(f"Foreign key constraints on {schema_name}.{table_name}: {fk_result}")

    print(f"Data successfully clean and exported to PostgreSQL in {num_chunks} chunks for {year}-{month:02d}.")
    print("Dimension tables (with taxi zone lookup data) and foreign keys created/verified.")


#
# def table_has_data(loader):
#     query = "SELECT COUNT(*) FROM raw.ny_taxi_trips"
#     loader.execute(query)
#     count = loader.fetchone()[0]
#     return count > 0
#
# if table_has_data():
#     print("Data already loaded, skipping")
# else:
#     load_data()