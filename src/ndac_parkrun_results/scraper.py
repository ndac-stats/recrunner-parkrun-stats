import requests
from bs4 import BeautifulSoup
from loguru import logger
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .config import AppConfig, RequestConfig, WebsiteConfig
from .parkrun_types import Parkrunner, ParkrunnerResultHistory
from .parser import parse_results


def create_session(
    website_config: WebsiteConfig, request_config: RequestConfig
) -> requests.Session:
    """Create a configured HTTP session

    Args:
        website_config (WebsiteConfig): website configuration
        request_config (RequestConfig): request configuration

    Returns:
        requests.Session: an active and configured requests session
    """
    session = requests.Session()
    session.headers.update(website_config.headers)

    retry_strategy = Retry(
        total=request_config.retry_count,
        backoff_factor=request_config.backoff_factor,
        backoff_jitter=request_config.max_delay,
        status_forcelist=[405, 429, 500, 502, 503, 504],
        allowed_methods=["GET"],
        respect_retry_after_header=True,
    )

    adapter = HTTPAdapter(max_retries=retry_strategy)

    session.mount("https://", adapter)
    session.mount("http://", adapter)

    return session


def fetch_athlete(
    session: requests.Session, athlete: Parkrunner, config: AppConfig
) -> ParkrunnerResultHistory:
    """Requests the results page for a given athlete and extracts each result.

    Args:
        session (requests.Session): active requests session
        athlete (Parkrunner): athlete to retrieve results for
        config (AppConfig): app configuration

    Returns:
        results (ParkrunnerResultHistory): list of parkrun results for the athlete
    """
    url = (
        f"{config.website.base_url}/{athlete.parkrun_id}/{config.website.results_path}"
    )
    logger.debug(f"{athlete.display_name} URL: {url}")
    response = session.get(url, timeout=config.website.timeout)
    logger.debug(
        f"Got {response.status_code} response for ID {athlete.parkrun_id} ({athlete.display_name}) request"
    )

    response.raise_for_status()

    soup = BeautifulSoup(response.content, "html.parser")

    return parse_results(soup, athlete.parkrun_id, config.parsing)
