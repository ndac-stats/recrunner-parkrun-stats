"""Calculate the stats about distances of events, including NENDY, FENDY and furthest completed"""

import pandas as pd
from loguru import logger

from . import (
    AnalysisConfig,
    Columns,
    Countries,
    ParkrunAnalysis,
    StorageConfig,
    haversine_distance,
    write_json_atomic,
)
from .output import print_header, print_horizontal_rule, print_sub_header


def normalise_location(location: str) -> str:
    """Normalise location strings for matching."""

    return " ".join(str(location).casefold().split())


def calculate_event_distances(
    analysis: ParkrunAnalysis, analysis_config: AnalysisConfig
) -> pd.DataFrame:
    """
    Calculate distances and completion status for every parkrun event.

    Args:
        analysis (ParkrunAnalysis): An instance of the parkrun analysis module.
        analysis_config (AnalysisConfig): analysis configuration.

    Returns:
        events (pd.DataFrame): parkrun events irrespective of completion by club, with distances from the track in km.
    """

    events = analysis.get_events()
    # remove junior parkruns since `ParkrunAnalysis.get_events` doesn't do this for us
    events = events[events["series_id"] != 2]

    # Add country information.
    events = events.merge(
        analysis.countries[[Columns.COUNTRY_CODE, Columns.COUNTRY]],
        on=Columns.COUNTRY_CODE,
        how="left",
        validate="many_to_one",
    )

    # Identify events completed by at least one club member.
    results = analysis.get_dataframe()

    completed_event_ids = set(results[Columns.EVENT_ID].dropna().astype(int))

    events["completed"] = events[Columns.EVENT_ID].isin(completed_event_ids)

    # Load yellow top locations.
    yellow_tops = analysis.get_yellow_tops()

    yellow_locations = {
        normalise_location(location)
        for location in yellow_tops[Columns.YELLOW_TOP_LOCATION].dropna()
    }

    events["yellow_top"] = (
        events[Columns.EVENT].fillna("").map(normalise_location).isin(yellow_locations)
    )

    # Calculate distances.
    home_lat, home_lon = analysis_config.home_location
    events["distance_km"] = events.apply(
        lambda event: haversine_distance(
            home_lat,
            home_lon,
            event[Columns.LATITUDE],
            event[Columns.LONGITUDE],
        ),
        axis=1,
    )

    return events


def get_extreme_event(events: pd.DataFrame, furthest: bool = False) -> pd.Series | None:
    """Find the nearest or furthest events."""

    if events.empty:
        return None

    index = (
        events["distance_km"].idxmax() if furthest else events["distance_km"].idxmin()
    )

    return events.loc[index]


def calculate_statistic(
    events: pd.DataFrame,
    *,
    completed: bool,
    yellow_top: bool | None,
    country: str | None,
    furthest: bool,
) -> pd.Series | None:
    """Calculate one of the requested event statistics.

    Args:
        events: Complete event DataFrame.
        completed: True for completed events, False for uncompleted.
        yellow_top: True for yellow top locations.
            None includes all locations.
        country: Country name, or None for all countries except Australia.
        furthest: True for furthest, False for nearest.
    """

    result = events[events["completed"] == completed].copy()

    # Optional yellow top restriction.
    if yellow_top is not None:
        result = result[result["yellow_top"] == yellow_top]

    # Optional country restriction.
    if country is None:
        result = result[result[Columns.COUNTRY] != Countries.AUSTRALIA]
    if country is not None:
        result = result[result[Columns.COUNTRY] == country]

    return get_extreme_event(
        result,
        furthest=furthest,
    )


def display_event(
    event: pd.Series | None,
    title: str,
) -> None:
    """Display an individual event."""

    print_sub_header(title)

    if event is None:
        print("No eligible events found.")
        return

    print(f"    Event:       {event[Columns.EVENT]}")
    print(f"    Country:     {event[Columns.COUNTRY]}")
    print(f"    Distance:    {event['distance_km']:,.2f} km")
    print(f"    Latitude:    {event[Columns.LATITUDE]:.5f}")
    print(f"    Longitude:   {event[Columns.LONGITUDE]:.5f}")
    print()


def save_event_distances(output: dict, storage: StorageConfig) -> None:
    """
    Save event distance results to a JSON file.

    Args:
        output (dict): summary of event distnaces
        storage (StorageConfig): storage configuration.
    """

    write_json_atomic(output, storage.event_distances_file, storage)

    logger.success(f"Results saved to {storage.event_distances_file}")


if __name__ == "__main__":
    import argparse

    from loguru import logger

    from . import CONFIG, ParkrunAnalysis

    parser = argparse.ArgumentParser(
        description="Find distance-related stats about events"
    )

    parser.add_argument(
        "--json", action="store_true", help="Generate json output of event distances"
    )

    parser.add_argument(
        "--text", action="store_true", help="Generate console output of event distances"
    )

    args = parser.parse_args()

    analysis = ParkrunAnalysis(CONFIG)

    events = calculate_event_distances(analysis, CONFIG.analysis)

    # title, key, completed, yellow_top, country, furthest
    statistics = [
        # events not done yet (N/FENDY)
        (
            "Nearest event not done yet in a yellow top, within Australia",
            "nendy_yellow_australia",
            False,
            False,
            Countries.AUSTRALIA,
            False,
        ),
        (
            "Furthest event not done yet in a yellow top, within Australia",
            "fendy_yellow_australia",
            False,
            False,
            Countries.AUSTRALIA,
            True,
        ),
        (
            "Nearest event not done yet in a yellow top, outside of Australia",
            "nendy_yellow_international",
            False,
            False,
            None,
            False,
        ),
        (
            "Furthest event not done yet in a yellow top, outside of Australia",
            "fendy_yellow_international",
            False,
            False,
            None,
            True,
        ),
        (
            "Nearest event not done yet, irrespective of yellow top, within Australia",
            "nendy_all_australia",
            False,
            None,
            Countries.AUSTRALIA,
            False,
        ),
        (
            "Furthest event not done yet, irrespective of yellow top, within Australia",
            "fendy_all_australia",
            False,
            None,
            Countries.AUSTRALIA,
            True,
        ),
        (
            "Nearest event not done yet, irrespective of yellow top, outside of Australia",
            "nendy_all_international",
            False,
            None,
            None,
            False,
        ),
        (
            "Furthest event not done yet, irrespective of yellow top, outside of Australia",
            "fendy_all_international",
            False,
            None,
            None,
            True,
        ),
        # furthest events done
        (
            "Furthest event done in a yellow top, within Australia",
            "fed_yellow_australia",
            True,
            True,
            Countries.AUSTRALIA,
            True,
        ),
        (
            "Furthest event done in a yellow top, outside of Australia",
            "fed_yellow_international",
            True,
            True,
            None,
            True,
        ),
        (
            "Furthest event done, irrespective of yellow top, within Australia",
            "fed_all_australia",
            True,
            True,
            Countries.AUSTRALIA,
            True,
        ),
        (
            "Furthest event done, irrespective of yellow top, outside of Australia",
            "fed_all_international",
            True,
            None,
            None,
            True,
        ),
    ]

    # Display results
    if not args.text and not args.json:
        logger.warning("--text and --json not specified, no actions taken. Exiting...")

    if args.text:
        print_header("Event Distance-Related Statistics")

        print(f"Completed events: {events['completed'].sum()}")

        print(f"Uncompleted events: {(~events['completed']).sum()}")
        print_horizontal_rule()

        for (
            title,
            _key,
            completed,
            yellow_top,
            country,
            furthest,
        ) in statistics:
            event = calculate_statistic(
                events,
                completed=completed,
                yellow_top=yellow_top,
                country=country,
                furthest=furthest,
            )

            display_event(event, title)

    if args.json:
        output = {}
        for (
            title,
            key,
            completed,
            yellow_top,
            country,
            furthest,
        ) in statistics:
            event = calculate_statistic(
                events,
                completed=completed,
                yellow_top=yellow_top,
                country=country,
                furthest=furthest,
            )

            output[key] = event.to_dict()

        save_event_distances(output, CONFIG.storage)
