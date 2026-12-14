import pandas as pd

from . import AnalysisConfig


def get_milestones(df: pd.DataFrame, milestones: list[int]):
    """
    Identify the exact run on which each athlete
    achieves a milestone.

    Each row in df represents one parkrun result.
    """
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
    ]

    return milestone_results[columns].reset_index(drop=True)


def get_latest_milestones(
    df: pd.DataFrame,
    analysis_config: AnalysisConfig
):
    """
    Return the latest milestone achieved by each athlete,
    irrespective of year or month.

    Athletes who have not achieved a milestone are excluded.
    """

    results = get_milestones(
        df,
        analysis_config.milestones
    )

    if results.empty:
        return results

    # Keep only the highest milestone achieved by each athlete
    latest_results = (
        results.sort_values("run_count")
        .groupby("parkrun_id", as_index=False)
        .tail(1)
    )

    return latest_results.sort_values(
        ["run_count", "display_name"]
    ).reset_index(drop=True)


if __name__ == "__main__":
    import argparse

    from loguru import logger

    from . import CONFIG, ParkrunAnalysis

    parser = argparse.ArgumentParser(
        description="Find the latest parkrun milestones"
    )

    parser.add_argument(
        "--json",
        action="store_true",
        help="Generate json output of milestones"
    )

    parser.add_argument(
        "--text",
        action="store_true",
        help="Generate console output of milestones"
    )

    args = parser.parse_args()

    analysis = ParkrunAnalysis(CONFIG)

    df = analysis.get_dataframe()

    # Find the latest milestone for each athlete
    milestones = get_latest_milestones(
        df,
        analysis_config=CONFIG.analysis
    )

    # Display results
    if not args.text and not args.json:
        logger.warning(
            "--text and --json not specified, no actions taken. Exiting..."
        )

    if args.text and not milestones.empty:
        logger.info("Latest parkrun milestones")

        for _, row in milestones.iterrows():
            logger.info(
                f"{row['display_name']:<25} "
                f"{row['run_count']:>3} runs  "
            )

        logger.info(
            f"Total milestones achieved: {len(milestones)}"
        )

    if args.json and not milestones.empty:
        output_df = milestones.copy()

        output_df["run_date"] = (
            output_df["run_date"]
            .dt.strftime(CONFIG.parsing.date_format)
        )

        json_str = output_df.to_json(
            orient="records",
            indent=CONFIG.storage.json_indent,
        ).replace(r"\/", "/")

        with open(
            CONFIG.storage.milestones_file,
            mode="w"
        ) as milestone_fp:
            milestone_fp.write(json_str)

        logger.info(
            f"JSON report saved to: {CONFIG.storage.milestones_file}"
        )
