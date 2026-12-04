"""Plotting functions for the used-car analysis.

Each function takes the cleaned DataFrame, draws one figure with Seaborn on
a Matplotlib axes, saves it, and returns the figure.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from matplotlib.ticker import FuncFormatter

LAKH = 100_000  # 1 lakh = 100,000 Indian rupees (INR)
FIGURE_DIR = Path("outputs/figures")


def _check_data(df, required_columns):
    """Stop with a clear message if the data cannot be plotted."""
    if df.empty:
        raise ValueError("No rows to plot. Check the cleaned data.")
    missing = [c for c in required_columns if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns needed for this figure: {missing}")


def _save(fig, save_path):
    """Create the output folder if needed, then save the figure."""
    save_path = Path(save_path)
    save_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(save_path, dpi=150, bbox_inches="tight")


def _plain_numbers(value, _position):
    """Show log-axis ticks as 1, 10, 100 instead of 10^0, 10^1, 10^2."""
    return f"{value:g}"


def plot_price_distribution(df, save_path=FIGURE_DIR / "price_distribution.png"):
    """Figure 1: histogram of asking prices (lakh INR, log scale)."""
    _check_data(df, ["selling_price"])
    price = df["selling_price"] / LAKH
    median = price.median()

    fig, ax = plt.subplots(figsize=(8, 5))
    sns.histplot(x=price, bins=40, log_scale=True, ax=ax, color="steelblue")
    ax.axvline(median, color="darkorange", linestyle="--",
               label=f"Median: {median:.2f} lakh INR")
    ax.xaxis.set_major_formatter(FuncFormatter(_plain_numbers))
    ax.set_title("Distribution of used-car asking prices")
    ax.set_xlabel("Asking price (lakh INR, log scale; 1 lakh = 100,000 INR)")
    ax.set_ylabel(f"Number of listings (n = {len(df):,})")
    ax.legend()

    _save(fig, save_path)
    return fig


def plot_price_by_transmission(df, save_path=FIGURE_DIR / "transmission_comparison.png"):
    """Figure 2: box plot of asking price for manual vs automatic cars."""
    _check_data(df, ["selling_price", "transmission"])
    order = [t for t in ["Manual", "Automatic"] if t in set(df["transmission"])]
    counts = df["transmission"].value_counts()

    plot_df = df.assign(price_lakh=df["selling_price"] / LAKH)

    fig, ax = plt.subplots(figsize=(7, 5))
    sns.boxplot(data=plot_df, x="transmission", y="price_lakh", order=order,
                hue="transmission", hue_order=order, legend=False, ax=ax)
    ax.set_yscale("log")
    ax.yaxis.set_major_formatter(FuncFormatter(_plain_numbers))
    ax.set_xticks(range(len(order)))
    ax.set_xticklabels([f"{t}\n(n = {counts[t]:,})" for t in order])
    ax.set_title("Asking price by transmission type")
    ax.set_xlabel("Transmission")
    ax.set_ylabel("Asking price (lakh INR, log scale)")

    _save(fig, save_path)
    return fig


YEAR_GROUP_ORDER = ["1983-2009", "2010-2014", "2015-2020"]


def _thousands(value, _position):
    """Show kilometre ticks like 10,000 instead of 1e4."""
    return f"{value:,.0f}"


def plot_km_vs_price(df, save_path=FIGURE_DIR / "mileage_relationship.png"):
    """Figure 3: scatter plot of kilometers driven vs asking price.

    Both axes use a log scale because a few listings have very high prices
    or very high kilometer readings. Points are coloured by model-year group.
    """
    _check_data(df, ["km_driven", "selling_price", "model_year_group"])

    # A log axis cannot show zero, so any row with 0 km is left off the plot.
    plot_df = df[df["km_driven"] > 0].assign(
        price_lakh=lambda d: d["selling_price"] / LAKH
    )
    left_off = len(df) - len(plot_df)
    if plot_df.empty:
        raise ValueError("No rows with kilometers driven above zero to plot.")

    fig, ax = plt.subplots(figsize=(9, 6))
    sns.scatterplot(data=plot_df, x="km_driven", y="price_lakh",
                    hue="model_year_group", hue_order=YEAR_GROUP_ORDER,
                    alpha=0.4, s=14, linewidth=0, ax=ax)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.xaxis.set_major_formatter(FuncFormatter(_thousands))
    ax.yaxis.set_major_formatter(FuncFormatter(_plain_numbers))
    ax.set_title("Kilometers driven vs asking price")
    ax.set_xlabel("Kilometers driven (km, log scale)")
    ax.set_ylabel("Asking price (lakh INR, log scale)")
    ax.legend(title="Model-year group")
    note = f"n = {len(plot_df):,} listings"
    if left_off:
        note += f" ({left_off} with 0 km not shown)"
    ax.text(0.99, 0.01, note, transform=ax.transAxes, ha="right", va="bottom",
            fontsize=8, color="gray")

    _save(fig, save_path)
    return fig


FUEL_ORDER = ["Diesel", "Petrol", "CNG", "LPG"]
TRANSMISSION_ORDER = ["Manual", "Automatic"]


def plot_median_price_heatmap(table, min_count=30,
                              save_path=FIGURE_DIR / "buyer_comparison.png"):
    """Figure 4: heatmap of median asking price by year group, fuel and transmission.

    `table` is the analysis result "Fuel and transmission within year group":
    index = (model_year_group, fuel, transmission), columns include
    "count" and "median" (median in INR). Groups smaller than the analysis
    threshold are already missing from the table and appear as gray cells.
    """
    if table is None or len(table) == 0:
        raise ValueError("The comparison table is empty. Nothing to plot.")
    flat = table.reset_index()
    _check_data(flat, ["model_year_group", "fuel", "transmission", "count", "median"])

    flat["model_year_group"] = flat["model_year_group"].astype(str)
    flat["row_label"] = flat["fuel"].astype(str) + ", " + flat["transmission"].astype(str)
    present = set(flat["row_label"])
    row_order = [f"{f}, {t}" for f in FUEL_ORDER for t in TRANSMISSION_ORDER
                 if f"{f}, {t}" in present]

    def pivot(values):
        wide = flat.pivot(index="row_label", columns="model_year_group", values=values)
        return wide.reindex(index=row_order, columns=YEAR_GROUP_ORDER)

    medians = pivot("median") / LAKH
    counts = pivot("count")

    # Cell text: median (lakh INR) and the number of listings behind it.
    labels = medians.astype(object)
    for row in medians.index:
        for col in medians.columns:
            if pd.notna(medians.at[row, col]):
                labels.at[row, col] = (f"{medians.at[row, col]:.1f}\n"
                                       f"n = {int(counts.at[row, col]):,}")
            else:
                labels.at[row, col] = ""

    fig, ax = plt.subplots(figsize=(8, 5.5))
    ax.set_facecolor("#e6e6e6")  # gray = no group, or too small to compare
    sns.heatmap(medians, annot=labels, fmt="", cmap="YlGnBu",
                linewidths=1, linecolor="white",
                cbar_kws={"label": "Median asking price (lakh INR)"}, ax=ax)
    ax.set_title("Median asking price by model year, fuel and transmission")
    ax.set_xlabel("Model-year group")
    ax.set_ylabel("Fuel, transmission")
    ax.tick_params(axis="y", rotation=0)
    fig.text(0.5, -0.02,
             f"Each cell: median price and number of listings (n). "
             f"Gray = no listings or fewer than {min_count}, not compared.",
             ha="center", fontsize=8, color="gray")

    _save(fig, save_path)
    return fig


if __name__ == "__main__":
    # Quick check: run this file from the project folder.
    cars = pd.read_csv("outputs/cleaned_data.csv")
    plot_price_distribution(cars)
    plot_price_by_transmission(cars)
    plot_km_vs_price(cars)
    print("Saved figures to", FIGURE_DIR)
    # Figure 4 needs the analysis results, so it is called from the notebook.