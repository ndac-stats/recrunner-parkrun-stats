"""Calculate the average parkrun location visited"""
from datetime import date, datetime
import json
from typing import Optional

from loguru import logger
import pandas as pd

from . import (
    AnalysisConfig,
    StorageConfig,
    filter_parkruns,
    haversine_distance,
)


def calculate_average_location(
    df: pd.DataFrame,
    analysis_config: AnalysisConfig,
    start_date: Optional[date]=None,
    end_date: Optional[date]=None,
    weight_by_attendance: Optional[bool]=True
) -> dict:
    """
    Calculate the average geographic location of parkruns attended.

    Args:
        start_date (date): Earliest run date to include (inclusive). If not specified, takes average of all results.
        end_date (date): Latest run date to include (inclusive). If not specified, takes average of all results.
        weight_by_attendance (Optional[bool]): If True, every parkrun result contributes to the average. Frequently attended events have greater influence.
        If False, each unique event contributes only once, regardless of how many times you attended it. Defaults to True.

    Returns:
        Dictionary containing the average coordinates and attendance statistics
    """
    if start_date and not end_date or not start_date and end_date:
        raise ValueError("Both `start_date` and `end_date` must be specified to calculate during a period of time.")

    df = filter_parkruns(
        df,
        run_start_date=start_date,
        run_end_date=end_date,
    )

    if df.empty:
        logger.warning("No parkrun results found for the selected period.")
        return df

    df = df.dropna(subset=["latitude", "longitude"])

    if df.empty:
        logger.warning("No results with valid geographic coordinates.")
        return df

    if not weight_by_attendance:
        df = df.drop_duplicates(subset="event")

    # Calculate average coordinates
    average_latitude = df["latitude"].mean()
    average_longitude = df["longitude"].mean()

    df["distance_km"] = df.apply(
        lambda row: haversine_distance(
            average_latitude,
            average_longitude,
            row["latitude"],
            row["longitude"],
        ),
        axis=1,
    )

    nearest_index = df["distance_km"].idxmin()
    nearest_event = df.loc[nearest_index]

    closest_event = nearest_event["event"]
    closest_distance_km = nearest_event["distance_km"]

    # Calculate attendance statistics
    total_runs = len(df)
    unique_events = df["event"].nunique()
    unique_countries = df["country"].nunique()

    result = {
        "start_date": start_date,
        "end_date": end_date,
        "total_runs": total_runs,
        "unique_events": unique_events,
        "unique_countries": unique_countries,
        "average_latitude": average_latitude,
        "average_longitude": average_longitude,
        "closest_event": closest_event,
        "closest_distance_km": closest_distance_km,
    }

    return result


def print_average_location(result: dict):
    """Print average parkrun attendance location."""

    if not result:
        return

    print("\nAverage Parkrun Attendance Location")
    print("-----------------------------------")

    print(f"Period:             {result['start_date'] or 'All time'} "
          f"to {result['end_date'] or 'Present'}")

    print(f"Total runs:         {result['total_runs']}")
    print(f"Unique events:      {result['unique_events']}")
    print(f"Unique countries:   {result['unique_countries']}")

    print("\nAverage Coordinates")
    print(f"Latitude:           {result['average_latitude']:.6f}")
    print(f"Longitude:          {result['average_longitude']:.6f}")

    print(f"\nNearest Parkrun Event")
    print(f"Event:              {result['closest_event']}")
    print(f"Distance:           {result['closest_distance_km']:.2f} km")

    print(
        "\nGoogle Maps: "
        f"https://www.google.com/maps/search/?api=1&query="
        f"{result['average_latitude']},{result['average_longitude']}"
    )

def save_average_location(
    result: dict,
    storage: StorageConfig
):
    """
    Save average parkrun location results to a JSON file.

    Args:
        result: Dictionary returned by calculate_average_location().
        output_file: Destination JSON file.
    """

    if result is None:
        logger.warning("No results to save.")
        return

    # Ensure output directory exists
    storage.nearest_event_file.parent.mkdir(parents=True, exist_ok=True)

    # Write JSON file
    with storage.nearest_event_file.open("w", encoding="utf-8") as file:
        json.dump(
            result,
            file,
            indent=storage.json_indent,
            ensure_ascii=storage.ensure_ascii,
        )

    logger.success(f"Results saved to {storage.nearest_event_file}")

if __name__ == "__main__":
    import argparse

    from loguru import logger

    from . import CONFIG, ParkrunAnalysis

    parser = argparse.ArgumentParser(
        description="Find the nearest events not done yet (NENDY)"
    )

    parser.add_argument(
        "--json",
        action="store_true",
        help="Generate json output of NENDY events"
    )

    parser.add_argument(
        "--text",
        action="store_true",
        help="Generate console output of NENDY events"
    )

    parser.add_argument(
        "--start-date",
        type=lambda s: datetime.strptime(s, CONFIG.parsing.date_format),
        help="Start date of the period to calculate the average location"
    )

    parser.add_argument(
        "--end-date",
        type=lambda s: datetime.strptime(s, CONFIG.parsing.date_format),
        help="Start date of the period to calculate the average location"
    )

    parser.add_argument(
        "--weight-by-unique-event",
        action="store_true",
        help="Use each event attended once to calculate the average (equivalent to `weight_by_attendance=False`)"
    )

    args = parser.parse_args()

    analysis = ParkrunAnalysis(CONFIG)

    df = analysis.get_dataframe()

    # Average location
    avg_location = calculate_average_location(
        df,
        analysis_config=CONFIG.analysis,
        start_date=args.start_date,
        end_date=args.end_date,
        weight_by_attendance=not args.weight_by_unique_event
    )


    # Display results
    if not args.text and not args.json:
        logger.warning(
            "--text and --json not specified, no actions taken. Exiting..."
        )

    if args.text:
        print_average_location(avg_location)

    if args.json:
        save_average_location(avg_location, CONFIG.storage)
