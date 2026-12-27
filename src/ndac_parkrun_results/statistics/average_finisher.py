"""Calculate the average finisher statistics."""

from datetime import date

import pandas as pd
from loguru import logger
from numpy import int64

from . import (
    AnalysisConfig,
    StorageConfig,
    filter_parkruns,
    format_time,
    write_json_atomic,
    Columns,
)


def calculate_average_finisher(
    df: pd.DataFrame,
    analysis_config: AnalysisConfig,
    start_date: date | None = None,
    end_date: date | None = None,
    events: str | list[str] | None = None,
) -> dict:
    """
    Calculate average finisher statistics.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.
        analysis_config (AnalysisConfig): Analysis configuration.
        start_date (date | None): Earliest run date to include (inclusive). Defaults to all time.
        end_date (date | None): Latest run date to include (inclusive). Defaults to all time.
        event (str | list[str] | None): Name of event to filter by. Defaults to no filtering.

    Returns:
        Dictionary containing finisher statistics.
    """

    if (start_date is None) != (end_date is None):
        raise ValueError(
            "Both start_date and end_date must be specified "
            "when calculating over a specific period."
        )

    # Apply optional date filters
    df = filter_parkruns(
        df,
        events=events,
        run_start_date=start_date,
        run_end_date=end_date,
    )

    if df.empty:
        logger.warning("No parkrun results found for the selected period.")
        return {}

    # Remove results without valid coordinates
    df = df.dropna(subset=[Columns.LATITUDE, Columns.LONGITUDE]).copy()

    if df.empty:
        logger.warning("No results with valid geographic coordinates.")
        return {}

    # Calculate mean, median and mode finish position
    mean_finish_position = df[Columns.POSITION].mean()
    median_finish_position = df[Columns.POSITION].median()
    mode_finish_positions = df[Columns.POSITION].mode().to_list()
    mode_position_count = df[Columns.POSITION].value_counts().iloc[0]

    # Calculate mean, median and mode finish times
    mean_finish_time = df[Columns.TIME_SECONDS].mean()
    median_finish_time = df[Columns.TIME_SECONDS].median()
    mode_finish_times = df[Columns.TIME_SECONDS].mode().to_list()
    mode_time_count = df[Columns.TIME_SECONDS].value_counts().iloc[0]

    return {
        "start_date": start_date,
        "end_date": end_date,
        "events": events,
        "mean_finish_position": mean_finish_position,
        "median_finish_position": median_finish_position,
        "mode_finish_positions": mode_finish_positions,
        "mode_position_count": mode_position_count,
        "mean_finish_time": mean_finish_time,
        "median_finish_time": median_finish_time,
        "mode_finish_times": mode_finish_times,
        "mode_time_count": mode_time_count,
    }


def print_average_finisher(result: dict) -> None:
    """
    Print average parkrun finisher.

    Args:
        result (dict): Dictionary returned by calculate_average_finisher().
    """

    if not result:
        return

    print("\nAverage Parkrun Finisher")
    print("-----------------------------------")

    print(
        f"Period:             {result['start_date'] or 'All time'} "
        f"to {result['end_date'] or 'Present'}"
    )

    print(
        f"Results drawn from {', '.join(result['events']) if result['events'] else 'all events'}"
    )

    mode_positions = ", ".join([str(pos) for pos in result["mode_finish_positions"]])

    print("\nFinish Position")
    print(f"Mean:           {result['mean_finish_position']:2f}")
    print(f"Median:          {result['median_finish_position']}")
    print(f"Mode:          {mode_positions} ({result['mode_position_count']} times)")

    mode_times = ", ".join(
        [format_time(int(time_second)) for time_second in result["mode_finish_times"]]
    )

    print("\nFinish Time")
    print(f"Mean:           {format_time(int(result['mean_finish_time']))}")
    print(f"Median:          {format_time(int(result['median_finish_time']))}")
    print(f"Mode:          {mode_times} ({result['mode_time_count']} times)")


def save_average_finisher(result: dict, storage: StorageConfig):
    """
    Save average finisher results to a JSON file.

    Args:
        result (dict): Dictionary returned by calculate_average_finisher().
        storage (StorageConfig): storage configuration.
    """

    if result is None:
        logger.warning("No results to save.")
        return

    output = {}
    for key, value in result.items():
        if isinstance(value, (date, datetime)):
            output[key] = value.strftime(CONFIG.parsing.date_format)
        if isinstance(value, (int64)):
            output[key] = int(value)
        else:
            output[key] = value

    write_json_atomic(output, CONFIG.storage.average_finisher_file, storage)

    logger.success(f"Results saved to {storage.average_finisher_file}")


if __name__ == "__main__":
    import argparse
    from datetime import datetime

    from loguru import logger

    from . import CONFIG, ParkrunAnalysis

    parser = argparse.ArgumentParser(description="Find the average finisher")

    parser.add_argument(
        "--json", action="store_true", help="Generate json output of average finisher"
    )

    parser.add_argument(
        "--text",
        action="store_true",
        help="Generate console output of average finisher",
    )

    parser.add_argument(
        "--start-date",
        type=lambda s: datetime.strptime(s, CONFIG.parsing.date_format),
        help="Start date of the period to calculate the average location",
    )

    parser.add_argument(
        "--end-date",
        type=lambda s: datetime.strptime(s, CONFIG.parsing.date_format),
        help="Start date of the period to calculate the average location",
    )

    parser.add_argument(
        "--events",
        nargs="*",
        help="Event(s) to filter by. Enter as [space] separated values. Multiple word names e.g. Mawson Lakes need to be in quotes.",
    )

    args = parser.parse_args()

    analysis = ParkrunAnalysis(CONFIG)

    df = analysis.get_dataframe()

    # Average location
    avg_finisher = calculate_average_finisher(
        df,
        analysis_config=CONFIG.analysis,
        start_date=args.start_date,
        end_date=args.end_date,
        events=args.events,
    )

    # Display results
    if not args.text and not args.json:
        logger.warning("--text and --json not specified, no actions taken. Exiting...")

    if args.text:
        print_average_finisher(avg_finisher)

    if args.json:
        save_average_finisher(avg_finisher, CONFIG.storage)
