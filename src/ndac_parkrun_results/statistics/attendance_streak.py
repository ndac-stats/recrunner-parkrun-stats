"""Calculate attendance streaks."""

from datetime import date, datetime

import pandas as pd
from loguru import logger

from .output import print_header

from . import (
    StorageConfig,
    write_json_atomic,
    Columns,
    ParsingConfig,
)


def calculate_attendance_streaks(
    df: pd.DataFrame,
) -> pd.DataFrame:
    """Calculate the longest consecutive Saturday attendance
    streak for every athlete.

    Non-Saturday parkrun attendances are ignored completely.

    Args:
        df (pd.DataFrame): DataFrame containing parkrun results.

    Returns:
        breakdown (pd.DataFrame): DataFrame containing each athlete's longest streak,
        current streak and relevant streak dates.
    """

    columns = [
        Columns.PARKRUN_ID,
        Columns.DISPLAY_NAME,
        "longest_streak",
        "longest_streak_start",
        "longest_streak_end",
        "current_streak",
        "current_streak_start",
    ]

    if df.empty:
        return pd.DataFrame(columns=columns)

    results = df.copy()

    # Only count Saturday (=5) attendances
    results = results[results[Columns.RUN_DATE].dt.day_of_week == 5].copy()

    if results.empty:
        return pd.DataFrame(columns=columns)

    # One attendance per athlete per Saturday
    results = results.drop_duplicates(subset=[Columns.PARKRUN_ID, Columns.RUN_DATE])

    results[Columns.RUN_DATE] = results[Columns.RUN_DATE].dt.normalize()

    athlete_results = []

    for _athlete_id, athlete_df in results.groupby(Columns.PARKRUN_ID):
        dates = sorted(athlete_df[Columns.RUN_DATE].unique())

        streaks = []
        streak_start = dates[0]
        previous_date = dates[0]
        streak_length = 1

        for current_date in dates[1:]:
            # Consecutive Saturdays are exactly 7 days apart
            if (current_date - previous_date).days == 7:
                streak_length += 1
            else:
                streaks.append(
                    (
                        streak_length,
                        streak_start,
                        previous_date,
                    )
                )

                streak_length = 1
                streak_start = current_date

            previous_date = current_date

        # Append final streak
        streaks.append(
            (
                streak_length,
                streak_start,
                previous_date,
            )
        )

        # Find longest streak
        longest = max(streaks, key=lambda x: x[0])

        # Current streak is the streak ending on the
        # most recent Saturday in the dataframe
        current = streaks[-1]

        # Get athlete display name
        display_name = (
            athlete_df[Columns.DISPLAY_NAME].iloc[0]
            if Columns.DISPLAY_NAME in athlete_df.columns
            else None
        )

        athlete_results.append(
            {
                "display_name": display_name,
                "longest_streak": longest[0],
                "longest_streak_start": longest[1],
                "longest_streak_end": longest[2],
                "current_streak": current[0],
                "current_streak_start": current[1],
            }
        )

    return (
        pd.DataFrame(athlete_results)
        .sort_values(
            "longest_streak",
            ascending=False,
        )
        .reset_index(drop=True)
    )


def print_attendance_streaks(breakdown: pd.DataFrame, top_n: int = 10) -> None:
    """
    Print attendance streaks.

    Args:
        breakdown (pd.DataFrame): attendance streak info
        top_n (int): Display the top N results. Defaults to 10.
    """
    print_header("parkrun Attendance Streaks")
    print("* Consecutive Saturday's, doesn't count special events")
    print()

    print_header(f"All Time Attendance Streak (Top {top_n})")
    print(
        breakdown.sort_values("longest_streak", ascending=False)
        .head(top_n)
        .drop(columns=["current_streak", "current_streak_start"])
    )
    print()

    print_header(f"Current Attendance Streak (Top {top_n})")
    print(
        breakdown.sort_values("current_streak", ascending=False)
        .head(top_n)
        .drop(columns=["longest_streak", "longest_streak_start", "longest_streak_end"])
    )


def save_attendance_streaks(breakdown: pd.DataFrame, parsing: ParsingConfig, storage: StorageConfig) -> None:
    """
    Save attendance streak results to a JSON file.

    Args:
        df (pd.DataFrame): attendance streak info
        parsing (ParsingConfig): parsing configuration.
        storage (StorageConfig): storage configuration.
    """
    all_time_result = (
        breakdown.sort_values("longest_streak", ascending=False)
        .to_dict(orient="records")
    )
    current_result = (
        breakdown.sort_values("current_streak", ascending=False)
        .to_dict(orient="records")
    )

    output = {"all_time": [], "current": []}

    result_types = {
        "all_time": all_time_result,
        "current": current_result,
    }

    for result_type, result in result_types.items():
        for row in result:
            parsed_row = {}
            for key, value in row.items():
                if isinstance(value, (date, datetime)):
                    parsed_row[key] = value.strftime(parsing.date_format)
                else:
                    parsed_row[key] = value
            output[result_type].append(parsed_row)

    write_json_atomic(output, storage.attendance_streak_file, storage)

    logger.success(f"Results saved to {storage.attendance_streak_file}")


if __name__ == "__main__":
    import argparse

    from loguru import logger

    from . import CONFIG, ParkrunAnalysis

    parser = argparse.ArgumentParser(description="Calculate attendance streaks")

    parser.add_argument(
        "--json",
        action="store_true",
        help="Generate json output for attendance streaks",
    )

    parser.add_argument(
        "--text",
        action="store_true",
        help="Generate console output for attendance streaks",
    )

    parser.add_argument(
        "--top-n",
        type=int,
        help="Display the top N results in the --text output. Defaults to 10 if not specified."
    )

    args = parser.parse_args()

    analysis = ParkrunAnalysis(CONFIG)

    df = analysis.get_dataframe()

    breakdown = calculate_attendance_streaks(df)

    # Display results
    if not args.text and not args.json:
        logger.warning("--text and --json not specified, no actions taken. Exiting...")

    if args.text:
        top_n = args.top_n if args.top_n else 10
        print_attendance_streaks(breakdown, top_n)

    if args.json:
        save_attendance_streaks(breakdown, CONFIG.parsing, CONFIG.storage)
