import pandas as pd

if 'transformer' not in globals():
    from mage_ai.data_preparation.decorators import transformer
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test

SELECTED_COLUMNS = [
    'passenger_count',
    'trip_distance',
    'total_amount',
    'fare_amount',
    'tip_amount',
    'tolls_amount',
    'ride_duration',
    'vendor_id',
    'pu_location_id',
    'do_location_id',
    'payment_type',
    'tpep_pickup_datetime'
]


@transformer
def transform(df, *args, **kwargs):
    """
    Limpia los datos y selecciona solo las columnas necesarias.
    Calcula ride_duration como la diferencia entre tpep_dropoff_datetime y tpep_pickup_datetime.
    """
    df = df.copy()

    df.columns = [columna.lower() for columna in df.columns]

    df = df.drop_duplicates()

    df = df.dropna(how='all')

    for col in df.select_dtypes(include=['object']).columns:
        df[col] = df[col].str.strip()

    # Convertir a datetime para calcular duración
    df['tpep_pickup_datetime'] = pd.to_datetime(df['tpep_pickup_datetime'])
    df['tpep_dropoff_datetime'] = pd.to_datetime(df['tpep_dropoff_datetime'])

    # Calcular duración del viaje en minutos
    df['ride_duration'] = (
        (df['tpep_dropoff_datetime'] - df['tpep_pickup_datetime'])
        .dt.total_seconds() / 60
    ).round(2)

    # Renombear columnas de ubicación si vienen con nombres diferentes
    # podria ser innecesario
    rename_map = {}
    if 'pulocationid' in df.columns:
        rename_map['pulocationid'] = 'pu_location_id'
    if 'dolocationid' in df.columns:
        rename_map['dolocationid'] = 'do_location_id'
    if 'vendorid' in df.columns:
        rename_map['vendorid'] = 'vendor_id'
    if rename_map:
        df = df.rename(columns=rename_map)

    # Convertir FK columns a enteros (nullable)
    for fk_col in ['vendor_id', 'pu_location_id', 'do_location_id', 'payment_type']:
        if fk_col in df.columns:
            df[fk_col] = pd.to_numeric(df[fk_col], errors='coerce').astype('Int64')

    # Seleccionar solo las columnas necesarias para la tabla de hechos
    df = df[[col for col in SELECTED_COLUMNS if col in df.columns]]

    print(f"Clean data shape: {df.shape}")
    print(f"Columns: {list(df.columns)}")

    return df


@test
def test_output(output, *args) -> None:
    assert output is not None, 'The output is undefined'
    assert 'ride_duration' in output.columns, 'ride_duration column is missing'
    assert 'vendor_id' in output.columns, 'vendor_id column is missing'
