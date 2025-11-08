"""
Módulo de modelos de dados para o projeto CBF Academy.

Este módulo contém todos os modelos Pydantic para validação e parsing
dos dados do StatsBomb Open Data.
"""

from cbf_academy_hands_on_project.models.base import Base
from cbf_academy_hands_on_project.models.competition import Competition
from cbf_academy_hands_on_project.models.event import Event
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
    FreezeFrame,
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
    LineupEntry,
    Location,
    Location3D,
    NamedEntity,
    Player,
    Position,
    Tactics,
    Team,
)
from cbf_academy_hands_on_project.models.lineup import (
    Card,
    LineupPlayer,
    MatchLineup,
    PlayerPosition,
    TeamLineup,
)
from cbf_academy_hands_on_project.models.match import Match, MatchCollection
from cbf_academy_hands_on_project.models.match_types import (
    AwayTeam,
    CompetitionInfo,
    CompetitionStage,
    Country,
    HomeTeam,
    Manager,
    MatchMetadata,
    Referee,
    SeasonInfo,
    Stadium,
)

__all__ = [
    # Base
    "Base",
    # Competition
    "Competition",
    # Match main
    "Match",
    "MatchCollection",
    # Lineup
    "TeamLineup",
    "MatchLineup",
    "LineupPlayer",
    "PlayerPosition",
    "Card",
    # Event main
    "Event",
    # Match types
    "Country",
    "Manager",
    "CompetitionInfo",
    "SeasonInfo",
    "CompetitionStage",
    "Stadium",
    "Referee",
    "MatchMetadata",
    "HomeTeam",
    "AwayTeam",
    # Event types
    "NamedEntity",
    "Player",
    "Team",
    "Position",
    "Location",
    "Location3D",
    "Tactics",
    "LineupEntry",
    # Event details
    "PassingDetail",
    "ShotDetail",
    "FreezeFrame",
    "CarryDetail",
    "DuelDetail",
    "BallReceiptDetail",
    "DribbleDetail",
    "PressureDetail",
    "ClearanceDetail",
    "InterceptionDetail",
    "BlockDetail",
    "GoalkeeperDetail",
    "FoulCommittedDetail",
    "FoulWonDetail",
    "SubstitutionDetail",
    "FiftyFiftyDetail",
    "BadBehaviourDetail",
    "BallRecoveryDetail",
    "DispossessedDetail",
    "ErrorDetail",
    "InjuryStoppageDetail",
    "MiscontrolDetail",
    "OffsideDetail",
    "OwnGoalAgainstDetail",
    "OwnGoalForDetail",
]
