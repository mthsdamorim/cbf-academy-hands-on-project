"""
Módulo que representa o modelo principal de um evento.

Um evento é a unidade fundamental de dados do StatsBomb e contém
informações sobre uma ação específica que ocorreu durante uma partida.
"""

# pylint: disable=no-member

from typing import Any, List, Optional

from pydantic import Field, computed_field, field_validator

from cbf_academy_hands_on_project.models.base import Base
from cbf_academy_hands_on_project.models.event_details import (
    BadBehaviourDetail,
    BallReceiptDetail,
    BallRecoveryDetail,
    BlockDetail,
    CarryDetail,
    ClearanceDetail,
    DispossessedDetail,
    DribbleDetail,
    DuelDetail,
    ErrorDetail,
    FiftyFiftyDetail,
    FoulCommittedDetail,
    FoulWonDetail,
    GoalkeeperDetail,
    InjuryStoppageDetail,
    InterceptionDetail,
    MiscontrolDetail,
    OffsideDetail,
    OwnGoalAgainstDetail,
    OwnGoalForDetail,
    PassingDetail,
    PressureDetail,
    ShotDetail,
    SubstitutionDetail,
)
from cbf_academy_hands_on_project.models.event_types import (
    Location,
    NamedEntity,
    Player,
    Position,
    Tactics,
    Team,
)


class Event(Base):
    """
    Modelo que representa um evento de uma partida.

    Baseado na especificação StatsBomb Open Data Events v4.0.0
    """

    # fmt: off

    # ==================== Campos Obrigatórios ====================
    id               : str
    index            : int
    period           : int
    timestamp        : str
    minute           : int
    second           : int
    type             : NamedEntity
    possession       : int
    possession_team  : Team
    play_pattern     : NamedEntity
    team             : Team


    # ==================== Campos Opcionais Comuns ====================
    duration         : Optional[float]                = Field(default=None)
    player           : Optional[Player]               = Field(default=None)
    position         : Optional[Position]             = Field(default=None)
    location         : Optional[Location]             = Field(default=None)
    under_pressure   : Optional[bool]                 = Field(default=None)
    off_camera       : Optional[bool]                 = Field(default=None)
    out              : Optional[bool]                 = Field(default=None)
    related_events   : Optional[List[str]]            = Field(default=None)
    counterpress     : Optional[bool]                 = Field(default=None)

    # ==================== Campos Específicos por Tipo ====================
    tactics          : Optional[Tactics]              = Field(default=None)
    passing          : Optional[PassingDetail]        = Field(default=None, alias="pass")
    shot             : Optional[ShotDetail]           = Field(default=None)
    carry            : Optional[CarryDetail]          = Field(default=None)
    duel             : Optional[DuelDetail]           = Field(default=None)
    ball_receipt     : Optional[BallReceiptDetail]    = Field(default=None, alias="ball_receipt")
    dribble          : Optional[DribbleDetail]        = Field(default=None)
    pressure         : Optional[PressureDetail]       = Field(default=None)
    clearance        : Optional[ClearanceDetail]      = Field(default=None)
    interception     : Optional[InterceptionDetail]   = Field(default=None)
    block            : Optional[BlockDetail]          = Field(default=None)
    goalkeeper       : Optional[GoalkeeperDetail]     = Field(default=None)
    foul_committed   : Optional[FoulCommittedDetail]  = Field(default=None)
    foul_won         : Optional[FoulWonDetail]        = Field(default=None)
    substitution     : Optional[SubstitutionDetail]   = Field(default=None)
    fifty_fifty      : Optional[FiftyFiftyDetail]     = Field(default=None, alias="50_50")
    bad_behaviour    : Optional[BadBehaviourDetail]   = Field(default=None)
    ball_recovery    : Optional[BallRecoveryDetail]   = Field(default=None)
    dispossessed     : Optional[DispossessedDetail]   = Field(default=None)
    error            : Optional[ErrorDetail]          = Field(default=None)
    injury_stoppage  : Optional[InjuryStoppageDetail] = Field(default=None)
    miscontrol       : Optional[MiscontrolDetail]     = Field(default=None)
    offside          : Optional[OffsideDetail]        = Field(default=None)
    own_goal_against : Optional[OwnGoalAgainstDetail] = Field(default=None)
    own_goal_for     : Optional[OwnGoalForDetail]     = Field(default=None)

    # fmt: on

    # ==================== Campos Adicionados ====================
    goalshot_in_next_10_seconds: bool = Field(default=False)

    class Config:  # pylint: disable=too-few-public-methods
        """Configuração do modelo Pydantic"""

        populate_by_name = True  # Permite usar tanto o alias quanto o nome original

    @field_validator("location", mode="before")
    @classmethod
    def validate_location(cls, value: Any) -> Optional[Location]:
        """
        Valida e converte location se necessário
        """
        if value is None:
            return None
        if isinstance(value, list):
            return Location.from_list(value)
        return None

    @field_validator("related_events", mode="before")
    @classmethod
    def validate_related_events(cls, value: Any) -> Optional[List[str]]:
        """
        Valida e converte related_events
        """
        if value is None:
            return None
        if isinstance(value, list):
            return [str(v) if isinstance(v, str) else v for v in value]
        return None

    def get_location(self) -> Optional[Location]:
        """
        Retorna location como objeto Location
        """
        return self.location

    def get_event_type_name(self) -> str:
        """
        Retorna o nome do tipo de evento
        """
        return self.type.name

    def get_event_type_id(self) -> int:
        """
        Retorna o ID do tipo de evento
        """
        return self.type.id

    def in_total_seconds(self) -> int:
        """
        Retorna o total de segundos do evento
        """
        return self.minute * 60 + self.second

    @computed_field
    @property
    def event_zone(self) -> Optional[str]:
        """
        Retorna a zona do evento
        """
        if self.location is None:
            return None

        x = self.location.x

        if x < 40:
            zone = "DEFENSIVE"
        elif x < 80:
            zone = "MIDFIELD"
        else:
            zone = "OFFENSIVE"

        return zone
