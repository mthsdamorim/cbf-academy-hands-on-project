"""
Pipeline ETL - Dados de Eventos de Futebol
"""

# pylint: disable=broad-exception-caught

import argparse
import json
import sys
from pathlib import Path
from typing import List

from tqdm import tqdm

from cbf_academy_hands_on_project.db.database import LocalDatabase
from cbf_academy_hands_on_project.event_loader import MatchEventLoader
from cbf_academy_hands_on_project.models import Event

PROJECT_ROOT = Path(__file__).parent.parent
print(f"PROJECT_ROOT: {PROJECT_ROOT}")


def load_matches(db: LocalDatabase, competition_id: int, season_id: int) -> List[int]:
    """Carrega partidas"""
    print("=" * 78)
    print("CARREGANDO PARTIDAS")
    print("=" * 78)

    list_of_tuples = db.fetch_all(
        "SELECT match_id FROM match WHERE competition_competition_id = ? AND season_season_id = ?",
        (competition_id, season_id),
    )

    return [match_id for match_id, in list_of_tuples]


def load_events(
    db: LocalDatabase, data_dir: Path, match_ids: List[int], clean_all: bool = True
) -> int:
    """Carrega eventos"""
    print("\n" + "=" * 78)
    print("CARREGANDO EVENTOS")
    print("=" * 78)

    if clean_all:
        print("   > Limpando todos os eventos")
        db.execute("DELETE FROM event WHERE TRUE")
        db.commit()

    event_files = [
        (match_id, data_dir / "events" / f"{match_id}.json") for match_id in match_ids
    ]

    n_matches = len(match_ids)
    print(f"   > Total de partidas: {n_matches}")

    for match_id, event_file in tqdm(
        event_files, desc="Carregando eventos", total=n_matches
    ):

        event_loader = MatchEventLoader(db)

        try:
            print(f"   > Carregando eventos da partida {match_id}")

            with open(event_file, "r", encoding="utf-8") as f:

                events_data = json.load(f)
                events = [Event.model_validate(e) for e in events_data]

                for event in events:
                    event_loader.add_event(event)

                n_events = len(event_loader)
                print(f"   > Total de eventos: {n_events}")

                event_loader.load_events(
                    commit=True, additional_data={"match_id": match_id}
                )

        except Exception as e:
            print(f"   X  Erro ao processar {event_file.name}: {e}")
            continue

    return match_ids


def print_stats(db: LocalDatabase):
    """Imprime estatísticas"""
    print("\n" + "=" * 78)
    print("ESTATÍSTICAS")
    print("=" * 78)

    if db.table_exists("competition"):
        print(f"\n✓ Competições: {db.count('competition')}")

    if db.table_exists("event"):
        event_count = db.count("event")
        print(f"\n✓ Eventos: {event_count:,}")

        if event_count > 0:
            top_events = db.fetch_all(
                """
                SELECT type_name, COUNT(*) as count
                FROM event
                GROUP BY type_name
                ORDER BY count DESC
                LIMIT 10
            """
            )

            print("\nTop 10 tipos de eventos:")
            for event in top_events:
                print(f"  - {event[0]:20s}: {event[1]:,}")

            # Eventos por período
            by_period = db.fetch_all(
                """
                SELECT period, COUNT(*) as count
                FROM event
                GROUP BY period
                ORDER BY period
            """
            )

            print("\nEventos por período:")
            for period in by_period:
                print(f"  - Período {period[0]}: {period[1]:,}")


def main():
    """Main function"""

    parser = argparse.ArgumentParser(
        description="Pipeline de ETL para dados de futebol"
    )
    parser.add_argument("--competition_id", type=int, help="ID da competição")
    parser.add_argument("--season_id", type=int, help="ID da temporada")
    parser.add_argument(
        "--clean_all", action="store_true", help="Limpar todos os eventos"
    )

    args = parser.parse_args()

    competition_id = args.competition_id
    season_id = args.season_id
    clean_all = args.clean_all

    print("=" * 78)
    print(" " * 33 + "PIPELINE ETL")
    print("=" * 78)

    data_dir = PROJECT_ROOT / "data" / "raw"
    db_path = PROJECT_ROOT / "data" / "database" / "football.db"

    if not data_dir.exists():
        print(f"\nX Diretório não encontrado: {data_dir}")
        sys.exit(1)

    if not db_path.exists():
        print(f"\nX Banco de dados não encontrado: {db_path}")
        sys.exit(1)

    db = LocalDatabase(db_path)

    match_ids = load_matches(db, competition_id, season_id)
    n_events = load_events(db, data_dir, match_ids, clean_all)

    print(f"   > Total de eventos: {n_events}")

    print_stats(db)

    db.close()


if __name__ == "__main__":
    main()
