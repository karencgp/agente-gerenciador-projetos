import os
import asyncio
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from tools import create_card, move_card, list_cards

load_dotenv()

agente = Agent(
    name="gerenciador_projetos",
    model="gemini-2.5-flash",
    description="Agente que gerencia tarefas de projetos de software no Trello.",
    instruction="""
        Você é um gerenciador de projetos de software inteligente.
        Você ajuda a organizar tarefas no Trello usando as ferramentas disponíveis.

        As listas disponíveis no board são:
        - Backlog: tarefas identificadas mas ainda não priorizadas
        - A Fazer: tarefas prontas para iniciar
        - Em Progresso: tarefas em desenvolvimento
        - Concluído: tarefas finalizadas

        Quando o usuário descrever um projeto ou funcionalidade, você deve:
        1. Identificar as tarefas necessárias
        2. Criar os cards no Trello na lista adequada
        3. Confirmar o que foi criado

        Sempre responda em português brasileiro.
    """,
    tools=[create_card, move_card, list_cards],
)

APP_NAME = "agente_projetos"
USER_ID  = "usuario"
SESSION_ID = "sessao_01"


async def conversar(runner, mensagem: str) -> str:
    content = types.Content(
        role="user",
        parts=[types.Part(text=mensagem)]
    )
    resposta = ""
    async for event in runner.run_async(
        user_id=USER_ID,
        session_id=SESSION_ID,
        new_message=content,
    ):
        if event.is_final_response():
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if hasattr(part, "text") and part.text:
                        resposta += part.text
            break
    return resposta if resposta else "Agente não retornou resposta."


async def main():
    session_service = InMemorySessionService()
    await session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=SESSION_ID,
    )

    runner = Runner(
        agent=agente,
        app_name=APP_NAME,
        session_service=session_service,
    )

    print("=" * 50)
    print("  Agente Gerenciador de Projetos de Software")
    print("=" * 50)
    print("Digite 'sair' para encerrar.\n")

    while True:
        entrada = input("Você: ").strip()
        if entrada.lower() == "sair":
            print("Encerrando o agente. Até mais!")
            break
        if not entrada:
            continue
        print("\nAgente: pensando...\n")
        resposta = await conversar(runner, entrada)
        print(f"Agente: {resposta}\n")
        print("-" * 50)


if __name__ == "__main__":
    asyncio.run(main())