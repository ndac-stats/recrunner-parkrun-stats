from dataclasses import dataclass
from datetime import date
from enum import StrEnum, auto
from typing import Any

from .config import ParsingConfig

type ParkrunID = str
type ParkrunnerResultHistory = list[ParkrunResult]


@dataclass
class Parkrunner:
    parkrun_id: ParkrunID
    first_name: str
    last_name: str
    display_name: str
    gender: str
    parkrun_join_date: date
    active: bool

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Parkrunner":
        """Create a Parkrunner instance from a dictionary."""

        data = data.copy()

        # Convert ISO date string to date object
        if isinstance(data["parkrun_join_date"], str):
            data["parkrun_join_date"] = date.fromisoformat(data["parkrun_join_date"])

        return cls(**data)

    def to_dict(self, parsing_config: ParsingConfig) -> dict:
        return {
            "parkrun_id": self.parkrun_id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "display_name": self.display_name,
            "gender": self.gender,
            "parkrun_join_date": self.parkrun_join_date.strftime(
                parsing_config.date_format
            ),
            "active": self.active,
        }


@dataclass
class ParkrunResult:
    parkrun_id: ParkrunID
    event: str
    run_date: date
    run_number: int
    position: int
    time_seconds: int
    age_grade: float
    pb: bool

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ParkrunResult":
        """Create a ParkrunResult from a dictionary."""

        data = data.copy()

        # Convert date string
        if isinstance(data["run_date"], str):
            data["run_date"] = date.fromisoformat(data["run_date"])

        # Convert time string HH:MM:SS to seconds
        if isinstance(data["time_seconds"], str):
            parts = data["time_seconds"].split(":")
            data["time_seconds"] = (
                int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
            )

        return cls(**data)

    def to_dict(self, parsing_config: ParsingConfig) -> dict:
        """Convert result to a JSON-compatible dictionary."""

        return {
            "parkrun_id": self.parkrun_id,
            "event": self.event,
            "run_date": self.run_date.strftime(parsing_config.date_format),
            "run_number": self.run_number,
            "position": self.position,
            "time_seconds": self.time_seconds,
            "age_grade": self.age_grade,
            "pb": self.pb,
        }

    @property
    def formatted_time(self) -> str:
        """Return finish time as HH:MM:SS."""

        hours, remainder = divmod(self.time_seconds, 3600)
        minutes, seconds = divmod(remainder, 60)

        return f"{hours:02}:{minutes:02}:{seconds:02}"


class Countries(StrEnum):
    WORLD = auto()
    AUSTRALIA = auto()
    AUSTRIA = auto()
    CANADA = auto()
    DENMARK = auto()
    FINLAND = auto()
    FRANCE = auto()
    GERMANY = auto()
    IRELAND = auto()
    ITALY = auto()
    JAPAN = auto()
    LITHUANIA = auto()
    MALAYSIA = auto()
    NETHERLANDS = auto()
    NEW_ZEALAND = auto()
    NORWAY = auto()
    POLAND = auto()
    RUSSIA = auto()
    SINGAPORE = auto()
    SOUTH_AFRICA = auto()
    SWEDEN = auto()
    UK = auto()
    USA = auto()


COUNTRY_CODES = {
    0: Countries.WORLD,
    3: Countries.AUSTRALIA,
    4: Countries.AUSTRIA,
    14: Countries.CANADA,
    23: Countries.DENMARK,
    30: Countries.FINLAND,
    31: Countries.FRANCE,
    32: Countries.GERMANY,
    42: Countries.IRELAND,
    44: Countries.ITALY,
    46: Countries.JAPAN,
    54: Countries.LITHUANIA,
    57: Countries.MALAYSIA,
    64: Countries.NETHERLANDS,
    65: Countries.NEW_ZEALAND,
    67: Countries.NORWAY,
    74: Countries.POLAND,
    79: Countries.RUSSIA,
    82: Countries.SINGAPORE,
    85: Countries.SOUTH_AFRICA,
    88: Countries.SWEDEN,
    97: Countries.UK,
    98: Countries.USA,
}


class AustralianStates(StrEnum):
    NSW = "New South Wales"
    VIC = "Victoria"
    QLD = "Queensland"
    SA = "South Australia"
    WA = "Western Australia"
    TAS = "Tasmania"
    NT = "Northern Territory"
    ACT = "Australian Capital Territory"
