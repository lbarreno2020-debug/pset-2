if 'transformer' not in globals():
    from mage_ai.data_preparation.decorators import transformer
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test

import pandas as pd

# Define valid FK values based on your dimension tables
VALID_VENDOR_IDS = [1, 2]
VALID_PAYMENT_TYPES = [1, 2, 3, 4, 5, 6]

@transformer
def transform(data, *args, **kwargs):
    """
    Template code for a transformer block.

    Add more parameters to this function if this block has multiple parent blocks.
    There should be one parameter for each output variable from each parent block.

    Args:
        data: The output from the upstream parent block
        args: The output from any additional upstream blocks (if applicable)

    Returns:
        Anything (e.g. data frame, dictionary, array, int, str, etc.)
    """
    # Lowercase and rename
    data.columns = [c.lower() for c in data.columns]
    data.rename(columns={
        'vendorid': 'vendor_id',
        'ratecodeid': 'rate_code_id',
        'pulocationid': 'pu_location_id',
        'dolocationid': 'do_location_id'
    }, inplace=True)

    # Cast integer columns: coerce errors to NaN, drop rows with NaN, then cast to native int
    int_cols = ['vendor_id', 'rate_code_id', 'pu_location_id', 'do_location_id', 'passenger_count', 'payment_type']
    for col in int_cols:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors='coerce')

    # Drop rows where any integer column is NaN
    existing_int_cols = [col for col in int_cols if col in data.columns]
    data = data.dropna(subset=existing_int_cols)

    # Now safe to cast to native int (no NaN left)
    for col in existing_int_cols:
        data[col] = data[col].astype(int)

    # Cast datetime columns
    datetime_cols = ['tpep_pickup_datetime', 'tpep_dropoff_datetime']
    for col in datetime_cols:
        if col in data.columns:
            data[col] = pd.to_datetime(data[col], errors='coerce')

    # Filter out rows with invalid foreign key values
    before = len(data)

    if 'vendor_id' in data.columns:
        data = data[data['vendor_id'].isin(VALID_VENDOR_IDS)]

    if 'payment_type' in data.columns:
        data = data[data['payment_type'].isin(VALID_PAYMENT_TYPES)]

    # Location IDs: valid range is 1-263 for NYC taxi zones
    if 'pu_location_id' in data.columns:
        data = data[data['pu_location_id'].between(1, 265)]

    if 'do_location_id' in data.columns:
        data = data[data['do_location_id'].between(1, 265)]

    after = len(data)
    print(f"Filtered out {before - after} rows with invalid FK values")

    return data


@test
def test_output(output, *args) -> None:
    """
    Template code for testing the output of the block.
    """
    assert output is not None, 'The output is undefined'
