import json
from pathlib import Path
from typing import Optional

import pandas as pd

from .config import AppConfig, ParsingConfig
from .parkrun_types import COUNTRY_CODES, Countries, ParkrunID


class ParkrunAnalysis:
    def __init__(
        self,
        app_config: AppConfig,
        results_file: Optional[Path]=None,
        events_file: Optional[Path]=None,
        events_override_file: Optional[Path]=None,
        athletes_file: Optional[Path]=None,
    ):
        parsing_config = app_config.parsing
        storage_config = app_config.storage

        self.results_file = results_file if results_file else storage_config.results_file
        self.events_file = events_file if events_file else storage_config.events_file
        self.events_override_file = events_override_file if events_override_file else storage_config.events_override_file
        self.athletes_file = athletes_file if athletes_file else storage_config.athletes_file

        self.results = self._load_results(parsing_config)
        self.events = self._load_events()
        self.countries = self._load_countries()
        self.athletes = self._load_athletes()

        self.df = self._build_dataframe()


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
                row["parkrun_id"] = athlete_id
                rows.append(row)

        df = pd.DataFrame(rows)

        if not df.empty:
            df["run_date"] = pd.to_datetime(df["run_date"], format=parsing_config.date_format)
            df["time_seconds"] = pd.to_numeric(
                df["time_seconds"], errors="coerce"
            )
            df["age_grade"] = pd.to_numeric(
                df["age_grade"], errors="coerce"
            )
            df["pb"] = df["pb"].astype("boolean")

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

            rows.append({
                "event_id": feature["id"],
                "event": properties["EventShortName"],
                "event_name": properties["eventname"],
                "event_long_name": properties["EventLongName"],
                "event_location": properties["EventLocation"],
                "country_code": properties["countrycode"],
                "series_id": properties["seriesid"],
                "latitude": latitude,
                "longitude": longitude,
            })

        df = pd.DataFrame(rows)

        df["event_id"] = df["event_id"].astype("Int64")
        df["country_code"] = df["country_code"].astype("Int64")
        df["series_id"] = df["series_id"].astype("Int64")
        df["latitude"] = pd.to_numeric(df["latitude"])
        df["longitude"] = pd.to_numeric(df["longitude"])

        return df


    
    def _load_countries(self):
        data = self._load_json(self.events_file)

        rows = []

        for country_code, country in data["countries"].items():
            rows.append({
                "country_code": int(country_code),
                "country_url": country["url"],
                "country_bounds": country["bounds"],
                "country": COUNTRY_CODES[country_code]
            })

        return pd.DataFrame(rows)


    
    def _load_athletes(self):
        data = self._load_json(self.athletes_file)

        # Extract the runners list from the JSON
        runners = data["runners"]

        # Convert to DataFrame
        df = pd.DataFrame(runners)

        # Ensure consistent data types
        df["parkrun_id"] = df["parkrun_id"].astype("string")
        df["parkrun_join_date"] = pd.to_datetime(
            df["parkrun_join_date"]
        )
        df["active"] = df["active"].astype("boolean")

        return df


    def _build_dataframe(self):
        df = self.results.copy()

        # Add event information
        df = df.merge(
            self.events,
            on="event",
            how="left",
            validate="many_to_one"
        )

        # Add country information
        df = df.merge(
            self.countries,
            on="country_code",
            how="left",
            validate="many_to_one"
        )

        # Add athlete information
        df = df.merge(
            self.athletes,
            on="parkrun_id",
            how="left",
            validate="many_to_one"
        )

        return df.sort_values(
            "run_date",
            ascending=False
        ).reset_index(drop=True)

    def get_dataframe(self):
        return self.df.copy()

    def get_athletes(self):
        return self.athletes.copy()

    def get_events(self):
        return self.events.copy()


def filter_by_countries(df: pd.DataFrame, countries: list[Countries]) -> pd.DataFrame:
    return df[df["country"].isin(countries)]

def filter_by_not_countries(df: pd.DataFrame, countries: list[Countries]) -> pd.DataFrame:
    return df[~df["country"].isin(countries)]

def filter_by_events(df: pd.DataFrame, events: list[str]) -> pd.DataFrame:
    return df[df["event"].isin(events)]

def filter_by_not_events(df: pd.DataFrame, events: list[str]) -> pd.DataFrame:
    return df[~df["event"].isin(events)]

def filter_by_athletes(df: pd.DataFrame, athletes: list[str]) -> pd.DataFrame:
    return df[df["display_name"].isin(athletes)]

def filter_by_not_athletes(df: pd.DataFrame, athletes: list[str]) -> pd.DataFrame:
    return df[~df["display_name"].isin(athletes)]

def filter_by_athlete_ids(df: pd.DataFrame, athletes: list[ParkrunID]) -> pd.DataFrame:
    return df[df["parkrun_id"].isin(athletes)]

def filter_by_not_athlete_ids(df: pd.DataFrame, athletes: list[ParkrunID]) -> pd.DataFrame:
    return df[~df["parkrun_id"].isin(athletes)]

def filter_by_parkrun_join_date_period(df: pd.DataFrame, period_start: str, period_end: str) -> pd.DataFrame:
    period_start_day, period_start_month, period_start_year = period_start.split("/")
    period_end_day, period_end_month, period_end_year = period_end.split("/")
    # TODO: validation of date

    return df[df["parkrun_join_date"].between(
        f"{period_start_year}-{period_start_month}-{period_start_day}",
        f"{period_end_year}-{period_end_month}-{period_end_day}"
    )]

def filter_by_not_parkrun_join_date_period(df: pd.DataFrame, period_start: str, period_end: str) -> pd.DataFrame:
    period_start_day, period_start_month, period_start_year = period_start.split("/")
    period_end_day, period_end_month, period_end_year = period_end.split("/")
    # TODO: validation of date

    return df[~df["parkrun_join_date"].between(
        f"{period_start_year}-{period_start_month}-{period_start_day}",
        f"{period_end_year}-{period_end_month}-{period_end_day}"
    )]

def sort_by_parkrun_join_date(df: pd.DataFrame, oldest_to_newest=True) -> pd.DataFrame:
    return df.sort_values(by="parkrun_join_date", ascending=oldest_to_newest)

def filter_by_run_date_period(df: pd.DataFrame, period_start: str, period_end: str) -> pd.DataFrame:
    period_start_day, period_start_month, period_start_year = period_start.split("/")
    period_end_day, period_end_month, period_end_year = period_end.split("/")
    # TODO: validation of date

    return df[df["run_date"].between(
        f"{period_start_year}-{period_start_month}-{period_start_day}",
        f"{period_end_year}-{period_end_month}-{period_end_day}"
    )]

def filter_by_not_run_date_period(df: pd.DataFrame, period_start: str, period_end: str) -> pd.DataFrame:
    period_start_day, period_start_month, period_start_year = period_start.split("/")
    period_end_day, period_end_month, period_end_year = period_end.split("/")
    # TODO: validation of date

    return df[~df["run_date"].between(
        f"{period_start_year}-{period_start_month}-{period_start_day}",
        f"{period_end_year}-{period_end_month}-{period_end_day}"
    )]

def sort_by_run_date(df: pd.DataFrame, oldest_to_newest=True) -> pd.DataFrame:
    return df.sort_values(by="run_date", ascending=oldest_to_newest)


if __name__ == "__main__":
    from .config import CONFIG

    analysis = ParkrunAnalysis(CONFIG)

    df = analysis.get_dataframe()

    print(df.head())