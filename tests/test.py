"""
Módulo de testes para o projeto.
"""

import json
from pathlib import Path
from typing import Dict, List

from cbf_academy_hands_on_project.db.database import LocalDatabase
from cbf_academy_hands_on_project.models.competition import Competition

BASE_DIR = Path(__file__).parent.parent
RAW_DATA_DIR = BASE_DIR / "data" / "raw"


def load_json(file_path: Path) -> List[Dict]:
    """
    Carrega um arquivo JSON e retorna um lista de dicionários
    """
    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def test_database_connection():
    """
    Testa a conexão com o banco de dados SQLite
    """
    database = LocalDatabase(BASE_DIR / "data" / "db" / "database.db")

    assert database.conn is not None


def test_competition_model():
    """
    Testa o modelo de dados para uma competição
    """
    competitions_raw_data = load_json(RAW_DATA_DIR / "competitions.json")
    competitions = [
        Competition.model_validate(competition) for competition in competitions_raw_data
    ]

    assert len(competitions) > 0

    example_competition = competitions[0]

    print(f" > Example competition __repr__: {example_competition}")
    print(f" > Example competition `to_dict`: {example_competition.serialize()}")
    print(f" > Example competition `to_tuple`: {example_competition.serialize_all()}")


def test() -> None:
    """
    Principal função de teste
    """
    test_database_connection()
    test_competition_model()


if __name__ == "__main__":
    test()
