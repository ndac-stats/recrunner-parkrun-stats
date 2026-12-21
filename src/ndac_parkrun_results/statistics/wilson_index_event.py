"""Calculate the wilson index for event numbers."""

from datetime import date

from loguru import logger
import pandas as pd


from . import (
    StorageConfig,
    write_json_atomic,
)


def calculate_wilson_index(df: pd.DataFrame) -> tuple[int, dict]:
    """
    Calculate wilson index for events.
    Wilson Index is a parkrun challenge that measures the longest consecutive series of
    event numbers a participant has completed. Source: https://mikeruns.co.uk/parkrun-terminology/												

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.

    Returns:
        Dictionary containing wilson index statistics.
    """
    # Get all unique event numbers completed
    completed_runs = set(df["run_number"].dropna().astype(int))

    # Calculate Wilson Index
    wilson_index = 0

    while wilson_index + 1 in completed_runs:
        wilson_index += 1

    wilson_breakdown = (
        df.groupby("run_number")["event"]
        .agg(lambda x: sorted(x.dropna().unique()))
        .reset_index(name="contributing_events")
    )

    # Count the number of contributing events
    wilson_breakdown["number_of_events"] = (
        wilson_breakdown["contributing_events"].str.len()
    )

    result = wilson_breakdown.to_dict(orient="records")

    return (wilson_index, result)


def print_wilson_index(wilson_index: int, breakdown: list[dict], verbose: bool=False) -> None:
    """
    Print wilson index stats.

    Args:
        wilson_index (int): wilson index.
        breakdown (list[dict]): events contributing to the wilson index
        verbose (bool): Display verbose level of information. Defaults to False. 
    """
    print(f"parkrun Event Wilson Index: {wilson_index}")
    print("-----------------------------------")

    for row in breakdown:
        run = row["run_number"]
        events = row["contributing_events"]
        count = row["number_of_events"]

        marker = "✓" if run <= wilson_index else " "

        print(f"{"\n" if verbose else ""}{marker} Run #{run} ({count} events)")
        if verbose:
            for event in events:
                print(f"    • {event}")

    print("-----------------------------------")
    print(f"Total unique events: {df["event"].nunique()}")
    print(f"Wilson Index: {wilson_index}")


def save_wilson_index(wilson_index: int, breakdown: list[dict], storage: StorageConfig):
    """
    Save wilson index results to a JSON file.

    Args:
        wilson_index (int): wilson index.
        breakdown (list[dict]): events contributing to the wilson index
        storage (StorageConfig): storage configuration.
    """
    output = {
        "wilson_index": wilson_index,
    }

    output["breakdown"] = breakdown


    write_json_atomic(output, CONFIG.storage.wilson_index_event_file, storage)

    logger.success(f"Results saved to {storage.wilson_index_event_file}")


if __name__ == "__main__":
    import argparse

    from loguru import logger

    from . import CONFIG, ParkrunAnalysis

    parser = argparse.ArgumentParser(description="Find the average finisher")

    parser.add_argument(
        "--json", action="store_true", help="Generate json output of average finisher"
    )

    parser.add_argument(
        "--text", action="store_true", help="Generate console output of average finisher"
    )

    parser.add_argument(
        "--verbose", action="store_true", help="Generate verbose output for --text flag"
    )

    args = parser.parse_args()

    analysis = ParkrunAnalysis(CONFIG)

    df = analysis.get_dataframe()

    # Average location
    wilson_index, breakdown = calculate_wilson_index(df)

    # Display results
    if not args.text and not args.json:
        logger.warning("--text and --json not specified, no actions taken. Exiting...")

    if args.text:
        print_wilson_index(wilson_index, breakdown, args.verbose)

    if args.json:
        save_wilson_index(wilson_index, breakdown, CONFIG.storage)
