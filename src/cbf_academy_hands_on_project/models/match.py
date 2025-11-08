"""
Módulo que representa o modelo principal de uma partida.

Uma partida contém informações sobre um jogo específico incluindo
times, placar, competição, estádio, árbitro, etc.
"""

from datetime import date, datetime
from typing import Any, Iterator, List, Optional

from pydantic import Field, field_validator

from cbf_academy_hands_on_project.models.base import Base
from cbf_academy_hands_on_project.models.match_types import (
    AwayTeam,
    CompetitionInfo,
    CompetitionStage,
    HomeTeam,
    MatchMetadata,
    Referee,
    SeasonInfo,
    Stadium,
)

# fmt: off


class Match(Base):
    """
    Modelo que representa uma partida.

    Baseado na especificação StatsBomb Open Data Matches v3.0.0
    """

    # ==================== Campos Obrigatórios ====================
    match_id         : int
    match_date       : date
    kick_off         : Optional[str]                 = Field(default=None)
    competition      : CompetitionInfo
    season           : SeasonInfo
    home_team        : HomeTeam
    away_team        : AwayTeam
    home_score       : int
    away_score       : int
    match_status     : str
    last_updated     : datetime
    metadata         : Optional[MatchMetadata]       = Field(default=None)

    # ==================== Campos Opcionais ====================
    match_status_360    : Optional[str]              = Field(default=None)
    last_updated_360    : Optional[datetime]         = Field(default=None)
    match_week          : Optional[int]              = Field(default=None)
    competition_stage   : Optional[CompetitionStage] = Field(default=None)
    stadium             : Optional[Stadium]          = Field(default=None)
    referee             : Optional[Referee]          = Field(default=None)

    # fmt: on

    @field_validator("match_date", mode="before")
    @classmethod
    def validate_match_date(cls, value: Any) -> date:
        """
        Valida e converte match_date para date
        """
        if isinstance(value, str):
            return datetime.fromisoformat(value).date()
        if isinstance(value, datetime):
            return value.date()
        return value

    @field_validator("last_updated", "last_updated_360", mode="before")
    @classmethod
    def validate_datetime(cls, value: Any) -> Optional[datetime]:
        """
        Valida e converte datetime fields
        """
        if value is None:
            return None
        if isinstance(value, str):
            return datetime.fromisoformat(value)
        return value

    def is_home_win(self) -> bool:
        """Verifica se foi vitória do time da casa"""
        return self.home_score > self.away_score

    def is_away_win(self) -> bool:
        """Verifica se foi vitória do time visitante"""
        return self.away_score > self.home_score

    def is_draw(self) -> bool:
        """Verifica se foi empate"""
        return self.home_score == self.away_score

    def get_winner_id(self) -> Optional[int]:
        """Retorna o ID do time vencedor ou None se empate"""
        if self.is_home_win():
            return self.home_team.home_team_id
        if self.is_away_win():
            return self.away_team.away_team_id
        return None

    def get_total_goals(self) -> int:
        """Retorna o total de gols da partida"""
        return self.home_score + self.away_score

    def get_result_string(self) -> str:
        """Retorna string com o resultado (ex: '2-1')"""
        return f"{self.home_score}-{self.away_score}"


class MatchCollection(Base):
    """
    Coleção de partidas
    """

    matches: List[Match]

    def __len__(self) -> int:
        """Retorna o número de partidas"""
        return len(self.matches)

    def __iter__(self) -> Iterator[Match]:
        """Permite iterar sobre as partidas"""
        return iter(self.matches)

    def __getitem__(self, index: int) -> Match:
        """Permite acessar partidas por índice"""
        return self.matches[index]

    def filter_by_competition(self, competition_id: int) -> List[Match]:
        """
        Filtra partidas por competição
        """
        return [m for m in self.matches if m.competition.competition_id == competition_id]

    def filter_by_season(self, season_id: int) -> List[Match]:
        """
        Filtra partidas por temporada
        """
        return [m for m in self.matches if m.season.season_id == season_id]

    def filter_by_team(self, team_id: int) -> List[Match]:
        """
        Filtra partidas que envolvem um time específico
        """
        return [
            m
            for m in self.matches
            if m.home_team.home_team_id == team_id
            or m.away_team.away_team_id == team_id
        ]

    def filter_by_date_range(
        self, start_date: date, end_date: date
    ) -> List[Match]:
        """
        Filtra partidas por intervalo de datas
        """
        return [
            m
            for m in self.matches
            if start_date <= m.match_date <= end_date
        ]

    def get_home_wins(self) -> List[Match]:
        """
        Retorna partidas com vitória do time da casa
        """
        return [m for m in self.matches if m.is_home_win()]

    def get_away_wins(self) -> List[Match]:
        """
        Retorna partidas com vitória do time visitante
        """
        return [m for m in self.matches if m.is_away_win()]

    def get_draws(self) -> List[Match]:
        """
        Retorna partidas com empate
        """
        return [m for m in self.matches if m.is_draw()]

    def get_high_scoring_matches(self, min_goals: int = 5) -> List[Match]:
        """
        Retorna partidas com muitos gols
        """
        return [m for m in self.matches if m.get_total_goals() >= min_goals]
