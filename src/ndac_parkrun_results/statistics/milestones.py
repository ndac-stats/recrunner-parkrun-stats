import pandas as pd

from . import CONFIG, AnalysisConfig


def get_milestones(df: pd.DataFrame, milestones: list[int]):
    """
    Identify the exact run on which each athlete
    achieves a milestone.

    Each row in df represents one parkrun result.
    """
    # Work with a copy
    results = df.copy()


    # Sort chronologically for each athlete
    results = results.sort_values(
        ["parkrun_id", "run_date"]
    ).copy()

    # Calculate cumulative run count
    results["run_count"] = (
        results.groupby("parkrun_id")
        .cumcount() + 1
    )

    # Identify milestone runs
    milestone_results = results[
        results["run_count"].isin(milestones)
    ].copy()

    # Keep only relevant columns
    columns = [
        "parkrun_id",
        "display_name",
        "run_count",
        "run_date",
        "event",
        "time_seconds",
    ]

    return milestone_results[columns].reset_index(
        drop=True
    )


def get_monthly_milestones(
    df: pd.DataFrame,
    year: int,
    month: int,
    analysis_config: AnalysisConfig
):
    """
    Return athletes who achieved a milestone
    during a specific calendar month.
    """

    results = get_milestones(df, analysis_config.milestones)

    monthly_results = results[
        (results["run_date"].dt.year == year)
        & (results["run_date"].dt.month == month)
    ].copy()

    return monthly_results.sort_values(
        ["run_count", "display_name"]
    ).reset_index(drop=True)

if __name__ == "__main__":
    from loguru import logger

    from . import ParkrunAnalysis


    YEAR = 2026
    MONTH = 12

    analysis = ParkrunAnalysis(CONFIG.storage)

    df = analysis.get_dataframe()

    # Find monthly milestones
    milestones = get_monthly_milestones(
        df,
        year=YEAR,
        month=MONTH,
        analysis_config=CONFIG.analysis
    )

    # Display results
    if milestones.empty:
        logger.info(f"No milestones achieved in {YEAR}-{MONTH:02d}")

    else:
        logger.info(f"Parkrun milestones for {YEAR}-{MONTH:02d}")

        for _, row in milestones.iterrows():
            logger.info(
                f"{row['display_name']:<25} "
                f"{row['run_count']:>3} runs  "
            )

        logger.info(f"Total milestones achieved: {len(milestones)}")
