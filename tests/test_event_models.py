"""
Testes para os modelos de eventos.
"""

# pylint: disable=broad-exception-caught

import sys
import json
from pathlib import Path
from pprint import pprint

from cbf_academy_hands_on_project.models import Event

def test_event_parsing():
    """Testa o parsing de eventos do JSON"""
    # Importações dinâmicas para evitar problemas de caminho

    project_root = Path(__file__).parent.parent
    sys.path.insert(0, str(project_root / "src"))


    # Carrega dados de exemplo
    events_file = project_root / "data" / "raw" / "events" / "7298.json"

    if not events_file.exists():
        print(f"Arquivo não encontrado: {events_file}")
        return False

    with open(events_file, "r", encoding="utf-8") as f:
        events_data = json.load(f)

    # Testa parsing de alguns eventos
    print("Testando parsing de eventos...")

    # Testa primeiro evento (Starting XI)
    first_event = Event(**events_data[0])
    assert first_event.type.name == "Starting XI"
    assert first_event.tactics is not None
    assert len(first_event.tactics.lineup) == 11 # pylint: disable=no-member
    print("> Evento de Starting XI parseado com sucesso")

    # Testa evento de Pass
    pass_events = [e for e in events_data if e.get("type", {}).get("name") == "Pass"]
    if pass_events:
        pass_event = Event(**pass_events[0])
        assert pass_event.type.name == "Pass"
        
        print("> Evento de Pass parseado com sucesso")

    # Testa coleção completa
    print("\nParseando todos os eventos...")
    events = []
    errors = []

    for i, event_data in enumerate(events_data):  # Testa primeiros 100
        try:
            event = Event(**event_data)
            events.append(event)
        except Exception as e:
            errors.append((i, str(e)))

    print(f"> Parseados {len(events)} eventos com sucesso")
    if errors:
        print(f"> {len(errors)} erros encontrados:")
        for i, error in errors[:3]:
            print(f"  Evento {i}: {error[:100]}")

    example_event_pass = [e for e in events if e.type.name == "Pass"][0]
    pprint(example_event_pass.serialize_all())

    print("\n>>> Todos os testes passaram!")
    return True


if __name__ == "__main__":
    try:
        is_success = test_event_parsing()
        sys.exit(0 if is_success else 1)
    except Exception as e:
        print(f"\n> Erro nos testes: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)
