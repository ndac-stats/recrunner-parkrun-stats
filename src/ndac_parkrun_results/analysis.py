import json
from collections.abc import Iterable
from datetime import date
from enum import StrEnum
from pathlib import Path

import geopandas as gpd
import pandas as pd

from .config import AppConfig, ParsingConfig, StorageConfig
from .parkrun_types import COUNTRY_CODES, AustralianStates, Countries, ParkrunID

FilterValue = str | int | float | Iterable | Countries | None


class Columns(StrEnum):
    """Analysis DataFrame columns

    Args:
        PARKRUN_ID (ParkrunID): parkrun barcode of athlete
        FIRST_NAME (str): first name of athlete
        LAST_NAME (str): last name of athlete
        DISPLAY_NAME (str): full name of athlete
        GENDER (str): gender of athlete ("Male", "Female")
        PARKRUN_JOIN_DATE (pd.Timestamp): date of athlete's first parkrun
        ACTIVE (bool): True if the parkrunner is an active member of the club, False otherwise.
        EVENT_ID (int): A unique identier of a parkrun event. The same as the `id` field in `events.json`.
        EVENT (str): Name of parkrun event. The same as the `EventShortName` field in `events.json`.
        EVENT_NAME (str): Name of parkrun event, as it appears in URL (lowercase, no spaces). The same as the `eventname` field in `events.json`.
        EVENT_LONG_NAME (str): Name of parkrun event, including 'parkrun'. The same as the `EventLongName` field in `events.json`.
        EVENT_LOCATION (str): The physical location of the event, typically the name of the park, building, etc it starts from. The same as the `EventLocation` field in `events.json`.
        COUNTRY_CODE (int): The unique identifier of the country a parkrun is in. The same as the `countrycode` field in `events.json`.
        SERIES_ID (int): An identifier of a standard or junior parkrun. Standard parkruns are `1`, junior parkruns are `2`. The same as the `seriesid` field in `events.json`.
        LATITUDE (float): The latitude of the parkrun event. Obtained from the `coordinates` field in `events.json`.
        LONGITUDE (float): The longitude of the parkrun event. Obtained from the `coordinates` field in `events.json`.
        STATE (str): The state in which the parkrun is located. If no detail is available, value is N/A.
        COUNTRY_URL (str): The URL specific to the country the event is hosted in.
        COUNTRY_BOUNDS (list[float]): The bounding box around a country in which the event is hosted. Order of values is top left longitude, top left latitude, bottom right longitude, bottom right latitude.
        COUNTRY (str): The name of the country the parkrun event is held in.
        RUN_DATE (datetime64[us]): The date on which a parkrun result occurred.
        RUN_NUMBER (int): The number of occurrences of the parkrun event on the day of the result.
        POSITION (int): The finishing position of the parkrunner.
        TIME_SECONDS (int): The finishing time, in seconds.
        AGE_GRADE (float): The age grade percentage of the result, expressed as a decimal.
        PB (bool): True if the result was a personal best, False otherwise. No distinction is made between an all-time or event personal best.
    """

    PARKRUN_ID = "parkrun_id"
    FIRST_NAME = "first_name"
    LAST_NAME = "last_name"
    DISPLAY_NAME = "display_name"
    GENDER = "gender"
    PARKRUN_JOIN_DATE = "parkrun_join_date"
    ACTIVE = "active"

    EVENT_ID = "event_id"
    EVENT = "event"
    EVENT_NAME = "event_name"
    EVENT_LONG_NAME = "event_long_name"
    EVENT_LOCATION = "event_location"
    COUNTRY_CODE = "country_code"
    SERIES_ID = "series_id"
    LATITUDE = "latitude"
    LONGITUDE = "longitude"
    STATE = "state"
    COUNTRY_URL = "country_url"
    COUNTRY_BOUNDS = "country_bounds"
    COUNTRY = "country"

    RUN_DATE = "run_date"
    RUN_NUMBER = "run_number"
    POSITION = "position"
    TIME_SECONDS = "time_seconds"
    AGE_GRADE = "age_grade"
    PB = "pb"

    YELLOW_TOP_LOCATION = "yellow_top_location"
    YELLOW_TOP_ATHLETE = "yellow_top_athlete"


class ParkrunAnalysis:
    def __init__(
        self,
        app_config: AppConfig,
        results_file: Path | None = None,
        events_file: Path | None = None,
        events_override_file: Path | None = None,
        athletes_file: Path | None = None,
        yellow_tops_file: Path | None = None,
        include_junior_data: bool = False,
    ):
        parsing_config = app_config.parsing
        storage_config = app_config.storage

        self.results_file = (
            results_file if results_file else storage_config.results_file
        )
        self.events_file = events_file if events_file else storage_config.events_file
        self.events_override_file = (
            events_override_file
            if events_override_file
            else storage_config.events_override_file
        )
        self.athletes_file = (
            athletes_file if athletes_file else storage_config.athletes_file
        )

        self.yellow_tops_file = (
            yellow_tops_file if yellow_tops_file else storage_config.yellow_tops_file
        )

        self.results = self._load_results(parsing_config)
        self.events = self._load_events()
        self.countries = self._load_countries()
        self.athletes = self._load_athletes()
        self.yellow_tops = self._load_yellow_tops()

        self.events = self._assign_australian_states(self.events, storage_config)

        self.df = self._build_dataframe()

        if not include_junior_data:
            self.df = self.df[self.df[Columns.SERIES_ID] != 2]

    @staticmethod
    def _load_json(filename: Path):
        with filename.open(mode="r", encoding="utf-8") as file:
            return json.load(file)

    def _load_results(self, parsing_config: ParsingConfig):
        data = self._load_json(self.results_file)

        rows = []

        for athlete_id, results in data.items():
            for result in results:
                row = result.copy()
                row[Columns.PARKRUN_ID] = athlete_id
                rows.append(row)

        df = pd.DataFrame(rows)

        if not df.empty:
            df[Columns.RUN_DATE] = pd.to_datetime(
                df[Columns.RUN_DATE], format=parsing_config.date_format
            )
            df[Columns.TIME_SECONDS] = pd.to_numeric(
                df[Columns.TIME_SECONDS], errors="coerce"
            )
            df[Columns.AGE_GRADE] = pd.to_numeric(
                df[Columns.AGE_GRADE], errors="coerce"
            )
            df[Columns.PB] = df[Columns.PB].astype("boolean")

        return df

    def _load_events(self):
        standard_data = self._load_json(self.events_file)
        override_data = self._load_json(self.events_override_file)
        data = standard_data.copy()
        for feature in override_data["events"]["features"]:
            data["events"]["features"].append(feature)

        rows = []

        for feature in data["events"]["features"]:
            properties = feature["properties"]
            geometry = feature["geometry"]

            # GeoJSON coordinates are [longitude, latitude]
            longitude, latitude = geometry["coordinates"]

            rows.append(
                {
                    "event_id": feature["id"],
                    "event": properties["EventShortName"],
                    "event_name": properties["eventname"],
                    "event_long_name": properties["EventLongName"],
                    "event_location": properties["EventLocation"],
                    "country_code": properties["countrycode"],
                    "series_id": properties["seriesid"],
                    "latitude": latitude,
                    "longitude": longitude,
                }
            )

        df = pd.DataFrame(rows)

        df[Columns.EVENT_ID] = df[Columns.EVENT_ID].astype("Int64")
        df[Columns.COUNTRY_CODE] = df[Columns.COUNTRY_CODE].astype("Int64")
        df[Columns.SERIES_ID] = df[Columns.SERIES_ID].astype("Int64")
        df[Columns.LATITUDE] = pd.to_numeric(df[Columns.LATITUDE])
        df[Columns.LONGITUDE] = pd.to_numeric(df[Columns.LONGITUDE])

        return df

    def _load_countries(self):
        standard_data = self._load_json(self.events_file)
        override_data = self._load_json(self.events_override_file)

        data = standard_data.copy()

        for country_code, country_data in override_data["countries"].items():
            data["countries"][country_code] = country_data

        rows = []

        for country_code, country in data["countries"].items():
            rows.append(
                {
                    "country_code": int(country_code),
                    "country_url": country["url"],
                    "country_bounds": country["bounds"],
                    "country": COUNTRY_CODES[int(country_code)],
                }
            )

        return pd.DataFrame(rows)

    def _load_australian_states(self, storage: StorageConfig) -> gpd.GeoDataFrame:
        """Read data definining Australian states and territories

        Args:
            storage (StorageConfig): storage configuration

        Returns:
            states (gpd.GeoDataFrame): GeoDataFrame of Australian states and territories
        """
        states = gpd.read_file(storage.australian_states_file)

        # Keep only the fields we need
        state_name_col = "STE_NAME26"
        states = states[[state_name_col, "geometry"]].copy()

        # Standardise the column name
        states = states.rename(columns={state_name_col: Columns.STATE})

        # Ensure the geometries use WGS84 (latitude/longitude)
        states = states.to_crs("EPSG:4326")

        return states

    def _assign_australian_states(
        self, events: pd.DataFrame, storage: StorageConfig
    ) -> pd.DataFrame:
        """Categorise parkrun by Australian state, ignored if not in Australia

        Args:
            events (pd.DataFrame): dataframe of global parkrun events
            storage (StorageConfig): storage configuration

        Returns:
            pd.DataFrame: dataframe with state column
        """
        states = self._load_australian_states(storage)

        events = events.copy()
        events[Columns.STATE] = pd.NA

        australia_country_code = next(
            code for code, name in COUNTRY_CODES.items() if name == Countries.AUSTRALIA
        )
        australian_mask = events[Columns.COUNTRY_CODE] == australia_country_code
        australian_events = events.loc[australian_mask]

        event_points = gpd.GeoDataFrame(
            australian_events,
            geometry=gpd.points_from_xy(
                australian_events[Columns.LONGITUDE],
                australian_events[Columns.LATITUDE],
            ),
            crs="EPSG:4326",
        )

        joined = gpd.sjoin(
            event_points.drop(columns=[Columns.STATE], errors="ignore"),
            states[[Columns.STATE, "geometry"]],
            how="left",
            predicate="intersects",
        )

        events.loc[joined.index, Columns.STATE] = joined[Columns.STATE]

        return events

    def _load_athletes(self):
        data = self._load_json(self.athletes_file)

        # Extract the runners list from the JSON
        runners = data["runners"]

        # Convert to DataFrame
        df = pd.DataFrame(runners)

        # Ensure consistent data types
        df[Columns.PARKRUN_ID] = df[Columns.PARKRUN_ID].astype("string")
        df[Columns.PARKRUN_JOIN_DATE] = pd.to_datetime(df[Columns.PARKRUN_JOIN_DATE])
        df[Columns.ACTIVE] = df[Columns.ACTIVE].astype("boolean")

        return df

    def _load_yellow_tops(self) -> pd.DataFrame:
        """Load yellow top sightings.

        The JSON structure maps locations to lists of club members.

        Returns:
            df (pd.DataFrame): One row per member/location combination.
        """
        data = self._load_json(self.yellow_tops_file)

        rows = [
            {
                Columns.YELLOW_TOP_LOCATION: location,
                Columns.YELLOW_TOP_ATHLETE: athlete,
            }
            for location, athletes in data.items()
            for athlete in athletes
        ]

        df = pd.DataFrame(
            rows,
            columns=[
                Columns.YELLOW_TOP_LOCATION,
                Columns.YELLOW_TOP_ATHLETE,
            ],
        )

        return df.drop_duplicates().reset_index(drop=True)

    def _build_dataframe(self):
        df = self.results.copy()

        # Add event information
        df = df.merge(self.events, on=Columns.EVENT, how="left", validate="many_to_one")

        # Add country information
        df = df.merge(
            self.countries, on=Columns.COUNTRY_CODE, how="left", validate="many_to_one"
        )

        # Add athlete information
        df = df.merge(
            self.athletes, on=Columns.PARKRUN_ID, how="left", validate="many_to_one"
        )

        return df.sort_values(Columns.RUN_DATE, ascending=False).reset_index(drop=True)

    def get_dataframe(self):
        return self.df.copy()

    def get_athletes(self):
        return self.athletes.copy()

    def get_events(self):
        return self.events.copy()

    def get_yellow_tops(self) -> pd.DataFrame:
        """Return all yellow top sightings."""
        return self.yellow_tops.copy()

    def get_yellow_top_locations(self) -> list[str]:
        """Return unique locations where club members have worn yellow tops."""
        return sorted(
            self.yellow_tops[Columns.YELLOW_TOP_LOCATION].dropna().unique().tolist()
        )

    def get_yellow_top_athletes(self) -> list[str]:
        """Return unique club members who have worn yellow tops."""
        return sorted(
            self.yellow_tops[Columns.YELLOW_TOP_ATHLETE].dropna().unique().tolist()
        )

    def get_yellow_top_athletes_by_location(self, location: str) -> list[str]:
        """Return club members who have worn yellow tops at a location."""
        result = self.yellow_tops[
            self.yellow_tops[Columns.YELLOW_TOP_LOCATION] == location
        ]

        return sorted(result[Columns.YELLOW_TOP_ATHLETE].dropna().unique().tolist())

    def get_yellow_top_locations_by_athlete(self, athlete: str) -> list[str]:
        """Return locations where an athlete has worn a yellow top."""
        result = self.yellow_tops[
            self.yellow_tops[Columns.YELLOW_TOP_ATHLETE] == athlete
        ]

        return sorted(result[Columns.YELLOW_TOP_LOCATION].dropna().unique().tolist())

    def get_yellow_top_location_counts(self) -> pd.DataFrame:
        """Return the number of club members wearing yellow tops at each location."""
        return (
            self.yellow_tops.groupby(Columns.YELLOW_TOP_LOCATION)
            .size()
            .reset_index(name="athlete_count")
            .sort_values(
                "athlete_count",
                ascending=False,
            )
            .reset_index(drop=True)
        )

    def get_yellow_top_athlete_counts(self) -> pd.DataFrame:
        """Return the number of locations visited by each athlete."""
        return (
            self.yellow_tops.groupby(Columns.YELLOW_TOP_ATHLETE)
            .size()
            .reset_index(name="location_count")
            .sort_values(
                "location_count",
                ascending=False,
            )
            .reset_index(drop=True)
        )


# General Filter Functions
## Include Filters
def filter_by_values(
    df: pd.DataFrame, column: str, values: FilterValue
) -> pd.DataFrame:
    """Filter a DataFrame by one or more values in a column.

    Args:
        df (pd.DataFrame): DataFrame to filter.
        column (str): Name of the column to filter.
        values (FilterValue): Single value or iterable of values to include.
            If None, no filtering is applied.

    Returns:
        results (pd.DataFrame): A copy of the DataFrame containing only
        rows matching the specified values.

    Examples:
        >>> filter_by_values(df, Columns.EVENT, "Carisbrooke")
        >>> filter_by_values(df, Columns.EVENT, ["Carisbrooke", "Largs Bay"])
    """
    if values is None:
        return df.copy()

    if isinstance(values, (str, int, float)):
        values = [values]

    return df[df[column].isin(values)].copy()


def filter_by_range(
    df: pd.DataFrame,
    column: str,
    minimum: FilterValue | None = None,
    maximum: FilterValue | None = None,
) -> pd.DataFrame:
    """Filter a DataFrame using minimum and maximum values.

    The boundaries are inclusive.

    Args:
        df (pd.DataFrame): DataFrame to filter.
        column (str): Name of the numeric or date column to filter.
        minimum (Optional[FilterValue]): Minimum allowed value. If None, no lower
            boundary is applied.
        maximum (Optional[FilterValue]): Maximum allowed value. If None, no upper
            boundary is applied.

    Returns:
        results (pd.DataFrame): A copy of the DataFrame containing rows within the
        specified range.

    Examples:
        >>> filter_by_range(df, Columns.TIME_SECONDS, 1200, 1800)
        >>> filter_by_range(df, Columns.AGE_GRADE, minimum=80)
    """
    result = df.copy()

    if minimum is not None:
        result = result[result[column] >= minimum]

    if maximum is not None:
        result = result[result[column] <= maximum]

    return result


def filter_by_date(
    df: pd.DataFrame,
    column: str,
    start_date: date | None = None,
    end_date: date | None = None,
) -> pd.DataFrame:
    """Filter parkrun results by date.

    The date boundaries are inclusive.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.
        start_date (datetime.date): Earliest date to include. Defaults to oldest date in DataFrame.
        end_date (datetime.date): Latest date to include. Defaults to newest date in DataFrame.

    Returns:
        results (pd.DataFrame): A copy of the DataFrame containing
        results within the specified date range.

    Examples:
        >>> from datetime import date
        >>> filter_by_date(df, date(2025, 1, 1), date(2025, 12, 31))
    """

    filter_start_date = pd.Timestamp(start_date) if start_date else df[column].min()
    filter_end_date = pd.Timestamp(end_date) if end_date else df[column].max()
    return df[df[column].between(filter_start_date, filter_end_date)]


## Exclude Filters
def exclude_by_values(
    df: pd.DataFrame, column: str, values: FilterValue
) -> pd.DataFrame:
    """Exclude rows matching one or more values in a column.

    Args:
        df (pd.DataFrame): DataFrame to filter.
        column (str): Name of the column to check.
        values (FilterValue): Single value or iterable of values to exclude.
            If None, no filtering is applied.

    Returns:
        results (pd.DataFrame): A copy of the DataFrame excluding rows matching
        the specified values.

    Examples:
        >>> exclude_by_values(df, Columns.EVENT, "Carisbrooke")
        >>> exclude_by_values(df, Columns.EVENT, ["Carisbrooke", "Largs Bay"])
    """
    if values is None:
        return df.copy()

    if isinstance(values, (str, int, float)):
        values = [values]

    return df[~df[column].isin(values)].copy()


def exclude_by_range(
    df: pd.DataFrame,
    column: str,
    minimum: FilterValue | None = None,
    maximum: FilterValue | None = None,
) -> pd.DataFrame:
    """Exclude rows within a specified numeric or date range.

    Values between the boundaries are excluded, with the
    boundaries themselves also excluded.

    Args:
        df (pd.DataFrame): DataFrame to filter.
        column (str): Name of the column to check.
        minimum (Optional[FilterValue]): Lower boundary of the excluded range.
            If None, no lower boundary is applied.
        maximum (Optional[FilterValue]): Upper boundary of the excluded range.
            If None, no upper boundary is applied.

    Returns:
        results (pd.DataFrame): A copy of the DataFrame excluding rows within
        the specified range.

    Examples:
        >>> exclude_by_range(df, Columns.TIME_SECONDS, 1200, 1800)
        >>> exclude_by_range(df, Columns.AGE_GRADE, minimum=80)
    """
    result = df.copy()

    if minimum is not None:
        result = result[result[column] < minimum]

    if maximum is not None:
        result = result[result[column] > maximum]

    return result


def exclude_by_date(
    df: pd.DataFrame,
    column: str,
    start_date: date | None = None,
    end_date: date | None = None,
) -> pd.DataFrame:
    """Exclude parkrun results by date.

    Values between the boundaries are excluded, with the
    boundaries themselves also excluded.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.
        start_date (datetime.date): Earliest date to exclude. Defaults to oldest date in DataFrame.
        end_date (datetime.date): Latest date to exclude. Defaults to newest date in DataFrame.

    Returns:
        results (pd.DataFrame): A copy of the DataFrame excluding rows within
        the specified date range.

    Examples:
        >>> from datetime import date
        >>> exclude_by_date(df, date(2025, 1, 1), date(2025, 12, 31))
    """
    if not start_date and not end_date:
        return df.copy()

    exclude_start_date = pd.Timestamp(start_date) if start_date else df[column].min()
    exclude_end_date = pd.Timestamp(end_date) if end_date else df[column].max()
    return df[~df[column].between(exclude_start_date, exclude_end_date)]


# Location Filters
def filter_by_country(
    df: pd.DataFrame, countries: Countries | list[Countries] | None = None
) -> pd.DataFrame:
    """Filter dataframe by country

    Args:
        df (pd.DataFrame): Dataframe with results and column named Columns.COUNTRY
        countries (Union[Countries, list[Countries], None]): Country name or iterable of
        country names to filter dataframe by. Defaults to None.

    Returns:
        results (pd.DataFrame): results filtered by countries
    """
    return filter_by_values(df, Columns.COUNTRY, countries)


def exclude_by_country(
    df: pd.DataFrame, countries: Countries | list[Countries] | None = None
) -> pd.DataFrame:
    """Exclude results from specified countries.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results and column named Columns.COUNTRY.
        countries (Union[Countries, list[Countries], None]): Country name or iterable of country names
            to exclude. Defaults to None.

    Returns:
        A filtered copy of the DataFrame.

    Examples:
        >>> exclude_countries(df, [Countries.AUSTRALIA, Countries.NEW_ZEALAND])
    """
    return exclude_by_values(df, Columns.COUNTRY, countries)


def filter_by_event(
    df: pd.DataFrame, events: str | list[str] | None = None
) -> pd.DataFrame:
    """Filter results by parkrun event name.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.
        events (Union[str, list[str], None]): Event identifier or iterable of event identifiers
            to include. Matches the ``event`` column. Defaults to None.

    Returns:
        results (pd.DataFrame): A filtered copy of the DataFrame.

    Examples:
        >>> filter_by_event(df, "Carisbrooke")
        >>> filter_by_event(df, ["Carisbrooke", "Largs Bay"])
    """
    return filter_by_values(df, Columns.EVENT, events)


def exclude_by_event(
    df: pd.DataFrame, events: str | list[str] | None = None
) -> pd.DataFrame:
    """Exclude results from specified parkrun events.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.
        events (Union[str, list[str], None]): Event name or iterable of event names
            to exclude. Defaults to None.

    Returns:
        results (pd.DataFrame): A filtered copy of the DataFrame.
    """
    return exclude_by_values(df, Columns.EVENT, events)


def filter_by_australian_state(
    df: pd.DataFrame, states: AustralianStates | list[AustralianStates] | None = None
) -> pd.DataFrame:
    """Filter dataframe by Australian State/Territory

    Args:
        df (pd.DataFrame): Dataframe with results and column named Columns.STATE
        countries (Union[AustralianStates, list[AustralianStates], None]): State name or iterable of
        state names to filter dataframe by. Defaults to None.

    Returns:
        results (pd.DataFrame): results filtered by state
    """
    return filter_by_values(df, Columns.STATE, states)


def exclude_by_australian_state(
    df: pd.DataFrame, states: AustralianStates | list[AustralianStates] | None = None
) -> pd.DataFrame:
    """Exclude results from specified Australian states/territories.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results and column named Columns.STATE.
        countries (Union[AustralianStates, list[AustralianStates], None]): State name or iterable of state names
            to exclude. Defaults to None.

    Returns:
        A filtered copy of the DataFrame.

    Examples:
        >>> exclude_by_australian_state(df, [AustralianStates.NSW, AustralianStates.VIC])
    """
    return exclude_by_values(df, Columns.STATE, states)


# Athlete Filters
def filter_by_athlete(
    df: pd.DataFrame, athletes: str | list[str] | None = None
) -> pd.DataFrame:
    """Filter results by athlete display name.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.
        athletes (Union[str, list[str], None]): Athlete display name or iterable of names
            to include. Defaults to None.

    Returns:
        results (pd.DataFrame): A filtered copy of the DataFrame.
    """
    return filter_by_values(df, Columns.DISPLAY_NAME, athletes)


def exclude_by_athlete(
    df: pd.DataFrame, athletes: str | list[str] | None = None
) -> pd.DataFrame:
    """Exclude results for specified athletes.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.
        athletes (Union[str, list[str], None]): Athlete display name or iterable of names
            to exclude. Defaults to None.

    Returns:
        results (pd.DataFrame): A filtered copy of the DataFrame.
    """
    return exclude_by_values(df, Columns.DISPLAY_NAME, athletes)


def filter_by_first_name(
    df: pd.DataFrame, first_names: str | list[str] | None = None
) -> pd.DataFrame:
    """Filter results by athlete first name.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.
        first_names (Union[str, list[str], None]): First name or iterable of first names to include.
        Defaults to None.

    Returns:
        results (pd.DataFrame): A filtered copy of the DataFrame.
    """
    return filter_by_values(df, Columns.FIRST_NAME, first_names)


def exclude_by_first_name(
    df: pd.DataFrame, first_names: str | list[str] | None = None
) -> pd.DataFrame:
    """Exclude results for athletes with specified first name.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.
        first_names (Union[str, list[str], None]): First name or iterable of first names
            to exclude. Defaults to None.

    Returns:
        results (pd.DataFrame): A filtered copy of the DataFrame.
    """
    return exclude_by_values(df, Columns.FIRST_NAME, first_names)


def filter_by_last_name(
    df: pd.DataFrame, last_names: str | list[str] | None = None
) -> pd.DataFrame:
    """Filter results by athlete last name.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.
        first_names (Union[str, list[str], None]): Last name or iterable of last names to include.
        Defaults to None.

    Returns:
        results (pd.DataFrame): A filtered copy of the DataFrame.
    """
    return filter_by_values(df, Columns.LAST_NAME, last_names)


def exclude_by_last_name(
    df: pd.DataFrame, last_names: str | list[str] | None = None
) -> pd.DataFrame:
    """Exclude results for athletes with specified last name.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.
        first_names (Union[str, list[str], None]): Last name or iterable of last names
            to exclude. Defaults to None.

    Returns:
        results (pd.DataFrame): A filtered copy of the DataFrame.
    """
    return exclude_by_values(df, Columns.LAST_NAME, last_names)


def filter_by_athlete_id(
    df: pd.DataFrame, athlete_ids: ParkrunID | list[ParkrunID] | None = None
) -> pd.DataFrame:
    """Filter results by athlete parkrun ID.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.
        athlete_ids (Union[ParkrunID, list[ParkrunID], None]): Athlete parkrun ID or iterable of parkrun IDs
            to include. Defaults to None.

    Returns:
        results (pd.DataFrame): A filtered copy of the DataFrame.
    """
    return filter_by_values(df, Columns.PARKRUN_ID, athlete_ids)


def exclude_by_athlete_id(
    df: pd.DataFrame, athlete_ids: ParkrunID | list[ParkrunID] | None = None
) -> pd.DataFrame:
    """Exclude results for specified athlete parkrun IDs.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.
        athletes (ParkrunID, list[ParkrunID], None]): Athlete parkrun ID or iterable of parkrun IDs
            to exclude. Defaults to None.

    Returns:
        results (pd.DataFrame): A filtered copy of the DataFrame.
    """
    return exclude_by_values(df, Columns.PARKRUN_ID, athlete_ids)


def filter_by_parkrun_join_date(
    df: pd.DataFrame, start_date: date | None = None, end_date: date | None = None
) -> pd.DataFrame:
    """Filter results by athlete parkrun registration date.

    The date boundaries are inclusive.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.
        start_date (Optional[date]): Earliest registration date to include.
        end_date (Optional[date]): Latest registration date to include.

    Returns:
        results (pd.DataFrame): A filtered copy of the DataFrame containing athletes
        who joined within the specified date range.
    """
    return filter_by_date(df, Columns.PARKRUN_JOIN_DATE, start_date, end_date)


def exclude_by_parkrun_join_date(
    df: pd.DataFrame, start_date: date | None = None, end_date: date | None = None
) -> pd.DataFrame:
    """Exclude results by athlete parkrun registration date.

    The date boundaries are inclusive.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.
        start_date (Optional[date]): Earliest registration date to exclude.
        end_date (Optional[date]): Latest registration date to exclude.

    Returns:
        results (pd.DataFrame): A filtered copy of the DataFrame containing athletes
        who joined outside of the specified date range.
    """
    return exclude_by_date(df, Columns.PARKRUN_JOIN_DATE, start_date, end_date)


def filter_by_gender(df: pd.DataFrame, gender: str | None = None) -> pd.DataFrame:
    """Filter results by athlete gender.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.
        gender (Union[str, None]): Gender to include.
        Defaults to None.

    Returns:
        results (pd.DataFrame): A filtered copy of the DataFrame.
    """
    return filter_by_values(df, Columns.GENDER, gender)


def exclude_by_gender(df: pd.DataFrame, gender: str | None = None) -> pd.DataFrame:
    """Exclude results for athletes with specified gender.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.
        first_names (Union[str, None]): Gender to exclude. Defaults to None.

    Returns:
        results (pd.DataFrame): A filtered copy of the DataFrame.
    """
    return exclude_by_values(df, Columns.GENDER, gender)


# Result Filters
def filter_by_run_date(
    df: pd.DataFrame, start_date: date | None = None, end_date: date | None = None
) -> pd.DataFrame:
    """Filter results by parkrun result run date.

    The date boundaries are inclusive.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.
        start_date (Optional[date]): Earliest run date to include.
        end_date (Optional[date]): Latest run date to include.

    Returns:
        results (pd.DataFrame): A filtered copy of the DataFrame containing athlete results
        within the specified date range.
    """
    return filter_by_date(df, Columns.RUN_DATE, start_date, end_date)


def exclude_by_run_date(
    df: pd.DataFrame, start_date: date | None = None, end_date: date | None = None
) -> pd.DataFrame:
    """Exclude results by parkrun result run date.

    The date boundaries are inclusive.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.
        start_date (Optional[date]): Earliest run date to exclude.
        end_date (Optional[date]): Latest run date to exclude.

    Returns:
        results (pd.DataFrame): A filtered copy of the DataFrame containing athlete results
        outside of the specified date range.
    """
    return exclude_by_date(df, Columns.RUN_DATE, start_date, end_date)


def filter_by_run_number(
    df: pd.DataFrame, minimum: int | None = None, maximum: int | None = None
) -> pd.DataFrame:
    """Filter results by parkrun event run number.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.
        minimum (Optional[int]): Minimum run number to include.
        maximum (Optional[int]): Maximum run number to include.

    Returns:
        results (pd.DataFrame): A filtered copy of the DataFrame.
    """
    return filter_by_range(df, Columns.RUN_NUMBER, minimum, maximum)


def exclude_by_run_number(
    df: pd.DataFrame, minimum: int | None = None, maximum: int | None = None
) -> pd.DataFrame:
    """Exclude results by parkrun event run number.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.
        minimum (Optional[int]): Minimum run number to exclude.
        maximum (Optional[int]): Maximum run number to exclude.

    Returns:
        results (pd.DataFrame): A filtered copy of the DataFrame.
    """
    return exclude_by_range(df, Columns.RUN_NUMBER, minimum, maximum)


def filter_by_position(
    df: pd.DataFrame, minimum: int | None = None, maximum: int | None = None
) -> pd.DataFrame:
    """Filter results by parkrun event run number.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.
        minimum (Optional[int]): Minimum position to include.
        maximum (Optional[int]): Maximum position to include.

    Returns:
        results (pd.DataFrame): A filtered copy of the DataFrame.
    """
    return filter_by_range(df, Columns.POSITION, minimum, maximum)


def exclude_by_position(
    df: pd.DataFrame, minimum: int | None = None, maximum: int | None = None
) -> pd.DataFrame:
    """Exclude results by parkrun result position.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.
        minimum (Optional[int]): Minimum position to exclude.
        maximum (Optional[int]): Maximum position to exclude.

    Returns:
        results (pd.DataFrame): A filtered copy of the DataFrame.
    """
    return exclude_by_range(df, Columns.POSITION, minimum, maximum)


def filter_by_age_grade(
    df: pd.DataFrame, minimum: float | None = None, maximum: float | None = None
) -> pd.DataFrame:
    """Filter results by parkrun age grade.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.
        minimum (Optional[float]): Minimum age grade to include.
        maximum (Optional[float]): Maximum age grade to include.

    Returns:
        results (pd.DataFrame): A filtered copy of the DataFrame.
    """
    return filter_by_range(df, Columns.AGE_GRADE, minimum, maximum)


def exclude_by_age_grade(
    df: pd.DataFrame, minimum: float | None = None, maximum: float | None = None
) -> pd.DataFrame:
    """Exclude results by parkrun result age grade.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.
        minimum (Optional[float]): Minimum age grade to exclude.
        maximum (Optional[float]): Maximum age grade to exclude.

    Returns:
        results (pd.DataFrame): A filtered copy of the DataFrame.
    """
    return exclude_by_range(df, Columns.AGE_GRADE, minimum, maximum)


def filter_by_pb(df: pd.DataFrame, pb: bool | None = None) -> pd.DataFrame:
    """Filter results by personal best status.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.
        pb (Optional[bool]): Personal best status to include. True returns PBs,
            False returns non-PBs, and None disables the filter.

    Returns:
        results (pd.DataFrame): A filtered copy of the DataFrame.
    """
    if pb is None:
        return df.copy()

    return df[df[Columns.PB] == pb].copy()


def filter_by_time(
    df: pd.DataFrame, minimum: float | None = None, maximum: float | None = None
) -> pd.DataFrame:
    """Filter parkrun results by finishing time in minutes.

    The supplied time boundaries are inclusive. Times are
    converted to seconds internally to compare against the
    time_seconds column.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.
        minimum (Optional[float]): Minimum finishing time in minutes to include.
            If None, no lower boundary is applied.
        maximum (Optional[float]): Maximum finishing time in minutes to include.
            If None, no upper boundary is applied.

    Returns:
        results (pd.DataFrame): A copy of the DataFrame containing results
            within the specified finishing time range.

    Examples:
        >>> filter_by_time(df, minimum=20, maximum=25)
        >>> filter_by_time(df, maximum=20)
        >>> filter_by_time(df, minimum=30)
        >>> filter_by_time(df, minimum=16.5, maximum=22.5)
    """
    return filter_by_range(
        df,
        Columns.TIME_SECONDS,
        minimum * 60 if minimum is not None else None,
        maximum * 60 if maximum is not None else None,
    )


def exclude_by_time(
    df: pd.DataFrame, minimum: float | None = None, maximum: float | None = None
) -> pd.DataFrame:
    """Exclude parkrun results within a finishing time range.

    The supplied time boundaries are inclusive. Times are
    specified in minutes and converted to seconds internally.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.
        minimum (Optional[float]): Minimum finishing time in minutes defining
            the exclusion range.
        maximum (Optional[float]): Maximum finishing time in minutes defining
            the exclusion range.

    Returns:
        results (pd.DataFrame): A copy of the DataFrame excluding results
            within the specified finishing time range.

    Examples:
        >>> exclude_times(df, minimum=20, maximum=25)
        >>> exclude_times(df, maximum=20)
        >>> exclude_times(df, minimum=30)
    """
    return exclude_by_range(
        df,
        Columns.TIME_SECONDS,
        minimum * 60 if minimum is not None else None,
        maximum * 60 if maximum is not None else None,
    )


def filter_parkruns(
    df: pd.DataFrame,
    events: str | list[str] | None = None,
    countries: Countries | list[Countries] | None = None,
    states: AustralianStates | list[AustralianStates] | None = None,
    athletes: str | list[str] | None = None,
    first_names: str | list[str] | None = None,
    last_names: str | list[str] | None = None,
    athlete_ids: ParkrunID | list[ParkrunID] | None = None,
    gender: str | None = None,
    parkrun_join_start_date: date | None = None,
    parkrun_join_end_date: date | None = None,
    run_start_date: date | None = None,
    run_end_date: date | None = None,
    min_run_number: int | None = None,
    max_run_number: int | None = None,
    min_position: int | None = None,
    max_position: int | None = None,
    min_age_grade: float | None = None,
    max_age_grade: float | None = None,
    min_time: float | None = None,
    max_time: float | None = None,
    pb: bool | None = None,
    exclude_events: str | list[str] | None = None,
    exclude_countries: Countries | list[Countries] | None = None,
    exclude_states: AustralianStates | list[AustralianStates] | None = None,
    exclude_athletes: str | list[str] | None = None,
    exclude_first_names: str | list[str] | None = None,
    exclude_last_names: str | list[str] | None = None,
    exclude_athlete_ids: ParkrunID | list[ParkrunID] | None = None,
    exclude_gender: str | None = None,
    exclude_parkrun_join_start_date: date | None = None,
    exclude_parkrun_join_end_date: date | None = None,
    exclude_run_start_date: date | None = None,
    exclude_run_end_date: date | None = None,
    exclude_min_run_number: int | None = None,
    exclude_max_run_number: int | None = None,
    exclude_min_position: int | None = None,
    exclude_max_position: int | None = None,
    exclude_min_age_grade: float | None = None,
    exclude_max_age_grade: float | None = None,
    exclude_min_time: float | None = None,
    exclude_max_time: float | None = None,
) -> pd.DataFrame:
    """
    Apply multiple optional filters and exclusions to a parkrun results dataframe.

    All filters and exclusions are optional and can be combined.
    Returns a new filtered dataframe.

    >>> # All results from Australian events in 2025
    >>> results_2025 = filter_parkruns(df, countries=[Countries.AUSTRALIA], start_date="2025-01-01", end_date="2025-12-31")

    >>> # An individual athlete's results
    >>> athlete_results = filter_parkruns(df,nathletes=["John Smith"])

    >>> # Results with an age grade above 80%
    >>> high_age_grade = filter_parkruns(df, min_age_grade=0.8)

    >>> # All PBs at a Carisbrooke
    >>> event_pbs = filter_parkruns(df, events=["Carisbrooke"], pb=True)

    >>> # Results from countries other than Australia and New Zealand
    >>> excluded_countries = [Countries.AUSTRALIA, Countries.NEW_ZEALAND]
    >>> results = filter_parkruns(df, exclude_countries=[excluded_countries])
    """

    result = df.copy()

    # Event
    result = filter_by_event(result, events)
    result = exclude_by_event(result, exclude_events)

    # Country
    result = filter_by_country(result, countries)
    result = exclude_by_country(result, exclude_countries)

    # Australian State/Territory
    result = filter_by_australian_state(result, states)
    result = exclude_by_australian_state(result, exclude_states)

    # Athlete
    result = filter_by_athlete(result, athletes)
    result = exclude_by_athlete(result, exclude_athletes)

    result = filter_by_athlete_id(result, athlete_ids)
    result = exclude_by_athlete_id(result, exclude_athlete_ids)

    result = filter_by_first_name(result, first_names)
    result = exclude_by_first_name(result, exclude_first_names)

    result = filter_by_last_name(result, last_names)
    result = exclude_by_last_name(result, exclude_last_names)

    result = filter_by_gender(result, gender)
    result = exclude_by_gender(result, exclude_gender)

    # Parkrun Join Date
    result = filter_by_parkrun_join_date(
        result, parkrun_join_start_date, parkrun_join_end_date
    )
    result = exclude_by_parkrun_join_date(
        result, exclude_parkrun_join_start_date, exclude_parkrun_join_end_date
    )

    # Run date
    result = filter_by_run_date(result, run_start_date, run_end_date)
    result = exclude_by_run_date(result, exclude_run_start_date, exclude_run_end_date)

    # Run number
    result = filter_by_run_number(result, min_run_number, max_run_number)
    result = exclude_by_run_number(
        result, exclude_min_run_number, exclude_max_run_number
    )

    # Position
    result = filter_by_position(result, min_position, max_position)
    result = exclude_by_position(result, exclude_min_position, exclude_max_position)

    # Time
    result = filter_by_time(result, minimum=min_time, maximum=max_time)
    result = exclude_by_time(result, minimum=exclude_min_time, maximum=exclude_max_time)

    # Age grade
    result = filter_by_age_grade(result, min_age_grade, max_age_grade)
    result = exclude_by_age_grade(result, exclude_min_age_grade, exclude_max_age_grade)

    # PB
    result = filter_by_pb(result, pb)

    return result


def format_time(time_seconds: int) -> str:
    """Return finish time as HH:MM:SS."""

    time_seconds = int(time_seconds)
    hours, remainder = divmod(time_seconds, 3600)
    minutes, seconds = divmod(remainder, 60)

    return f"{hours:02}:{minutes:02}:{seconds:02}"


if __name__ == "__main__":
    from .config import CONFIG

    analysis = ParkrunAnalysis(CONFIG)

    df = analysis.get_dataframe()

    print(df.head())
