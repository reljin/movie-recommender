from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class HealthResponseDTO:
    status: str
    database: dict[str, Any]
    integrations: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
