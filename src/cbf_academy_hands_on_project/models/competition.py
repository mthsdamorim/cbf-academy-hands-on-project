"""
Módulo que representa um modelo de dados para uma competição.

Exemplo de dados via JSON:

```json
{
  "competition_id" : 9,
  "season_id" : 281,
  "country_name" : "Germany",
  "competition_name" : "1. Bundesliga",
  "competition_gender" : "male",
  "competition_youth" : false,
  "competition_international" : false,
  "season_name" : "2023/2024",
  "match_updated" : "2024-09-28T20:46:38.893391",
  "match_updated_360" : "2025-07-06T04:26:07.636270",
  "match_available_360" : "2025-07-06T04:26:07.636270",
  "match_available" : "2024-09-28T20:46:38.893391"
}
```

"""

from datetime import datetime
from typing import Any, Optional

from pydantic import field_validator

from cbf_academy_hands_on_project.models.base import Base


class Competition(Base):
    """
    Modelo que representa uma competição
    """

    # fmt: off
    competition_id            : int
    season_id                 : int
    country_name              : str
    competition_name          : str
    competition_gender        : str
    competition_youth         : bool
    competition_international : bool
    season_name               : str
    match_updated             : datetime
    match_updated_360         : Optional[datetime]
    match_available_360       : Optional[datetime]
    match_available           : datetime
    # fmt: on

    @field_validator(
        "match_updated",
        "match_available",
        mode="before",
    )
    @classmethod
    def validate_datetime(cls, value: Any) -> datetime:
        """
        Valida se o valor é uma string e converte para datetime
        """
        if isinstance(value, str):
            return datetime.fromisoformat(value)
        return value

    @field_validator("match_updated_360", "match_available_360", mode="before")
    @classmethod
    def validate_datetime_360(cls, value: Any) -> Optional[datetime]:
        """
        Valida se o valor é uma string e converte para datetime
        """
        if value is None:
            return None
        if isinstance(value, str):
            return datetime.fromisoformat(value)
        return value
