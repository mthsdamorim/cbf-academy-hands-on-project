"""
Pipeline ETL - Dados de Eventos de Futebol
"""

# pylint: disable=broad-exception-caught

import json
import sys
from pathlib import Path
from typing import List

from tqdm import tqdm

from cbf_academy_hands_on_project.db.database import LocalDatabase
from cbf_academy_hands_on_project.models import Competition, Event, Match

PROJECT_ROOT = Path(__file__).parent.parent
print(f"PROJECT_ROOT: {PROJECT_ROOT}")


def load_competitions(db: LocalDatabase, data_dir: Path) -> int:
    """Carrega competições"""
    print("=" * 78)
    print("CARREGANDO COMPETIÇÕES")
    print("=" * 78)

    with open(data_dir / "competitions.json", "r", encoding="utf-8") as f:
        comp_data = json.load(f)

    competitions = [Competition(**c) for c in comp_data]

    inserted = db.insert_many_from_models("competition", competitions)

    print(f"> Total de competições: {inserted}")
    print("> Total de arquivos: 1")

    return inserted


def load_matches(db: LocalDatabase, data_dir: Path) -> List[int]:
    """Carrega partidas"""
    print("=" * 78)
    print("CARREGANDO PARTIDAS")
    print("=" * 78)

    match_ids = []

    match_files = list((data_dir / "matches").rglob("*.json"))

    n_matches = 0
    n_files = len(match_files)

    for match_file in tqdm(match_files, desc="Carregando Arquivos", total=n_files):

        with open(match_file, "r", encoding="utf-8") as f:
            matches_data = json.load(f)

            try:
                matches = [Match.model_validate(m) for m in matches_data]
                match_ids.extend([match.match_id for match in matches])
                n_matches += len(matches)

            except Exception as e:
                print(f"   X  Erro ao processar {match_file.name}: {e}")
                continue

            db.insert_many_from_models("match", matches)

    print(f"   > Total de partidas: {n_matches}")
    print(f"   > Total de arquivos: {n_files}")

    return match_ids


def main():
    """Main function"""

    print("=" * 78)
    print(" " * 33 + "PIPELINE ETL")
    print("=" * 78)

    data_dir = PROJECT_ROOT / "data" / "raw"
    db_path = PROJECT_ROOT / "data" / "database" / "football.db"

    if not data_dir.exists():
        print(f"\nX Diretório não encontrado: {data_dir}")
        sys.exit(1)

    if db_path.exists():
        print(f"\nX  Removendo banco existente: {db_path}")
        db_path.unlink()

    db_path.parent.mkdir(parents=True, exist_ok=True)
    db = LocalDatabase(db_path)

    print("Criando tabelas...")

    print("Criando tabela de competições...")
    competitions_schema = Competition.get_sql_schema()
    competitions_ddl = competitions_schema["ddl"]
    db.create_table(competitions_ddl)
    with open(
        PROJECT_ROOT / "sql" / "create_competitions_table.sql", "w", encoding="utf-8"
    ) as f:
        f.write(competitions_ddl)

    print("Criando tabela de partidas...")
    matches_schema = Match.get_sql_schema()
    matches_ddl = matches_schema["ddl"]
    db.create_table(matches_ddl)
    with open(
        PROJECT_ROOT / "sql" / "create_matches_table.sql", "w", encoding="utf-8"
    ) as f:
        f.write(matches_ddl)

    print("Criando tabela de eventos...")
    events_schema = Event.get_sql_schema(aditional_fields={"match_id": "INTEGER"})
    events_ddl = events_schema["ddl"]
    db.create_table(events_ddl)
    with open(
        PROJECT_ROOT / "sql" / "create_events_table.sql", "w", encoding="utf-8"
    ) as f:
        f.write(events_ddl)

    load_competitions(db, data_dir)

    load_matches(db, data_dir)

    db.close()


if __name__ == "__main__":
    main()
