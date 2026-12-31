"""Calculate the stats about distances of events, including NENDY, FENDY and furthest completed"""

from datetime import date

import pandas as pd
from loguru import logger

from . import (
    Columns,
    ParsingConfig,
    StorageConfig,
    haversine_distance,
    write_json_atomic,
)
from .output import print_header, print_sub_header


def get_completed_parkruns(
    df: pd.DataFrame,
    home_location: tuple[float, float],
) -> pd.DataFrame:
    """
    Return unique completed parkruns sorted by distance from home.

    Args:
        df (pd.DataFrame): DataFrame of parkrun results.
        home_location (tuple[float, float]): Latitude and longitude of home location.

    Returns:
        breakdown (pd.DataFrame) DataFrame containing one row per completed parkrun,
        sorted by distance from home.
    """

    home_lat, home_lon = home_location

    if df.empty:
        return pd.DataFrame()

    # Group results by event to get unique completed parkruns.
    completed = (
        df.groupby(Columns.EVENT_ID)
        .agg(
            event=(Columns.EVENT, "first"),
            event_long_name=(Columns.EVENT_LONG_NAME, "first"),
            event_location=(Columns.EVENT_LOCATION, "first"),
            country=(Columns.COUNTRY, "first"),
            state=(Columns.STATE, "first"),
            latitude=(Columns.LATITUDE, "first"),
            longitude=(Columns.LONGITUDE, "first"),
            times_completed=(Columns.RUN_DATE, "count"),
            first_visit=(Columns.RUN_DATE, "min"),
            last_visit=(Columns.RUN_DATE, "max"),
        )
        .reset_index()
    )

    # Calculate distance from home.
    completed["distance_km"] = completed.apply(
    lambda row: haversine_distance(
        home_lat,
        home_lon,
        row[Columns.LATITUDE],
        row[Columns.LONGITUDE],
    ),
    axis=1,
)

    # Sort furthest to nearest.
    completed = completed.sort_values(
        "distance_km",
        ascending=False,
    ).reset_index(drop=True)

    # Add a distance rank.
    completed.insert(
        0,
        "rank",
        range(1, len(completed) + 1),
    )

    return completed


def _print_furthest_parkrun(breakdown: pd.DataFrame) -> None:
    """Print further parkruns visited from home location.

    Args:
        breakdown (pd.DataFrame): The output of `get_completed_parkruns()`.
    """

    if breakdown.empty:
        return

    display_cols = ["rank", "event", "country", "distance_km"]
    print(breakdown[display_cols].head(10).to_string(index=False))


def print_event_distances(furthest_parkruns_df: pd.DataFrame) -> None:
    """Print all distance related stats

    Args:
        furthest_parkruns_df (pd.DataFrame): The output of `get_completed_parkruns()`.
    """
    print_header("Event Distance-Related Statistics")

    print_sub_header("Furthest parkruns Attended")
    _print_furthest_parkrun(furthest_parkruns_df)
    print()


def save_event_distances(
    furthest_parkruns_df: pd.DataFrame,
    parsing: ParsingConfig,
    storage: StorageConfig
) -> None:
    """
    Save event distance results to a JSON file.

    Args:
        furthest_parkruns_df (pd.DataFrame): DataFrame returned by `get_completed_runs`().
        parsing: (ParsingConfig): parsing configuration.
        storage (StorageConfig): storage configuration.
    """
    output = {
        "furthest_parkruns": []
    }

    # furthest parkruns
    furthest_parkrun_cols = ["rank", "event", "country", "distance_km"]
    output["furthest_parkruns"] = furthest_parkruns_df[furthest_parkrun_cols].to_dict(orient="records")

    write_json_atomic(output, storage.event_distances_file, storage)

    logger.success(f"Results saved to {storage.event_distances_file}")


if __name__ == "__main__":
    import argparse

    from loguru import logger

    from . import CONFIG, ParkrunAnalysis

    parser = argparse.ArgumentParser(description="Find distance-related stats about events")

    parser.add_argument(
        "--json", action="store_true", help="Generate json output of event distances"
    )

    parser.add_argument(
        "--text", action="store_true", help="Generate console output of event distances"
    )

    args = parser.parse_args()

    analysis = ParkrunAnalysis(CONFIG)

    df = analysis.get_dataframe()

    # Average location
    furthest_parkruns = get_completed_parkruns(
        df,
        CONFIG.analysis.home_location
    )

    # Display results
    if not args.text and not args.json:
        logger.warning("--text and --json not specified, no actions taken. Exiting...")

    if args.text:
        print_event_distances(furthest_parkruns)

    if args.json:
        save_event_distances(furthest_parkruns, CONFIG.parsing, CONFIG.storage)
