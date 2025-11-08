"""
Módulo que representa o modelo de escalação (lineup) de uma partida.

A escalação contém informações detalhadas sobre os jogadores que
participaram da partida, incluindo posições, cartões e substituições.
"""

from typing import Iterator, List, Optional

from pydantic import Field

from cbf_academy_hands_on_project.models.base import Base
from cbf_academy_hands_on_project.models.match_types import Country

# fmt: off


class Card(Base):
    """Informações de um cartão recebido"""

    time       : str
    card_type  : str
    reason     : Optional[str] = Field(default=None)
    period     : int


class PlayerPosition(Base):
    """Posição de um jogador durante a partida"""

    # fmt: off
    position_id  : int
    position     : str
    from_time    : str           = Field(alias="from")
    to           : Optional[str] = Field(default=None)
    from_period  : int
    to_period    : Optional[int] = Field(default=None)
    start_reason : str
    end_reason   : str
    # fmt: on

    class Config:  # pylint: disable=too-few-public-methods
        """Configuração do modelo Pydantic"""
        populate_by_name = True


class LineupPlayer(Base):
    """Informações de um jogador na escalação"""

    player_id       : int
    player_name     : str
    player_nickname : Optional[str] = Field(default=None)
    jersey_number   : int
    country         : Country
    cards           : List[Card]
    positions       : List[PlayerPosition]


class TeamLineup(Base):
    """Escalação de um time"""

    team_id   : int
    team_name : str
    lineup    : List[LineupPlayer]

    def get_starting_xi(self) -> List[LineupPlayer]:
        """
        Retorna os jogadores que iniciaram a partida (Starting XI)
        """
        return [
            player
            for player in self.lineup
            if any(
                pos.start_reason == "Starting XI"
                for pos in player.positions
            )
        ]

    def get_substitutes(self) -> List[LineupPlayer]:
        """
        Retorna os jogadores que entraram como substitutos
        """
        return [
            player
            for player in self.lineup
            if all(
                pos.start_reason != "Starting XI"
                for pos in player.positions
            )
        ]

    def get_players_with_cards(self) -> List[LineupPlayer]:
        """
        Retorna jogadores que receberam cartões
        """
        return [player for player in self.lineup if player.cards]

    def get_yellow_cards_count(self) -> int:
        """
        Retorna o total de cartões amarelos
        """
        return sum(
            1
            for player in self.lineup
            for card in player.cards
            if card.card_type == "Yellow Card"
        )

    def get_red_cards_count(self) -> int:
        """
        Retorna o total de cartões vermelhos
        """
        return sum(
            1
            for player in self.lineup
            for card in player.cards
            if card.card_type == "Red Card"
        )


class MatchLineup(Base):
    """
    Escalações completas de uma partida (ambos os times)
    """

    lineups: List[TeamLineup]

    def __len__(self) -> int:
        """Retorna o número de times (normalmente 2)"""
        return len(self.lineups)

    def __iter__(self) -> Iterator[TeamLineup]:
        """Permite iterar sobre as escalações"""
        return iter(self.lineups)

    def __getitem__(self, index: int) -> TeamLineup:
        """Permite acessar escalações por índice"""
        return self.lineups[index]

    def get_team_lineup(self, team_id: int) -> Optional[TeamLineup]:
        """
        Retorna a escalação de um time específico
        """
        for lineup in self.lineups:
            if lineup.team_id == team_id:
                return lineup
        return None

    def get_all_players(self) -> List[LineupPlayer]:
        """
        Retorna todos os jogadores de ambos os times
        """
        all_players = []
        for lineup in self.lineups:
            all_players.extend(lineup.lineup)
        return all_players

    def get_total_cards(self) -> int:
        """
        Retorna o total de cartões da partida
        """
        return sum(
            len(player.cards)
            for lineup in self.lineups
            for player in lineup.lineup
        )


# fmt: on
