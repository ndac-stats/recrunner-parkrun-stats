import pandas as pd
from loguru import logger

from . import AnalysisConfig, Columns, ParsingConfig, StorageConfig, write_json_atomic
from .output import print_header


def get_milestones(df: pd.DataFrame, milestones: list[int]) -> pd.DataFrame:
    """
    Identify the exact run on which each athlete achieves a milestone.

    Args:
        df (pd.DataFrame): DataFrame with parkrun results.
        milestones (list[int]): List of recognised milestones.

    Returns:
        result (pd.DataFrame): All milestones for each runner.
    """
    results = df.copy()

    # Sort chronologically for each athlete
    results = results.sort_values([Columns.PARKRUN_ID, Columns.RUN_DATE]).copy()

    # Calculate cumulative run count
    results["run_count"] = results.groupby(Columns.PARKRUN_ID).cumcount() + 1

    # Identify milestone runs
    milestone_results = results[results["run_count"].isin(milestones)].copy()

    # Keep only relevant columns
    columns = [
        Columns.PARKRUN_ID,
        Columns.DISPLAY_NAME,
        "run_count",
        Columns.RUN_DATE,
    ]

    return milestone_results[columns].reset_index(drop=True)


def get_latest_milestones(
    df: pd.DataFrame, analysis_config: AnalysisConfig
) -> pd.DataFrame:
    """
    Return the latest milestone achieved by each athlete,
    irrespective of year or month.

    Athletes who have not achieved a milestone are excluded.

    Args:
        df (pd.DataFrame): DataFrame with parkrun results.
        analysis_config (AnalysisConfig): analysis configuration.

    Returns:
        result (pd.DataFrame): Latest milestone for each runner.
    """

    results = get_milestones(df, analysis_config.milestones)

    if results.empty:
        return results

    # Keep only the highest milestone achieved by each athlete
    latest_results = (
        results.sort_values("run_count")
        .groupby(Columns.PARKRUN_ID, as_index=False)
        .tail(1)
    )

    return latest_results.sort_values(["run_count", Columns.DISPLAY_NAME]).reset_index(
        drop=True
    )


def print_milestones(milestones: pd.DataFrame) -> None:
    """Print milestone stats for parkrunners.

    Args:
        milestones (pd.DataFrame): The output of `get_latest_milestones`.
    """
    print_header("Latest parkrun milestones")

    for _, row in milestones.iterrows():
        print(f"{row['display_name']:<25} {row['run_count']:>3} runs  ")

    print_header(f"Total milestones achieved: {len(milestones)}")


def save_milestones(
    milestones: pd.DataFrame, parsing: ParsingConfig, storage: StorageConfig
) -> None:
    """Save milestone statistics to a JSON file

    Args:
        milestones (pd.DataFrame): The output of `get_latest_milestones`.
        parsing (ParsingConfig): parsing configuration.
        storage (StorageConfig): storage configuration.
    """
    output_df = milestones.copy()

    output_df[Columns.RUN_DATE] = output_df[Columns.RUN_DATE].dt.strftime(
        parsing.date_format
    )

    write_json_atomic(
        output_df.to_dict(orient="records"),
        storage.milestones_file,
        storage,
    )

    logger.success(f"JSON report saved to: {storage.milestones_file}")


if __name__ == "__main__":
    import argparse

    from . import CONFIG, ParkrunAnalysis

    parser = argparse.ArgumentParser(description="Find the latest parkrun milestones")

    parser.add_argument(
        "--json", action="store_true", help="Generate json output of milestones"
    )

    parser.add_argument(
        "--text", action="store_true", help="Generate console output of milestones"
    )

    args = parser.parse_args()

    analysis = ParkrunAnalysis(CONFIG)

    df = analysis.get_dataframe()

    # Find the latest milestone for each athlete
    milestones = get_latest_milestones(df, analysis_config=CONFIG.analysis)

    # Display results
    if not args.text and not args.json:
        logger.warning("--text and --json not specified, no actions taken. Exiting...")

    if milestones.empty:
        logger.warning("No milestones achieved")

    if args.text:
        print_milestones(milestones)

    if args.json:
        save_milestones(milestones, CONFIG.parsing, CONFIG.storage)
