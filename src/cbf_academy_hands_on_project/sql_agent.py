"""
Módulo para consultas em linguagem natural ao banco de dados de futebol usando LangChain.
"""

# pylint: disable=broad-exception-caught

import os
from typing import Optional

from langchain_community.agent_toolkits import create_sql_agent
from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langchain_community.utilities import SQLDatabase
from langchain_openai import ChatOpenAI


class FootballDatabaseAgent:
    """
    Agente LangChain para consultas em linguagem natural ao banco de dados de futebol.

    Este agente permite fazer perguntas sobre:
    - Competições
    - Partidas
    - Eventos (passes, chutes, dribles, etc.)

    Exemplos de perguntas:
    - "Quem foi o atleta que realizou mais passes em profundidade nesta temporada?"
    - "Quantos chutes ao gol o Neymar fez?"
    - "Quando em contra ataque, qual era a taxa de gols do Barcelona?"
    """

    def __init__(
        self,
        db_path: str = "data/database/football.db",
        model: str = "gpt-4",
        temperature: float = 0,
        verbose: bool = True,
    ):
        """
        Inicializa o agente de consultas SQL.

        Args:
            db_path: Caminho para o banco de dados SQLite
            model: Modelo OpenAI a ser utilizado (gpt-4, gpt-3.5-turbo, etc.)
            temperature: Temperatura para geração de respostas
            verbose: Se True, mostra o processo de raciocínio do agente
        """
        self.db_path = db_path
        self.verbose = verbose

        # Verifica se a chave da API OpenAI está configurada
        if not os.getenv("OPENAI_API_KEY"):
            raise ValueError(
                "OPENAI_API_KEY não encontrada. Configure a variável de ambiente."
            )

        # Conecta ao banco de dados
        self.db = SQLDatabase.from_uri(f"sqlite:///{db_path}")

        # Configura o LLM
        self.llm = ChatOpenAI(
            model=model,
            temperature=temperature,
        )

        # Cria o toolkit SQL
        self.toolkit = SQLDatabaseToolkit(
            db=self.db,
            llm=self.llm,
        )

        # Cria o agente SQL
        self.agent = create_sql_agent(
            llm=self.llm,
            db=self.db,
            verbose=verbose,
            agent_type="openai-tools",
            handle_parsing_errors=True,
            max_iterations=10,
        )

        # Adiciona contexto sobre o esquema do banco
        self._add_context()

    def _add_context(self):
        """Adiciona contexto sobre o esquema e significado das tabelas."""
        self.context = """
        O banco de dados contém dados da temporada 2015/2016 da La Liga (Statsbomb).
        
        TABELAS:
        
        1. competition: Informações sobre competições
           - competition_id, season_id, country_name, competition_name, etc.
        
        2. match: Informações sobre partidas
           - match_id, match_date, home_team, away_team, scores, etc.
        
        3. event: Eventos detalhados das partidas (passes, chutes, dribles, etc.)
           - Colunas principais: id, match_id, period, minute, second, type_name, player_name, team_name, location_x, location_y, goalshot_in_next_10_seconds, event_zone
           - Tipos de eventos (coluna type_name): ['Starting XI', 'Half Start', 'Pass', 'Ball Receipt*', 'Carry', 'Pressure', 'Miscontrol', 'Duel', 'Interception', 'Goal Keeper', 'Clearance', 'Ball Recovery', 'Shot', 'Foul Committed', 'Foul Won', 'Dribbled Past', 'Dribble', 'Block', 'Dispossessed', 'Injury Stoppage', 'Player Off', 'Player On', 'Substitution', 'Half End', 'Tactical Shift', 'Bad Behaviour', 'Shield', '50/50', 'Offside', 'Referee Ball-Drop', 'Error', 'Own Goal For', 'Own Goal Against']
           - Para passes em profundidade: passing_through_ball = 1
           - Para chutes: type_name = 'Shot'
           - Para contra-ataques/transições ofensivas: play_pattern_name = 'From Counter'
           - Para jogadas normais/organizações ofensivas: play_pattern_name = 'Regular Play'
           - Para passes incompletos: passing_outcome_name = 'Incomplete'
           - Para gols: shot_outcome_name = 'Goal'

        3.1. play_pattern_name (['Regular Play', 'From Kick Off', 'From Throw In', 'From Keeper', 'From Corner', 'From Goal Kick', 'From Free Kick', 'From Counter', 'Other']):

        - Regular Play: Jogadas regulares
        - From Kick Off: Jogadas iniciadas a partir do lançamento inicial
        - From Throw In: Jogadas iniciadas a partir do lançamento de uma bola
        - From Keeper: Jogadas iniciadas a partir do lançamento de uma bola pelo goleiro
        - From Corner: Jogadas iniciadas a partir do lançamento de uma bola pela lateral
        - From Goal Kick: Jogadas iniciadas a partir do lançamento de uma bola pela linha de gol
        - From Free Kick: Jogadas iniciadas a partir do lançamento de uma bola pela linha de free kick
        - From Counter: Jogadas iniciadas a partir de uma contra-ataque

        3.2. shot_outcome_name (['Goal', 'Off T', 'Saved', 'Blocked', 'Post', 'Wayward', 'Saved Off Target', 'Saved to Post', None]):

        - Goal: Gol
        - Off T: Gol fora do gol
        - Saved: Salvo
        - Blocked: Bloqueado
        - Post: Bola bateu na trave
        - Wayward: Bola fora do gol
        - Saved Off Target: Salvo fora do gol
        - Saved to Post: Salvo na trave
        - None: Não há informação

        3.3. passing_outcome_name ([None, 'Out', 'Incomplete', 'Unknown', 'Pass Offside', 'Injury Clearance']):

        - None: Passe correto
        - Out: Bola saiu da área
        - Incomplete: Passe incompleto
        - Unknown: Não há informação
        - Pass Offside: Passe fora de lado
        - Injury Clearance: Passe de recuperação de lesão

        3.4. dribble_outcome_name ([None, 'Complete', 'Incomplete']):

        - None: Não há informação
        - Complete: Drible completo
        - Incomplete: Drible incompleto

        DICAS IMPORTANTES:
        - Passes em profundidade: verificar coluna 'passing_through_ball'
        - Gols: verificar shot_outcome_name = 'Goal'
        - Contra-ataques: verificar play_pattern_name = 'Counter'
        - Nomes de jogadores estão em 'player_name'
        - Nomes de times estão em 'team_name'

        IMPORTANTE:
        - Ao filtrar por nomes de jogadores na coluna player_name, você NUNCA deve usar o operador =.
        Em vez disso, SEMPRE use o operador LIKE com o padrão %nome% para garantir que nomes comuns ou parciais sejam encontrados.
        É importante verificar se neste processo, não há mais de um id (coluna player_id) para o mesmo jogador (caso de nomes similares).
        Por exemplo, se o usuário perguntar sobre 'Messi', você deve gerar WHERE player_name LIKE '%Messi%'.
        """

    def ask(self, question: str) -> str:
        """
        Faz uma pergunta em linguagem natural e retorna a resposta.

        Args:
            question: Pergunta em linguagem natural

        Returns:
            Resposta em linguagem natural
        """
        # Adiciona contexto à pergunta
        enhanced_question = f"""
        {self.context}
        
        PERGUNTA DO USUÁRIO: {question}
        
        Por favor, responda em português de forma clara e objetiva.
        Se precisar fazer cálculos ou agregações, use SQL apropriado.
        """

        try:
            response = self.agent.invoke({"input": enhanced_question})
            return response.get(
                "output", "Desculpe, não consegui processar sua pergunta."
            )
        except Exception as e:
            return f"Erro ao processar pergunta: {str(e)}"

    def get_table_info(self, table_name: Optional[str] = None) -> str:
        """
        Retorna informações sobre as tabelas do banco de dados.

        Args:
            table_name: Nome da tabela específica (opcional)

        Returns:
            Informações sobre a(s) tabela(s)
        """
        if table_name:
            return self.db.get_table_info_no_throw([table_name])
        return self.db.get_table_info_no_throw()

    def execute_sql(self, query: str) -> str:
        """
        Executa uma query SQL diretamente.

        Args:
            query: Query SQL a ser executada

        Returns:
            Resultado da query
        """
        return self.db.run(query)


def create_agent(
    db_path: str = "data/database/football.db",
    model: str = "gpt-4",
    verbose: bool = True,
) -> FootballDatabaseAgent:
    """
    Factory function para criar um agente de consultas SQL.

    Args:
        db_path: Caminho para o banco de dados
        model: Modelo OpenAI a ser utilizado
        verbose: Se True, mostra detalhes do processamento

    Returns:
        Instância do FootballDatabaseAgent
    """
    return FootballDatabaseAgent(
        db_path=db_path,
        model=model,
        verbose=verbose,
    )
