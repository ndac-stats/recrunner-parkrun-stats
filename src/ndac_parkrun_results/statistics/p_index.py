"""Calculate p index."""

import pandas as pd
from loguru import logger

from . import (
    StorageConfig,
    write_json_atomic,
    Columns,
)


def calculate_p_index(df: pd.DataFrame) -> tuple[int, pd.DataFrame]:
    """
    Calculate p index.
    The p index is the highest number where X parkruns have been dones X times

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.

    Returns:
        result (tuple[int, pd.DataFrame]): p index and supported data
    """
    # Count visits to each event
    event_data = df.groupby(Columns.EVENT).size().reset_index(name="event_runs")

    # Sort by visit count, highest first
    event_data = event_data.sort_values(
        "event_runs",
        ascending=False,
    ).reset_index(drop=True)

    # Assign ranking
    event_data["rank"] = range(1, len(event_data) + 1)

    # Determine whether each event qualifies
    event_data["qualifies"] = event_data["event_runs"] >= event_data["rank"]

    # Calculate the p-index
    p_index = int(event_data["qualifies"].sum())

    # Number of additional visits required for each event
    # to qualify at its current rank
    event_data["runs_to_qualify"] = (
        event_data["rank"] - event_data["event_runs"]
    ).clip(lower=0)

    # Add useful information about the next p-index milestone
    event_data["next_p_index"] = event_data["rank"] == p_index + 1

    return p_index, event_data


def get_next_p_index_event(
    breakdown: pd.DataFrame,
    p_index: int,
) -> pd.Series | None:
    """
    Return the event that will next increase the p-index.

    Args:
        breakdown (pd.DataFrame): The output of `calculate_p_index()`.
        p_index (int): The current p index.

    Returns:
        next_event (pd.Series | None): The next event to increase the p index, or None if no events exist.
    """

    next_event = breakdown[breakdown["rank"] == p_index + 1]

    if next_event.empty:
        return None

    return next_event.iloc[0]


def print_p_index(p_index: int, breakdown: pd.DataFrame) -> None:
    """
    Print p index stats.

    Args:
        p_index (int): wilson index.
        breakdown (pd.DataFrame): supporting info
    """
    print(f"parkrun p Index: {p_index}")
    print("-----------------------------------")

    print("p Index Contributors")
    print("-----------------------------------")
    events = breakdown[breakdown["qualifies"] == True].drop(
        columns=["rank", "qualifies", "runs_to_qualify", "next_p_index"]
    )
    print(events)

    print("Next p Index")
    print("-----------------------------------")

    next_p_index = get_next_p_index_event(breakdown, p_index)
    print(
        f"Next event to increase the p index to {p_index + 1} is {next_p_index['event']}"
    )
    print(
        f"{next_p_index['event']} currently has {next_p_index['event_runs']} and needs {next_p_index['runs_to_qualify']} runs to increase the p index."
    )

    next_n_events = 10
    print(f"Next {next_n_events} events to contribute to p index")
    print("-----------------------------------")

    next_n = breakdown[breakdown["qualifies"] == False].drop(
        columns=["rank", "qualifies", "next_p_index"]
    )[:next_n_events]
    print(next_n)


def save_p_index(p_index: int, breakdown: pd.DataFrame, storage: StorageConfig):
    """
    Save p index results to a JSON file.

    Args:
        p_index (int): wilson index.
        df (pd.DataFrame): supporting info
        storage (StorageConfig): storage configuration.
    """
    next_n_events = 10
    next_n = breakdown[breakdown["runs_to_qualify"] != 0].drop(
        columns=["rank", "qualifies", "next_p_index"]
    )[:next_n_events]
    contributing_events = breakdown[breakdown["qualifies"] == True].drop(
        columns=["rank", "qualifies", "runs_to_qualify", "next_p_index"]
    )

    output = {
        "p_index": p_index,
        "p_index_contributors": contributing_events.to_dict(orient="records"),
        "next_p_index_events": next_n.to_dict(orient="records"),
    }

    write_json_atomic(output, storage.p_index_file, storage)

    logger.success(f"Results saved to {storage.p_index_file}")


if __name__ == "__main__":
    import argparse

    from loguru import logger

    from . import CONFIG, ParkrunAnalysis

    parser = argparse.ArgumentParser(description="Find the p index")

    parser.add_argument("--json", action="store_true", help="Generate json output of the p Index")

    parser.add_argument(
        "--text",
        action="store_true",
        help="Generate console output of the p Index",
    )

    args = parser.parse_args()

    analysis = ParkrunAnalysis(CONFIG)

    df = analysis.get_dataframe()

    p_index, breakdown = calculate_p_index(df)

    # Display results
    if not args.text and not args.json:
        logger.warning("--text and --json not specified, no actions taken. Exiting...")

    if args.text:
        print_p_index(p_index, breakdown)

    if args.json:
        save_p_index(p_index, breakdown, CONFIG.storage)
