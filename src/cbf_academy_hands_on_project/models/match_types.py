"""
Módulo com modelos para tipos e subtipos de partidas.

Representa os objetos auxiliares utilizados nas partidas do StatsBomb.
"""

from typing import List, Optional

from pydantic import Field

from cbf_academy_hands_on_project.models.base import Base

# fmt: off


class Country(Base):
    """Informações de um país"""

    id   : int
    name : str


class Manager(Base):
    """Informações de um técnico/treinador"""

    id       : int
    name     : str
    nickname : Optional[str]
    dob      : Optional[str]  # Data de nascimento em formato YYYY-MM-DD
    country  : Optional[Country] = Field(default=None)


class CompetitionInfo(Base):
    """Informações básicas da competição"""

    competition_id   : int
    country_name     : str
    competition_name : str


class SeasonInfo(Base):
    """Informações da temporada"""

    season_id   : int
    season_name : str


class CompetitionStage(Base):
    """Fase da competição"""

    id   : int
    name : str


class Stadium(Base):
    """Informações do estádio"""

    id      : int
    name    : str
    country : Optional[Country] = Field(default=None)


class Referee(Base):
    """Informações do árbitro"""

    id      : int
    name    : str
    country : Optional[Country] = Field(default=None)


class MatchMetadata(Base):
    """Metadados da partida"""

    data_version           : Optional[str] = Field(default=None)
    shot_fidelity_version  : Optional[str] = Field(default=None)
    xy_fidelity_version    : Optional[str] = Field(default=None)


class HomeTeam(Base):
    """Informações do time da casa"""

    home_team_id     : int
    home_team_name   : str
    home_team_gender : str
    home_team_group  : Optional[str] = Field(default=None)
    country          : Optional[Country] = Field(default=None)


class AwayTeam(Base):
    """Informações do time visitante"""

    away_team_id     : int
    away_team_name   : str
    away_team_gender : str
    away_team_group  : Optional[str] = Field(default=None)
    country          : Optional[Country] = Field(default=None)


# fmt: on
