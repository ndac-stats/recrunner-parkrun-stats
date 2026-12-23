"""Fetch public parkrun athlete histories and publish a small JSON snapshot."""

import random
import time

from loguru import logger
from requests import RequestException

from .config import CONFIG
from .parkrun_types import ParkrunID, Parkrunner, ParkrunnerResultHistory
from .scraper import create_session, fetch_athlete
from .storage import read_athletes, update_athlete_results, write_failed_athletes


def main():
    athletes = read_athletes(CONFIG.storage)
    session = create_session(CONFIG.website, CONFIG.requests)

    active_athletes = []
    for athlete in athletes:
        if athlete.active:
            active_athletes.append(athlete)
        else:
            logger.info(f"Skipping {athlete.display_name} (inactive)")

    new_results: dict[ParkrunID, ParkrunnerResultHistory] = {}
    failures: dict[ParkrunID, str] = {}
    failed_athletes: list[Parkrunner] = []

    try:
        for index, athlete in enumerate(active_athletes):
            try:
                results = fetch_athlete(session, athlete, CONFIG)
                new_results[athlete.parkrun_id] = results
                logger.success(
                    f"Fetched {athlete.parkrun_id} ({athlete.display_name}): {len(results)} results"
                )

            except RequestException as exc:
                failed_athletes.append(athlete)
                failures[athlete.parkrun_id] = f"{athlete.parkrun_id}: {exc}"
                logger.exception(
                    f"Failed to fetch athlete data for {athlete.parkrun_id} ({athlete.display_name}): {exc}"
                )

            # A deliberate pause between requests to avoid hammering the site.
            if index < len(active_athletes) - 1:
                human_like_delay = (
                    random.randrange(
                        CONFIG.requests.min_delay, CONFIG.requests.max_delay
                    )
                    + random.random()
                )
                logger.debug(f"Sleeping for {human_like_delay:.2f} seconds")
                time.sleep(human_like_delay)
    finally:
        session.close()

    # Do not overwrite a previously good snapshot if every request failed.
    if not new_results:
        raise SystemExit(
            "Every athlete request failed; existing data was left untouched."
        )

    # update results of successfully scraped athlete data
    update_athlete_results(new_results, CONFIG.storage, CONFIG.parsing)

    # write temp athletes file of unsuccessfully scraped athlete data
    write_failed_athletes(failed_athletes, CONFIG.storage, CONFIG.parsing)

    logger.info("Results update complete")
    logger.info(f"Successfully updated results for {len(new_results)} athlete(s)")
    if failures:
        logger.warning(f"Failed to update results for {len(failures)} athlete(s)")
        logger.info("Summary of failures")
        for athlete_id, failure_reason in failures.items():
            logger.warning(f"ID {athlete_id}: {failure_reason}")


if __name__ == "__main__":
    main()
