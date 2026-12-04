"""Analysis classes and NumPy calculations for the used-car price study."""

import numpy as np
import pandas as pd


class AnalysisTask:
    """Parent class for every analysis step. Subclasses override run(data)."""

    def __init__(self, title, required_columns):
        self.title = title
        self.required_columns = list(required_columns)

    def check_data(self, data):
        if data.empty:
            raise ValueError(f"{self.title}: there are no rows to analyze.")
        missing = set(self.required_columns) - set(data.columns)
        if missing:
            raise ValueError(f"{self.title}: missing columns {sorted(missing)}")

    def describe(self):
        return f"=== {self.title} ==="

    def run(self, data):
        raise NotImplementedError("Each subclass must implement run(data).")


class CategorySummary(AnalysisTask):
    """Count how many listings fall in each category of one column."""

    def __init__(self, title, column, min_count=30):
        super().__init__(title, [column])
        self.column = column
        self.min_count = min_count

    def run(self, data):
        self.check_data(data)
        counts = data[self.column].value_counts()
        table = pd.DataFrame({
            "count": counts,
            "share_percent": (counts / counts.sum() * 100).round(1),
        })
        table["enough_data"] = table["count"] >= self.min_count
        return table


class GroupComparison(AnalysisTask):
    """Compare median selling prices between the groups of one or more columns."""

    def __init__(self, title, group_columns, value_column="selling_price",
                 min_count=30):
        if isinstance(group_columns, str):
            group_columns = [group_columns]
        super().__init__(title, list(group_columns) + [value_column])
        self.group_columns = list(group_columns)
        self.value_column = value_column
        self.min_count = min_count

    def run(self, data):
        self.check_data(data)
        grouped = data.groupby(self.group_columns, observed=True)[self.value_column]
        table = grouped.agg(count="count", median="median", mean="mean")
        table = table[table["count"] >= self.min_count]
        if table.empty:
            raise ValueError(
                f"{self.title}: no group has at least {self.min_count} rows."
            )
        table = table.sort_values("median", ascending=False)
        overall_median = data[self.value_column].median()
        table["median_vs_overall_percent"] = (
            (table["median"] / overall_median - 1) * 100
        ).round(1)
        return table.round(0)


def run_all_tasks(tasks, data):
    # Polymorphism: each task runs its own version of run().
    results = {}
    for task in tasks:
        print(task.describe())
        results[task.title] = task.run(data)
    return results


NUMERIC_FEATURES = ["selling_price", "year", "km_driven"]


def build_numeric_array(data, columns=NUMERIC_FEATURES):
    missing = set(columns) - set(data.columns)
    if missing:
        raise ValueError(f"Missing numerical columns: {sorted(missing)}")
    array = data[list(columns)].to_numpy(dtype=float)
    if array.shape[0] == 0:
        raise ValueError("The numeric array has no rows.")
    bad_rows = ~np.isfinite(array).all(axis=1)
    if bad_rows.any():
        raise ValueError(f"{bad_rows.sum()} rows have missing or invalid numbers.")
    return array


def column_statistics(array, columns=NUMERIC_FEATURES):
    return pd.DataFrame({
        "mean": array.mean(axis=0),
        "median": np.median(array, axis=0),
        "std": array.std(axis=0),
        "min": array.min(axis=0),
        "max": array.max(axis=0),
    }, index=list(columns))


def add_log_price(array, price_index=0):
    # Log reduces the effect of a few very expensive cars.
    if (array[:, price_index] <= 0).any():
        raise ValueError("Log needs prices greater than zero.")
    result = array.copy()
    result[:, price_index] = np.log(array[:, price_index])
    return result


def km_per_year(array, year_index=1, km_index=2, reference_year=2021):
    age = reference_year - array[:, year_index]
    if (age <= 0).any():
        raise ValueError("Some cars have age <= 0; raise reference_year.")
    return array[:, km_index] / age


def correlation_matrix(array, columns=NUMERIC_FEATURES):
    std = array.std(axis=0)
    constant = [name for name, s in zip(columns, std) if s == 0]
    if constant:
        raise ValueError(f"Constant columns cannot be correlated: {constant}")
    # Standardize, then R = Z.T @ Z / n gives the Pearson correlation matrix.
    z = (array - array.mean(axis=0)) / std
    r = z.T @ z / array.shape[0]
    return pd.DataFrame(r, index=list(columns), columns=list(columns))
