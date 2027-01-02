
from collections import defaultdict
from itertools import combinations

import pandas as pd

from . import Columns, CONFIG, ParkrunAnalysis, ParsingConfig, StorageConfig, write_json_atomic
from .output import print_header, print_sub_header


COUPLES = (
    ("David Visciglio", "Denise Visciglio"),
    ("Carol Fallon", "Dave Fallon"),
    ("Trevor Fitzgerald", "Patrice Thorpe"),
    ("Michelle DeBrenne", "Jacko Jackman"),
    ("Chris Drakard", "Tomas Drakard"),
    ("Lyn Chan", "Samii Chan"),
    ("Luke Jansons", "Maya Jansons"),
    ("Luke Jansons", "Molly Jansons"),
    ("Maya Jansons", "Molly Jansons"),
    ("Matthew Taylor", "Sarah Taylor"),
    ("Matthew Taylor", "Owen Taylor"),
    ("Matthew Taylor", "Daphne Taylor"),
    ("Sarah Taylor", "Owen Taylor"),
    ("Sarah Taylor", "Daphne Taylor"),
    ("Owen Taylor", "Daphne Taylor"),
    ("Ryan Bolton", "Sarah Bolton"),
    ("Roger Barton", "Teresa Barton"),
    ("Kellie Grady", "Wayne Grady"),
    ("Carole Walker", "John Walker"),
    ("Kate McCabe", "Liam McCabe"),
    ("Michael Walters", "Bel Nielsen"),
    ("Denny Stribling", "Krystie Stribling"),
    ("James O'Keefe", "Tamara O'Keefe"),
    ("Christine Waller", "Jeff Waller"),
    ("Emily Underwood", "Ihaka Underwood"),
)

class AttendanceAnalysis:
    """Analyse shared parkrun attendance between club members."""

    def __init__(
        self,
        df: pd.DataFrame,
        active_only: bool = False,
    ):
        """
        Args:
            df: DataFrame returned by ParkrunAnalysis.get_dataframe().
            active_only: If True, only include results from active members.
        """
        self.df = df.copy()

        if active_only:
            self.df = self.df[self.df[Columns.ACTIVE].fillna(False)]

        self.df = self.df.dropna(
            subset=[
                Columns.PARKRUN_ID,
                Columns.EVENT_ID,
                Columns.RUN_DATE,
            ]
        ).copy()

        self.df[Columns.PARKRUN_ID] = (
            self.df[Columns.PARKRUN_ID].astype(str)
        )

        self.df[Columns.RUN_DATE] = pd.to_datetime(
            self.df[Columns.RUN_DATE]
        ).dt.normalize()

        # One attendance per athlete per event per date.
        self.attendance = self.df[
            [
                Columns.PARKRUN_ID,
                Columns.DISPLAY_NAME,
                Columns.EVENT_ID,
                Columns.RUN_DATE,
            ]
        ].drop_duplicates(
            subset=[
                Columns.PARKRUN_ID,
                Columns.EVENT_ID,
                Columns.RUN_DATE,
            ]
        )

        # Athlete metadata.
        self.athletes = (
            self.attendance[
                [Columns.PARKRUN_ID, Columns.DISPLAY_NAME]
            ]
            .drop_duplicates(Columns.PARKRUN_ID)
            .set_index(Columns.PARKRUN_ID)
        )

        self.athlete_ids = sorted(self.athletes.index.tolist())

        # Number of unique parkrun attendances per athlete.
        self.run_counts = (
            self.attendance.groupby(Columns.PARKRUN_ID)
            .size()
            .to_dict()
        )

        # Map each event/date combination to its attendees.
        self.event_attendees = (
            self.attendance.groupby(
                [Columns.EVENT_ID, Columns.RUN_DATE]
            )[Columns.PARKRUN_ID]
            .apply(lambda x: sorted(set(x)))
        )

        self._pair_counts = None
        self._pair_dates = None

    def _calculate_pairs(self):
        """Calculate shared attendance for every possible athlete pair."""

        if self._pair_counts is not None:
            return

        pair_counts = defaultdict(int)
        pair_dates = defaultdict(list)

        for (_, run_date), attendees in self.event_attendees.items():
            for athlete_a, athlete_b in combinations(attendees, 2):
                pair = (athlete_a, athlete_b)

                pair_counts[pair] += 1
                pair_dates[pair].append(run_date)

        self._pair_counts = dict(pair_counts)
        self._pair_dates = {
            pair: sorted(dates)
            for pair, dates in pair_dates.items()
        }

    def _display_name(self, athlete_id: str) -> str:
        return self.athletes.loc[
            athlete_id, Columns.DISPLAY_NAME
        ]


    def _exclude_couples(
        self,
        df: pd.DataFrame,
        exclude_couples: bool = False,
    ) -> pd.DataFrame:
        """Remove couple pairings from output without changing calculations."""

        if not exclude_couples:
            return df

        # Normalise pairs so ordering doesn't matter.
        couples = {
            frozenset((name_a, name_b))
            for name_a, name_b in COUPLES
        }

        mask = df.apply(
            lambda row: frozenset(
                (row["athlete_a"], row["athlete_b"])
            ) not in couples,
            axis=1,
        )

        return df.loc[mask].reset_index(drop=True)


    def get_shared_attendance(self, exclude_couples: bool=False) -> pd.DataFrame:
        """
        Return shared attendance statistics for every possible pair.

        Args:
            exclude_couples (bool): Remove couples/relatives from results. Defaults to False.

        Returns:
            df (pd.DataFrame): Percentages:
                pct_a: Percentage of A's runs shared with B.
                pct_b: Percentage of B's runs shared with A.
                jaccard: Shared runs / unique combined runs.
        """

        self._calculate_pairs()

        rows = []

        for athlete_a, athlete_b in combinations(self.athlete_ids, 2):
            pair = (athlete_a, athlete_b)

            shared = self._pair_counts.get(pair, 0)

            runs_a = self.run_counts[athlete_a]
            runs_b = self.run_counts[athlete_b]

            union = runs_a + runs_b - shared

            rows.append({
                "athlete_a_id": athlete_a,
                "athlete_a": self._display_name(athlete_a),
                "athlete_b_id": athlete_b,
                "athlete_b": self._display_name(athlete_b),
                "shared_runs": shared,
                "runs_a": runs_a,
                "runs_b": runs_b,
                "pct_a": (
                    100 * shared / runs_a if runs_a else 0
                ),
                "pct_b": (
                    100 * shared / runs_b if runs_b else 0
                ),
                "jaccard": (
                    100 * shared / union if union else 0
                ),
            })

        result = (
            pd.DataFrame(rows)
            .sort_values(
                ["shared_runs", "jaccard"],
                ascending=False,
            )
            .reset_index(drop=True)
        )

        return self._exclude_couples(result, exclude_couples)

    @staticmethod
    def _longest_consecutive_sequence(
        dates: list[pd.Timestamp],
        interval_days: int = 7,
    ) -> tuple[int, pd.Timestamp | None, pd.Timestamp | None]:
        """
        Find the longest sequence of shared attendances separated
        by exactly interval_days.
        """

        if not dates:
            return 0, None, None

        best_length = 1
        best_start = dates[0]
        best_end = dates[0]

        current_length = 1
        current_start = dates[0]

        for previous, current in zip(dates, dates[1:]):
            gap = (current - previous).days

            if gap == interval_days:
                current_length += 1
            else:
                current_length = 1
                current_start = current

            if current_length > best_length:
                best_length = current_length
                best_start = current_start
                best_end = current

        return best_length, best_start, best_end

    def get_consecutive_shared_attendance(
        self,
        interval_days: int = 7,
        exclude_couples: bool = False
    ) -> pd.DataFrame:
        """
        Return longest consecutive shared attendance sequences.

        A sequence is consecutive when the same pair attends
        together exactly interval_days apart.
        """

        self._calculate_pairs()

        rows = []

        for pair, dates in self._pair_dates.items():
            length, start, end = (
                self._longest_consecutive_sequence(
                    dates,
                    interval_days,
                )
            )

            rows.append({
                "athlete_a_id": pair[0],
                "athlete_a": self._display_name(pair[0]),
                "athlete_b_id": pair[1],
                "athlete_b": self._display_name(pair[1]),
                "shared_runs": len(dates),
                "longest_streak": length,
                "streak_start": start,
                "streak_end": end,
            })

        columns = [
            "athlete_a_id",
            "athlete_a",
            "athlete_b_id",
            "athlete_b",
            "shared_runs",
            "longest_streak",
            "streak_start",
            "streak_end",
        ]

        if not rows:
            return pd.DataFrame(columns=columns)

        result = (
            pd.DataFrame(rows)
            .sort_values(
                ["longest_streak", "shared_runs"],
                ascending=False,
            )
            .reset_index(drop=True)
        )

        return self._exclude_couples(result, exclude_couples)

    def get_most_connected_members(self) -> pd.DataFrame:
        """
        Rank members by the number of distinct club members
        they have attended parkrun with.

        Also report total shared attendances across all partners.
        """

        self._calculate_pairs()

        partner_counts = defaultdict(int)
        connection_strength = defaultdict(int)

        for (athlete_a, athlete_b), shared in self._pair_counts.items():
            partner_counts[athlete_a] += 1
            partner_counts[athlete_b] += 1

            connection_strength[athlete_a] += shared
            connection_strength[athlete_b] += shared

        rows = []

        for athlete_id in self.athlete_ids:
            rows.append({
                "athlete_id": athlete_id,
                "athlete": self._display_name(athlete_id),
                "total_runs": self.run_counts[athlete_id],
                "connected_members": partner_counts[athlete_id],
                "connection_strength": connection_strength[athlete_id],
            })

        return (
            pd.DataFrame(rows)
            .sort_values(
                ["connected_members", "connection_strength"],
                ascending=False,
            )
            .reset_index(drop=True)
        )


def print_group_runs(attendance: AttendanceAnalysis, top_n: int) -> None:
    """Print group run stats.

    Args:
        attendance (AttendanceAnalysis): Instance of `AttendanceAnalysis`.
        top_n (int): Display top N results.
    """
    print_header("Shared Attendance Stats")

    print_sub_header("Top Shared Attendance Pairs (incl. couples/relatives)")
    shared = attendance.get_shared_attendance(exclude_couples=False)
    print(shared.head(top_n).to_string(index=False))
    print()

    print_sub_header("Top Shared Attendance Pairs (excl. couples/relatives)")
    shared = attendance.get_shared_attendance(exclude_couples=True)
    print(shared.head(top_n).to_string(index=False))
    print()

    min_run = 200
    print_sub_header(f"One Shared Attendance Pairs Where Both Athletes Have Completed {min_run} runs")
    shared = attendance.get_shared_attendance(exclude_couples=False)
    shared = shared[(shared["shared_runs"] == 1) & (shared["runs_a"] > min_run) & (shared["runs_b"] > min_run)]
    print(shared[["athlete_a", "runs_a", "athlete_b", "runs_b"]].to_string(index=False))
    print()

    print_sub_header("Longest consecutive attendance (incl. couples/relatives)")
    consecutive = attendance.get_consecutive_shared_attendance(exclude_couples=False)    
    print(consecutive.head(top_n).to_string(index=False))
    print()

    print_sub_header("Longest consecutive attendance (excl. couples/relatives)")
    consecutive = attendance.get_consecutive_shared_attendance(exclude_couples=True)    
    print(consecutive.head(top_n).to_string(index=False))
    print()

    print_sub_header("Most connected members")
    connected = attendance.get_most_connected_members()
    print(connected.head(top_n).to_string(index=False))


def save_group_runs(
    attendance: AttendanceAnalysis, parsing: ParsingConfig, storage: StorageConfig
) -> None:
    """
    Save average parkrun location results to a JSON file.

    Args:
        attendance (AttendanceAnalysis): Instance of `AttendanceAnalysis`.
        parsing: (ParsingConfig): parsing configuration.
        storage (StorageConfig): storage configuration.
    """
    shared_incl_couples = attendance.get_shared_attendance(exclude_couples=False)
    shared_excl_couples = attendance.get_shared_attendance(exclude_couples=True)

    min_run = 200
    one_common_run = attendance.get_shared_attendance(exclude_couples=False)
    one_common_run = one_common_run[(one_common_run["shared_runs"] == 1) & (one_common_run["runs_a"] > min_run) & (one_common_run["runs_b"] > min_run)]
    one_common_run = one_common_run[["athlete_a", "runs_a", "athlete_b", "runs_b"]]

    consecutive_incl_couples = attendance.get_consecutive_shared_attendance(exclude_couples=False)    
    consecutive_excl_couples = attendance.get_consecutive_shared_attendance(exclude_couples=True)    
    for consecutive in [consecutive_incl_couples, consecutive_excl_couples]:
        consecutive["streak_start"] = consecutive["streak_start"].dt.strftime(
            parsing.date_format
        )
        consecutive["streak_end"] = consecutive["streak_end"].dt.strftime(
            parsing.date_format
        )

    connected = attendance.get_most_connected_members()

    output = {}

    dfs = {
        "shared_including_couples": shared_incl_couples,
        "shared_excluding_couples": shared_excl_couples,
        "consecutive_including_couples": consecutive_incl_couples,
        "consecutive_excluding_couples": consecutive_excl_couples,
        "connected": connected,
    }

    for df_name, df in dfs.items():
        output[df_name] = df.head(10).to_dict(orient="records")

    output["one_common_run"] = {
        "min_run": min_run,
        "one_common_run": one_common_run.head(10).to_dict(orient="records")
    }

    write_json_atomic(
        output,
        storage.group_runs_file,
        storage,
    )

    logger.success(f"JSON report saved to: {storage.group_runs_file}")

if __name__ == "__main__":
    import argparse

    from loguru import logger

    from . import CONFIG, ParkrunAnalysis

    parser = argparse.ArgumentParser(description="Find groups of people who run together")

    parser.add_argument(
        "--json", action="store_true", help="Generate json output of group runs"
    )

    parser.add_argument(
        "--text", action="store_true", help="Generate console output of group runs"
    )

    parser.add_argument(
            "--top-n", type=int, help="Display top N results", default=5
        )

    args = parser.parse_args()

    analysis = ParkrunAnalysis(CONFIG)

    attendance = AttendanceAnalysis(
        analysis.get_dataframe(),
        active_only=True,
    )

    # Display results
    if not args.text and not args.json:
        logger.warning("--text and --json not specified, no actions taken. Exiting...")

    if args.text:
        print_group_runs(attendance, args.top_n)

    if args.json:
        save_group_runs(attendance, CONFIG.parsing, CONFIG.storage)