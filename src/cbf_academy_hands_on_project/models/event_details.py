"""
Módulo com modelos para detalhes específicos de cada tipo de evento.

Cada tipo de evento (Pass, Shot, Duel, etc.) tem campos específicos
representados aqui.
"""

from typing import Any, List, Optional

from pydantic import Field, computed_field, field_validator

from cbf_academy_hands_on_project.models.base import Base
from cbf_academy_hands_on_project.models.event_types import (
    Location,
    NamedEntity,
    Player,
)


# ==================== PASS ====================
class PassingDetail(Base):
    """Detalhes de um evento de passe"""

    # fmt: off
    recipient        : Optional[Player]      = Field(default=None)
    length           : Optional[float]       = Field(default=None)
    angle            : Optional[float]       = Field(default=None)
    height           : Optional[NamedEntity] = Field(default=None)
    end_location     : Optional[Location]    = Field(default=None)
    body_part        : Optional[NamedEntity] = Field(default=None)
    type             : Optional[NamedEntity] = Field(default=None)
    outcome          : Optional[NamedEntity] = Field(default=None)
    assisted_shot_id : Optional[str]         = Field(default=None)
    backheel         : Optional[bool]        = Field(default=None)
    deflected        : Optional[bool]        = Field(default=None)
    miscommunication : Optional[bool]        = Field(default=None)
    cross            : Optional[bool]        = Field(default=None)
    cut_back         : Optional[bool]        = Field(default=None)
    switch           : Optional[bool]        = Field(default=None)
    shot_assist      : Optional[bool]        = Field(default=None)
    goal_assist      : Optional[bool]        = Field(default=None)
    through_ball     : Optional[bool]        = Field(default=None)
    aerial_won       : Optional[bool]        = Field(default=None)
    technique        : Optional[NamedEntity] = Field(default=None)
    # fmt: on

    @field_validator("end_location", mode="before")
    @classmethod
    def validate_end_location(cls, value: Any) -> Optional[Location]:
        """
        Valida e converte end_location se necessário
        """
        if value is None:
            return None
        if isinstance(value, list):
            return Location.from_list(value)
        return None


# ==================== SHOT ====================
class ShotDetail(Base):
    """Detalhes de um evento de finalização"""

    # fmt: off
    end_location    : Optional[Location]            = Field(default=None)
    statsbomb_xg    : Optional[float]               = Field(default=None)
    key_pass_id     : Optional[str]                 = Field(default=None)
    body_part       : Optional[NamedEntity]         = Field(default=None)
    type            : Optional[NamedEntity]         = Field(default=None)
    outcome         : Optional[NamedEntity]         = Field(default=None)
    technique       : Optional[NamedEntity]         = Field(default=None)
    first_time      : Optional[bool]                = Field(default=None)
    one_on_one      : Optional[bool]                = Field(default=None)
    open_goal       : Optional[bool]                = Field(default=None)
    deflected       : Optional[bool]                = Field(default=None)
    redirect        : Optional[bool]                = Field(default=None)
    follows_dribble : Optional[bool]                = Field(default=None)
    aerial_won      : Optional[bool]                = Field(default=None)
    freeze_frame    : Optional[List["FreezeFrame"]] = Field(default=None)
    # fmt: on

    @field_validator("end_location", mode="before")
    @classmethod
    def validate_end_location(cls, value: Any) -> Optional[Location]:
        """
        Valida e converte end_location se necessário
        """
        if value is None:
            return None
        if isinstance(value, list):
            return Location.from_list(value)
        return None

    @computed_field
    @property
    def dangerous(self) -> bool:
        """
        Retorna se o chute é perigoso
        """
        if self.statsbomb_xg is None:
            return False
        return self.statsbomb_xg > 0.0625  # 6.25% de chance de gol


class FreezeFrame(Base):
    """Frame congelado mostrando posições dos jogadores no momento do chute"""

    # fmt: off
    location : Location
    player   : Player
    position : NamedEntity
    teammate : bool
    # fmt: on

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


# ==================== CARRY ====================
class CarryDetail(Base):
    """Detalhes de um evento de condução de bola"""

    end_location: Optional[Location] = Field(default=None)

    @field_validator("end_location", mode="before")
    @classmethod
    def validate_end_location(cls, value: Any) -> Optional[Location]:
        """
        Valida e converte end_location se necessário
        """
        if value is None:
            return None
        if isinstance(value, list):
            return Location.from_list(value)
        return None


# ==================== DUEL ====================
class DuelDetail(Base):
    """Detalhes de um duelo"""

    # fmt: off
    type         : Optional[NamedEntity] = Field(default=None)
    outcome      : Optional[NamedEntity] = Field(default=None)
    counterpress : Optional[bool]        = Field(default=None)
    # fmt: on


# ==================== BALL RECEIPT ====================
class BallReceiptDetail(Base):
    """Detalhes de recepção de bola"""

    outcome: Optional[NamedEntity] = Field(default=None)


# ==================== DRIBBLE ====================
class DribbleDetail(Base):
    """Detalhes de um drible"""

    # fmt: off
    outcome  : Optional[NamedEntity] = Field(default=None)
    overrun  : Optional[bool]        = Field(default=None)
    nutmeg   : Optional[bool]        = Field(default=None)
    no_touch : Optional[bool]        = Field(default=None)
    # fmt: on


# ==================== PRESSURE ====================
class PressureDetail(Base):
    """Detalhes de pressão"""

    counterpress: Optional[bool] = Field(default=None)


# ==================== CLEARANCE ====================
class ClearanceDetail(Base):
    """Detalhes de um corte/afastamento"""

    # fmt: off
    body_part  : Optional[NamedEntity] = Field(default=None)
    head       : Optional[bool]        = Field(default=None)
    left_foot  : Optional[bool]        = Field(default=None)
    right_foot : Optional[bool]        = Field(default=None)
    other      : Optional[bool]        = Field(default=None)
    aerial_won : Optional[bool]        = Field(default=None)
    # fmt: on


# ==================== INTERCEPTION ====================
class InterceptionDetail(Base):
    """Detalhes de uma interceptação"""

    outcome: Optional[NamedEntity] = Field(default=None)


# ==================== BLOCK ====================
class BlockDetail(Base):
    """Detalhes de um bloqueio"""

    # fmt: off
    deflection   : Optional[bool] = Field(default=None)
    offensive    : Optional[bool] = Field(default=None)
    save_block   : Optional[bool] = Field(default=None)
    counterpress : Optional[bool] = Field(default=None)
    # fmt: on


# ==================== GOALKEEPER ====================
class GoalkeeperDetail(Base):
    """Detalhes de ação do goleiro"""

    # fmt: off
    position              : Optional[NamedEntity] = Field(default=None)
    technique             : Optional[NamedEntity] = Field(default=None)
    body_part             : Optional[NamedEntity] = Field(default=None)
    type                  : Optional[NamedEntity] = Field(default=None)
    outcome               : Optional[NamedEntity] = Field(default=None)
    end_location          : Optional[Location] = Field(default=None)
    punched_out           : Optional[bool] = Field(default=None)
    shot_saved_off_target : Optional[bool] = Field(default=None)
    shot_saved_to_post    : Optional[bool] = Field(default=None)
    success_in_play       : Optional[bool] = Field(default=None)
    lost_in_play          : Optional[bool] = Field(default=None)
    lost_out              : Optional[bool] = Field(default=None)
    # fmt: on

    @field_validator("end_location", mode="before")
    @classmethod
    def validate_end_location(cls, value: Any) -> Optional[Location]:
        """
        Valida e converte end_location se necessário
        """
        if value is None:
            return None
        if isinstance(value, list):
            return Location.from_list(value)
        return None


# ==================== FOUL COMMITTED ====================
class FoulCommittedDetail(Base):
    """Detalhes de falta cometida"""

    # fmt: off
    counterpress : Optional[bool]         = Field(default=None)
    offensive    : Optional[bool]         = Field(default=None)
    type         : Optional[NamedEntity]  = Field(default=None)
    advantage    : Optional[bool]         = Field(default=None)
    penalty      : Optional[bool]         = Field(default=None)
    card         : Optional[NamedEntity]  = Field(default=None)
    # fmt: on


# ==================== FOUL WON ====================
class FoulWonDetail(Base):
    """Detalhes de falta sofrida"""

    # fmt: off
    defensive : Optional[bool] = Field(default=None)
    advantage : Optional[bool] = Field(default=None)
    penalty   : Optional[bool] = Field(default=None)
    # fmt: on


# ==================== SUBSTITUTION ====================
class SubstitutionDetail(Base):
    """Detalhes de substituição"""

    # fmt: off
    replacement : Optional[Player]      = Field(default=None)
    outcome     : Optional[NamedEntity] = Field(default=None)
    # fmt: on


# ==================== 50/50 ====================
class FiftyFiftyDetail(Base):
    """Detalhes de disputa 50/50"""

    # fmt: off
    outcome      : Optional[NamedEntity] = Field(default=None)
    counterpress : Optional[bool]        = Field(default=None)
    # fmt: on


# ==================== BAD BEHAVIOUR ====================
class BadBehaviourDetail(Base):
    """Detalhes de má conduta"""

    # fmt: off
    card : Optional[NamedEntity] = Field(default=None)
    # fmt: on


# ==================== BALL RECOVERY ====================
class BallRecoveryDetail(Base):
    """Detalhes de recuperação de bola"""

    # fmt: off
    recovery_failure : Optional[bool] = Field(default=None)
    offensive        : Optional[bool] = Field(default=None)
    # fmt: on


# ==================== DISPOSSESSED ====================
class DispossessedDetail(Base):
    """Detalhes de desarme sofrido"""

    passing: Optional[bool] = Field(default=None)


# ==================== ERROR ====================
class ErrorDetail(Base):
    """Detalhes de erro"""

    passing: Optional[bool] = Field(default=None)


# ==================== INJURY STOPPAGE ====================
class InjuryStoppageDetail(Base):
    """Detalhes de parada por lesão"""

    in_chain: Optional[bool] = Field(default=None)


# ==================== MISCONTROL ====================
class MiscontrolDetail(Base):
    """Detalhes de domínio errado"""

    aerial_won: Optional[bool] = Field(default=None)


# ==================== OFFSIDE ====================
class OffsideDetail(Base):
    """Detalhes de impedimento"""

    passing: Optional[bool] = Field(default=None)


# ==================== OWN GOAL AGAINST ====================
class OwnGoalAgainstDetail(Base):
    """Detalhes de gol contra"""

    passing: Optional[bool] = Field(default=None)


# ==================== OWN GOAL FOR ====================
class OwnGoalForDetail(Base):
    """Detalhes de gol contra a favor"""

    passing: Optional[bool] = Field(default=None)
