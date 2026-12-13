import pandas as pd

from . import AnalysisConfig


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
    import argparse

    from loguru import logger

    from . import CONFIG, ParkrunAnalysis


    parser = argparse.ArgumentParser(
        description="Find monthly parkrun milestones"
    )

    parser.add_argument(
        "--year",
        type=int,
        required=True,
        help="Year to filter milestones to"
    )

    parser.add_argument(
        "--month",
        type=int,
        required=True,
        choices=range(1, 13),
        help="Month to filter milestones to"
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

    # Find monthly milestones
    milestones = get_monthly_milestones(
        df,
        year=args.year,
        month=args.month,
        analysis_config=CONFIG.analysis
    )

    # Display results
    if not args.text and not args.json:
        logger.warning("--text and --json not specified, no actions taken. Exiting...")
    if args.text:
        if milestones.empty:
            logger.info(f"No milestones achieved in {args.year}-{args.month:02d}")

        else:
            logger.info(f"Parkrun milestones for {args.year}-{args.month:02d}")

            for _, row in milestones.iterrows():
                logger.info(
                    f"{row['display_name']:<25} "
                    f"{row['run_count']:>3} runs  "
                )

            logger.info(f"Total milestones achieved: {len(milestones)}")

    if args.json:
        output_columns = [
            "parkrun_id",
            "display_name",
            "run_count",
        ]
        
        output_df = milestones.copy()
        output_df["run_date"] = output_df["run_date"].dt.strftime(CONFIG.parsing.date_format)

        json_str = output_df.to_json(
            orient="records",
            indent=CONFIG.storage.json_indent,
        ).replace(r"\/", "/")

        with open(CONFIG.storage.milestones_file, mode="w") as milestone_fp:
            milestone_fp.write(json_str)

        logger.info(f"JSON report saved to: {CONFIG.storage.milestones_file}")
