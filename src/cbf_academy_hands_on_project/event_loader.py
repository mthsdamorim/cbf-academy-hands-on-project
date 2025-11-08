"""
Módulo para carregamento de eventos
"""

from typing import Any, Dict, List, Optional

from cbf_academy_hands_on_project.db.database import LocalDatabase
from cbf_academy_hands_on_project.models import Event


class EventStateManager:
    """Gerenciador de estado de eventos"""

    def __init__(self):

        self.last_period: Optional[int] = None
        self.last_minute: Optional[int] = None
        self.last_second: Optional[int] = None

    def has_changed_period(self, event: Event) -> bool:
        """Verifica se o período do evento é diferente do último período"""
        return self.last_period != event.period

    def has_changed_minute(self, event: Event) -> bool:
        """Verifica se o minuto do evento é diferente do último minuto"""
        return self.last_minute != event.minute

    def has_changed_second(self, event: Event) -> bool:
        """Verifica se o segundo do evento é diferente do último segundo"""
        return self.last_second != event.second

    def has_changed(self, event: Event) -> bool:
        """Verifica se o evento é diferente do último evento"""
        return (
            self.has_changed_period(event)
            or self.has_changed_minute(event)
            or self.has_changed_second(event)
        )

    def update_state(self, event: Event):
        """Atualiza o estado do gerenciador de eventos"""
        self.last_period = event.period
        self.last_minute = event.minute
        self.last_second = event.second


class MatchEventLoader:
    """Carregador de eventos"""

    def __init__(self, db: LocalDatabase):

        self.db = db
        self.events: List[Event] = []
        self.state_manager = EventStateManager()

        self._last_events_within_10_seconds: List[Event] = []

    def __len__(self) -> int:
        """Retorna o número de eventos carregados"""
        return len(self.events)

    def _append_event(self, event: Event):

        self.events.append(event)

    def _update_last_events_within_10_seconds(self, event: Event):
        """
        Atualiza a lista de eventos que ocorreram nos últimos 10 segundos.
        Remove eventos antigos e adiciona o evento atual.
        """

        if (
            self.state_manager.last_period is None
            or self.state_manager.has_changed_period(event)
        ):
            self._last_events_within_10_seconds = []
            self.state_manager.update_state(event)
            self._last_events_within_10_seconds.append(event)
            return

        # Remove todos os eventos que estão fora da janela de 10 segundos
        current_time = event.in_total_seconds()
        while (
            len(self._last_events_within_10_seconds) > 0
            and current_time - self._last_events_within_10_seconds[0].in_total_seconds()
            > 10
        ):
            self._last_events_within_10_seconds.pop(0)

        self._last_events_within_10_seconds.append(event)
        self.state_manager.update_state(event)

    def _update_events_within_10_seconds_if_goalshot(self, event: Event):
        """
        Marca eventos anteriores que resultaram em shot nos próximos 10 segundos.
        Importante: Este método deve ser chamado ANTES de adicionar o evento atual à lista.
        """

        if event.shot is not None:
            goalshot_team_id = event.team.id

            # Marca apenas os eventos ANTERIORES do mesmo time
            # O evento atual (shot) não está na lista ainda

            for event_in_10_seconds in self._last_events_within_10_seconds:
                if event_in_10_seconds.team.id == goalshot_team_id:
                    event_in_10_seconds.goalshot_in_next_10_seconds = True

    def add_event(self, event: Event):
        """
        Adiciona um evento ao carregador.

        Ordem importante:
        1. Verifica se é shot e marca eventos anteriores
        2. Adiciona o evento à lista de eventos recentes
        3. Adiciona o evento à lista principal
        """

        self._update_events_within_10_seconds_if_goalshot(event)
        self._update_last_events_within_10_seconds(event)
        self._append_event(event)

    def load_events(
        self, commit: bool = True, additional_data: Optional[Dict[str, Any]] = None
    ):
        """Carrega os eventos para o banco de dados"""
        self.db.insert_many_from_models(
            table_name="event",
            models=self.events,
            commit=commit,
            additional_data=additional_data,
        )
