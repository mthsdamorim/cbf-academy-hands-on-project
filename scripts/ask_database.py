"""
Script para fazer perguntas em linguagem natural ao banco de dados de futebol.

Uso:
    python scripts/ask_database.py "Sua pergunta aqui"

Exemplos:
    python scripts/ask_database.py "Quem foi o artilheiro da temporada?"
    python scripts/ask_database.py "Quantos gols o Messi marcou?"
"""

# pylint: disable=broad-exception-caught

import argparse
import os
import sys
import traceback

from pathlib import Path

from cbf_academy_hands_on_project.sql_agent import create_agent

PROJECT_ROOT = Path(__file__).parent.parent
print(f"PROJECT_ROOT: {PROJECT_ROOT}")


def main():
    """Função principal do script."""
    parser = argparse.ArgumentParser(
        description="Faça perguntas em linguagem natural ao banco de dados de futebol."
    )
    parser.add_argument(
        "pergunta",
        type=str,
        help="Pergunta em linguagem natural sobre os dados de futebol",
    )
    parser.add_argument(
        "--model",
        type=str,
        default="gpt-4",
        choices=["gpt-4", "gpt-3.5-turbo"],
        help="Modelo OpenAI a ser utilizado (padrão: gpt-4)",
    )
    parser.add_argument(
        "--db-path",
        type=str,
        default="data/database/football.db",
        help="Caminho para o banco de dados (padrão: data/database/football.db)",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Mostra o processo de raciocínio do agente",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Mostra apenas a resposta final",
    )

    args = parser.parse_args()

    # Verifica se a chave da API está configurada
    if not os.getenv("OPENAI_API_KEY"):
        print("ERROR: OPENAI_API_KEY não encontrada!")
        print("\nConfigure a variável de ambiente:")
        print('  export OPENAI_API_KEY="sua-chave-aqui"')
        sys.exit(1)

    # Resolve o caminho do banco de dados
    db_path = PROJECT_ROOT / args.db_path

    if not db_path.exists():
        print(f"ERROR: Banco de dados não encontrado em {db_path}")
        sys.exit(1)

    # Cria o agente
    if not args.quiet:
        print("Creating SQL agent with LangChain...")
        print(f"   Modelo: {args.model}")
        print(f"   Banco de dados: {db_path}")
        print()

    try:
        agent = create_agent(
            db_path=str(db_path),
            model=args.model,
            verbose=args.verbose and not args.quiet,
        )

        if not args.quiet:
            print("Agent created successfully!")
            print()
            print("=" * 80)
            print(f"PERGUNTA: {args.pergunta}")
            print("=" * 80)
            print()

        # Faz a pergunta
        resposta = agent.ask(args.pergunta)

        # Mostra a resposta
        if not args.quiet:
            print()
            print("=" * 80)
            print("RESPOSTA:")
            print("=" * 80)

        print(resposta)

    except Exception as e:
        print(f"ERROR: Error processing question: {str(e)}")
        if args.verbose:
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
