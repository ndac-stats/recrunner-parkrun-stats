from dataclasses import dataclass, field
from pathlib import Path

# Project paths
ROOT = Path(__file__).resolve().parents[2]
WEBSITE_DATA_DIR = ROOT / "website" / "src" / "data"
PYTHON_DATA_DIR = ROOT / "src" / "ndac_parkrun_results" / "data"
STATS_DIR = WEBSITE_DATA_DIR / "statistics"


@dataclass(frozen=True)
class WebsiteConfig:
    base_url: str = "https://www.parkrun.com.au/parkrunner"
    results_path: str = "all"
    timeout: int = 35

    headers: dict[str, str] = field(
        default_factory=lambda: {
            "User-Agent": "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:109.0) Gecko/20100101 Firefox/116.0"
        }
    )


@dataclass(frozen=True)
class RequestConfig:
    min_delay: int = 15
    max_delay: int = 20
    retry_count: int = 3
    backoff_factor: int = 2


@dataclass(frozen=True)
class StorageConfig:
    json_indent: int = 4
    ensure_ascii: bool = False

    # data source files
    athletes_file: Path = WEBSITE_DATA_DIR / "athletes.json"
    results_file: Path = WEBSITE_DATA_DIR / "results.json"
    events_file: Path = WEBSITE_DATA_DIR / "events.json"
    events_override_file: Path = WEBSITE_DATA_DIR / "events-override.json"
    yellow_tops_file: Path = WEBSITE_DATA_DIR / "yellow-tops.json"
    australian_states_file: Path = (
        PYTHON_DATA_DIR / "australian_states" / "STE_2026_AUST_GDA2020.shp"
    )

    # statistic files
    milestones_file: Path = STATS_DIR / "milestones.json"
    average_location_file: Path = STATS_DIR / "average_location.json"
    average_finisher_file: Path = STATS_DIR / "average_finisher.json"
    wilson_index_event_file: Path = STATS_DIR / "wilson_index_event.json"
    p_index_file: Path = STATS_DIR / "p_index.json"
    attendance_streak_file: Path = STATS_DIR / "attendance_streak.json"
    event_distances_file: Path = STATS_DIR / "event_distances.json"
    group_runs_file: Path = STATS_DIR / "group_runs.json"


@dataclass(frozen=True)
class ParsingConfig:
    date_format: str = "%d/%m/%Y"


@dataclass(frozen=True)
class AnalysisConfig:
    milestones: list[int] = field(
        default_factory=lambda: [25] + [milestone for milestone in range(50, 1000, 50)]
    )
    home_location: tuple[float, float] = -34.77507868373446, 138.6388169905678


@dataclass(frozen=True)
class AppConfig:
    website: WebsiteConfig = field(default_factory=WebsiteConfig)
    requests: RequestConfig = field(default_factory=RequestConfig)
    storage: StorageConfig = field(default_factory=StorageConfig)
    parsing: ParsingConfig = field(default_factory=ParsingConfig)
    analysis: AnalysisConfig = field(default_factory=AnalysisConfig)


# Default application configuration
CONFIG = AppConfig()
