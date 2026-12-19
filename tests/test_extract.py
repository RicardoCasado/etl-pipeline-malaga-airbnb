
import pytest

from src.extract import get_csv_columns, get_csv_path


@pytest.mark.parametrize(
    "dataset_name, expected_columns",
    [
        ("listings", 90),
        ("calendar", 5),
        ("reviews", 6),
        ("neighbourhoods", 2),
    ],
)
def test_csv_column_count(dataset_name, expected_columns):
    """Verify the expected number of source columns."""

    columns = get_csv_columns(dataset_name)

    assert len(columns) == expected_columns


def test_unknown_dataset():
    """Reject unknown dataset names."""

    with pytest.raises(ValueError):
        get_csv_path("unknown_dataset")


def test_csv_columns_are_unique():
    """Verify column names are unique and nonempty."""

    for dataset_name in [
        "listings",
        "calendar",
        "reviews",
        "neighbourhoods",
    ]:
        columns = get_csv_columns(dataset_name)

        assert len(columns) == len(set(columns))
        assert all(column.strip() for column in columns)
