"""
Módulo com modelos para tipos e subtipos de eventos.

Representa os objetos auxiliares utilizados nos eventos do StatsBomb.
"""

from typing import List

from cbf_academy_hands_on_project.models.base import Base

# fmt: off

class NamedEntity(Base):
    """Entidade com ID e nome"""

    id   : int
    name : str


class Player(Base):
    """Informações de um jogador"""

    id   : int
    name : str


class Team(Base):
    """Informações de um time"""

    id   : int
    name : str


class Position(Base):
    """Posição de um jogador"""

    id   : int
    name : str


class Location(Base):
    """Coordenadas de localização no campo (x, y)"""

    x    : float
    y    : float

    @classmethod
    def from_list(cls, coords: List[float]) -> "Location":
        """Cria Location a partir de lista [x, y]"""
        if len(coords) < 2:
            raise ValueError("Location deve ter pelo menos 2 coordenadas")
        return cls(x=coords[0], y=coords[1])

    def to_list(self) -> List[float]:
        """Converte para lista [x, y]"""
        return [self.x, self.y]


class Location3D(Base):
    """Coordenadas 3D no campo (x, y, z)"""

    x    : float
    y    : float
    z    : float

    @classmethod
    def from_list(cls, coords: List[float]) -> "Location3D":
        """Cria Location3D a partir de lista [x, y, z]"""
        if len(coords) < 3:
            raise ValueError("Location3D deve ter pelo menos 3 coordenadas")
        return cls(x=coords[0], y=coords[1], z=coords[2])

    def to_list(self) -> List[float]:
        """Converte para lista [x, y, z]"""
        return [self.x, self.y, self.z]


class Tactics(Base):
    """Táticas e formação do time"""

    formation : int
    lineup    : List["LineupEntry"]


class LineupEntry(Base):
    """Entrada de um jogador na escalação"""

    player        : Player
    position      : Position
    jersey_number : int

# fmt: on
