"""Calculate year in review statistics."""

import pandas as pd

from . import format_time, filter_parkruns, Columns


def get_best_performance(
    df: pd.DataFrame,
    column: str,
    ascending: bool = True,
) -> dict | None:
    """
    Return the best result for a given performance column.
    
    Args:
        df (pd.DataFrame): DataFrame of parkrun results.
        column (str): Name of column to find best (least) value.
        ascending (bool): Sort the column in ascending order. Defaults to True.

    Returns:
        best_performance (dict | None): Best performance, or None if no values exist.
    """

    valid = df.dropna(subset=[column])

    if valid.empty:
        return None

    result = valid.sort_values(
        column,
        ascending=ascending,
    ).iloc[0]

    return {
        "name": result[Columns.DISPLAY_NAME],
        "event": result[Columns.EVENT],
        "state": (
            str(result[Columns.STATE])
            if pd.notna(result.get(Columns.STATE))
            else None
        ),
        "date": result[Columns.RUN_DATE],
        "time": format_time(result[Columns.TIME_SECONDS]),
        "age_grade": round(float(result[Columns.AGE_GRADE]), 4),
    }


def get_monthly_statistics(df: pd.DataFrame, year: int) -> dict:
    """
    Calculate monthly participation.

    Args:
        df (pd.DataFrame): DataFrame of parkrun results.
        year (int): Year to calculate monthly results for.
    
    Returns:
        monthly_results (dict): breakdown of results by month.
    """

    monthly = (
        df.assign(month=df[Columns.RUN_DATE].dt.month)
        .groupby("month")
        .size()
    )

    if monthly.empty:
        return {}

    busiest_count = monthly.max()

    return {
        "busiest_month": pd.Timestamp(
            year=year,
            month=int(monthly.idxmax()),
            day=1,
        ).strftime("%B"),
        "busiest_month_runs": int(busiest_count),
        "monthly_runs": {
            pd.Timestamp(
                year=year,
                month=int(month),
                day=1,
            ).strftime("%B"): int(count)
            for month, count in monthly.items()
        },
    }


def get_popular_events(df: pd.DataFrame) -> list[dict]:
    """
    Rank parkrun events by number of club appearances.

    Args:
        df (pd.DataFrame): DataFrame of parkrun results.

    Returns:
        events (list[dict]): Breakdown of events attended.
    """

    events = (
        df.groupby(
            [Columns.EVENT, "event_location", Columns.STATE, Columns.COUNTRY],
            dropna=False,
        )
        .size()
        .reset_index(name="appearances")
        .sort_values(
            ["appearances", Columns.EVENT],
            ascending=[False, True],
        )
    )

    return [
        {
            "event": row.event,
            "location": row.event_location,
            "state": (
                str(row.state) if pd.notna(row.state) else None
            ),
            "country": row.country,
            "appearances": int(row.appearances),
        }
        for row in events.itertuples(index=False)
    ]


def generate_year_in_review(
    df: pd.DataFrame,
    year: int
) -> dict:
    """
    Generate the club's annual parkrun statistics.

    Args:
        df (pd.DataFrame): DataFrame of parkrun results.
        year (int): Year to calculate results for.

    Returns:
        summary (dict): Summary of parkrun year.
    """

    # Ensure dates are datetime values.
    df = df.copy()

    # Restrict all calculations to the calendar year.
    df = df[
        df[Columns.RUN_DATE].between(
            pd.Timestamp(f"{year}-01-01"),
            pd.Timestamp(f"{year}-12-31"),
        )
    ].copy()

    if df.empty:
        raise ValueError(f"No parkrun results found for {year}.")

    # Exclude results with invalid times/grades only from
    # their respective averages and performance calculations.
    valid_times = df.dropna(subset=[Columns.TIME_SECONDS])
    valid_grades = df.dropna(subset=[Columns.AGE_GRADE])

    # Participation.
    total_runs = len(df)
    total_members = df[Columns.PARKRUN_ID].nunique()

    # Location statistics.
    unique_events = df[Columns.EVENT].nunique()

    # Average performance.
    average_time = (
        float(valid_times[Columns.TIME_SECONDS].mean())
        if not valid_times.empty
        else None
    )

    average_age_grade = (
        float(valid_grades[Columns.AGE_GRADE].mean())
        if not valid_grades.empty
        else None
    )

    # Gender-specific results.
    male_results = filter_parkruns(df, gender="Male")
    female_results = filter_parkruns(df, gender="Female")

    fastest_male = get_best_performance(
        male_results, Columns.TIME_SECONDS
    )

    fastest_female = get_best_performance(
        female_results, Columns.TIME_SECONDS
    )

    highest_age_grade_male = get_best_performance(
        male_results, Columns.AGE_GRADE, ascending=False
    )

    highest_age_grade_female = get_best_performance(
        female_results, Columns.AGE_GRADE, ascending=False
    )

    # Location and participation.
    monthly = get_monthly_statistics(df, year)
    popular_events = get_popular_events(df)

    # Assemble the report.
    report = {
        "year": year,

        "participation": {
            "total_parkruns": int(total_runs),
            "unique_members": int(total_members),
        },

        "monthly_statistics": monthly,

        "locations": {
            "different_locations": int(unique_events),
            "popular_events": popular_events,
            "most_popular_event": (
                popular_events[0] if popular_events else None
            )
        },

        "averages": {
            "average_finishing_time": format_time(
                average_time
            ),
            "average_finishing_time_seconds": (
                round(average_time, 2)
                if average_time is not None else None
            ),
            "average_age_grade": (
                round(average_age_grade, 4)
                if average_age_grade is not None else None
            ),
        },

        "fastest_times": {
            "male": fastest_male,
            "female": fastest_female,
        },

        "highest_age_grades": {
            "male": highest_age_grade_male,
            "female": highest_age_grade_female,
        },
    }

    return report


def print_year_in_review_stats(report: pd.DataFrame) -> None:
    """
    Print year in review stats

    Args:
        report (pd.DataFrame): year in review info
    """
    print()
    print("=" * 55)
    print(f"        PARKRUN CLUB year IN REVIEW {report['year']}")
    print("=" * 55)

    participation = report["participation"]
    locations = report["locations"]
    averages = report["averages"]

    print("\nPARTICIPATION")
    print("-" * 55)
    print(f"Total parkruns: {participation['total_parkruns']:,}")
    print(f"Club members: {participation['unique_members']:,}")

    print("\nMONTHLY STATISTICS")
    print("-" * 55)
    monthly = report["monthly_statistics"]
    month_data = monthly["monthly_runs"]

    for month, run_count in month_data.items():
        print(f"{month:<12}: {run_count} runs {"(Busiest)" if month == monthly.get('busiest_month') else ""}")

    print("\nLOCATIONS")
    print("-" * 55)
    print(
        f"Different locations: "
        f"{locations['different_locations']}"
    )

    popular = locations["most_popular_event"]
    if popular:
        print(
            f"Most popular parkrun: {popular['event']} "
            f"({popular['appearances']} appearances)"
        )

    print("\nAVERAGES")
    print("-" * 55)
    print(
        f"Average finishing time: "
        f"{averages['average_finishing_time']}"
    )
    print(
        f"Average age grade: "
        f"{averages['average_age_grade']*100}%"
    )

    print("\nFASTEST TIMES")
    print("-" * 55)
    for gender, result in report["fastest_times"].items():
        if result:
            print(
                f"{gender.title()}: {result['name']} - "
                f"{result['time']} at {result['event']}"
            )

    print("\nHIGHEST AGE GRADES")
    print("-" * 55)
    for gender, result in report["highest_age_grades"].items():
        if result:
            print(
                f"{gender.title()}: {result['name']} - "
                f"{result['age_grade']*100}% at {result['event']}"
            )

    print("\n" + "=" * 55)


if __name__ == "__main__":
    import argparse

    from . import CONFIG, ParkrunAnalysis

    parser = argparse.ArgumentParser(description="Calculate year in review stats")
    
    parser.add_argument(
        "--year",
        type=int,
        help="Generate stats for the given year",
        required=True
    )

    args = parser.parse_args()

    analysis = ParkrunAnalysis(CONFIG)

    df = analysis.get_dataframe()

    breakdown = generate_year_in_review(df, args.year)

    print_year_in_review_stats(breakdown)
