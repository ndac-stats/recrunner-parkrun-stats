"""Calculate the average parkrun location visited."""

from datetime import date

import pandas as pd
from loguru import logger

from . import (
    StorageConfig,
    filter_parkruns,
    haversine_distance,
    write_json_atomic,
    Columns,
    ParsingConfig
)


def _calculate_weighted_location(df: pd.DataFrame) -> dict:
    """
    Calculate average coordinates and nearest event for a dataframe.

    Each row contributes equally to the average.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results with locations.

    Returns:
        location (dict): Average location and distance to nearest event.
    """

    average_latitude = df[Columns.LATITUDE].mean()
    average_longitude = df[Columns.LONGITUDE].mean()

    # Find the nearest unique event to the average location
    events = df.drop_duplicates(subset=Columns.EVENT_ID).copy()

    events["distance_km"] = events.apply(
        lambda row: haversine_distance(
            average_latitude,
            average_longitude,
            row[Columns.LATITUDE],
            row[Columns.LONGITUDE],
        ),
        axis=1,
    )

    nearest_event = events.loc[events["distance_km"].idxmin()]

    return {
        "latitude": average_latitude,
        "longitude": average_longitude,
        "nearest_event": nearest_event["event"],
        "nearest_distance_km": nearest_event["distance_km"],
    }


def calculate_average_location(
    df: pd.DataFrame,
    start_date: date | None = None,
    end_date: date | None = None,
) -> dict:
    """
    Calculate average geographic locations of parkruns attended.

    Calculates both attendance-weighted and event-weighted averages.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.
        start_date (date): Earliest run date to include (inclusive).
        end_date (date): Latest run date to include (inclusive).

    Returns:
        result (dict): Dictionary containing attendance statistics and both
        average location calculations.
    """

    if (start_date is None) != (end_date is None):
        raise ValueError(
            "Both start_date and end_date must be specified "
            "when calculating over a specific period."
        )

    # Apply optional date filters
    df = filter_parkruns(
        df,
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

    # Calculate shared attendance statistics
    total_runs = len(df)
    unique_events = df[Columns.EVENT_ID].nunique()
    unique_countries = df[Columns.COUNTRY].nunique()

    # Calculate attendance-weighted average
    attendance_weighted = _calculate_weighted_location(df)

    # Calculate event-weighted average
    unique_event_df = df.drop_duplicates(subset=Columns.EVENT_ID)
    event_weighted = _calculate_weighted_location(unique_event_df)

    return {
        "start_date": start_date,
        "end_date": end_date,
        "total_runs": total_runs,
        "unique_events": unique_events,
        "unique_countries": unique_countries,
        "attendance_weighted": attendance_weighted,
        "event_weighted": event_weighted,
    }


def print_average_location(result: dict) -> None:
    """Print average parkrun attendance locations.
    
    Args:
        result (dict): The output of `calculate_average_location`.
    """

    if not result:
        return

    print("\nAverage Parkrun Attendance Location")
    print("-----------------------------------")

    print(
        f"Period:             {result['start_date'] or 'All time'} "
        f"to {result['end_date'] or 'Present'}"
    )

    print(f"Total runs:         {result['total_runs']}")
    print(f"Unique events:      {result['unique_events']}")
    print(f"Unique countries:   {result['unique_countries']}")

    weighting_labels = {
        "attendance_weighted": "Attendance-weighted",
        "event_weighted": "Event-weighted",
    }

    for weighting, label in weighting_labels.items():
        location = result[weighting]

        print(f"\n{label} Average Location")
        print("-" * (len(label) + 19))

        print(f"Latitude:           {location['latitude']:.6f}")
        print(f"Longitude:          {location['longitude']:.6f}")

        print("\nNearest Parkrun Event")
        print(f"Event:              {location['nearest_event']}")
        print(f"Distance:           {location['nearest_distance_km']:.2f} km")

        print(
            "\nGoogle Maps: "
            "https://www.google.com/maps/search/?api=1&query="
            f"{location['latitude']},{location['longitude']}"
        )


def save_average_location(result: dict, parsing: ParsingConfig, storage: StorageConfig) -> None:
    """
    Save average parkrun location results to a JSON file.

    Args:
        result (dict): Dictionary returned by calculate_average_location().
        parsing: (ParsingConfig): parsing configuration.
        storage (StorageConfig): storage configuration.
    """

    if result is None:
        logger.warning("No results to save.")
        return

    output = {}
    for key, value in result.items():
        if isinstance(value, (date, datetime)):
            output[key] = value.strftime(parsing.date_format)
        else:
            output[key] = value

    write_json_atomic(output, storage.average_location_file, storage)

    logger.success(f"Results saved to {storage.average_location_file}")


if __name__ == "__main__":
    import argparse
    from datetime import datetime

    from loguru import logger

    from . import CONFIG, ParkrunAnalysis

    parser = argparse.ArgumentParser(description="Find the average attended event")

    parser.add_argument(
        "--json", action="store_true", help="Generate json output of average events"
    )

    parser.add_argument(
        "--text", action="store_true", help="Generate console output of average events"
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

    args = parser.parse_args()

    analysis = ParkrunAnalysis(CONFIG)

    df = analysis.get_dataframe()

    # Average location
    avg_location = calculate_average_location(
        df,
        start_date=args.start_date,
        end_date=args.end_date,
    )

    # Display results
    if not args.text and not args.json:
        logger.warning("--text and --json not specified, no actions taken. Exiting...")

    if args.text:
        print_average_location(avg_location)

    if args.json:
        save_average_location(avg_location, CONFIG.parsing, CONFIG.storage)
