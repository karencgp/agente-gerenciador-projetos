import os
import requests
from dotenv import load_dotenv

load_dotenv()

TRELLO_API_KEY = os.getenv("TRELLO_API_KEY")
TRELLO_TOKEN   = os.getenv("TRELLO_TOKEN")
TRELLO_BOARD_ID = os.getenv("TRELLO_BOARD_ID")

BASE_URL = "https://api.trello.com/1"
AUTH     = {"key": TRELLO_API_KEY, "token": TRELLO_TOKEN}


def get_lists() -> dict:
    """Retorna todas as listas do board do Trello."""
    url = f"{BASE_URL}/boards/{TRELLO_BOARD_ID}/lists"
    response = requests.get(url, params=AUTH)
    lists = response.json()
    return {lst["name"]: lst["id"] for lst in lists}


def create_card(list_name: str, card_name: str, card_desc: str = "") -> str:
    """
    Cria um card em uma lista do Trello.
    Args:
        list_name: Nome da lista (ex: 'Backlog', 'A Fazer')
        card_name: Título do card
        card_desc: Descrição do card
    Returns:
        Mensagem de confirmação
    """
    lists = get_lists()
    if list_name not in lists:
        return f"Lista '{list_name}' não encontrada. Listas disponíveis: {list(lists.keys())}"

    url = f"{BASE_URL}/cards"
    params = {
        **AUTH,
        "idList": lists[list_name],
        "name": card_name,
        "desc": card_desc,
    }
    response = requests.post(url, params=params)
    card = response.json()
    return f"Card '{card['name']}' criado na lista '{list_name}' com sucesso!"


def move_card(card_name: str, destination_list: str) -> str:
    """
    Move um card para outra lista do Trello.
    Args:
        card_name: Nome do card a mover
        destination_list: Nome da lista de destino
    Returns:
        Mensagem de confirmação
    """
    lists = get_lists()
    if destination_list not in lists:
        return f"Lista '{destination_list}' não encontrada. Listas disponíveis: {list(lists.keys())}"

    # Busca todos os cards do board
    url = f"{BASE_URL}/boards/{TRELLO_BOARD_ID}/cards"
    response = requests.get(url, params=AUTH)
    cards = response.json()

    # Encontra o card pelo nome
    card = next((c for c in cards if c["name"].lower() == card_name.lower()), None)
    if not card:
        return f"Card '{card_name}' não encontrado no board."

    # Move o card
    move_url = f"{BASE_URL}/cards/{card['id']}"
    params = {**AUTH, "idList": lists[destination_list]}
    requests.put(move_url, params=params)
    return f"Card '{card_name}' movido para '{destination_list}' com sucesso!"


def list_cards(list_name: str) -> str:
    """
    Lista todos os cards de uma lista específica.
    Args:
        list_name: Nome da lista
    Returns:
        Lista de cards encontrados
    """
    lists = get_lists()
    if list_name not in lists:
        return f"Lista '{list_name}' não encontrada."

    url = f"{BASE_URL}/lists/{lists[list_name]}/cards"
    response = requests.get(url, params=AUTH)
    cards = response.json()

    if not cards:
        return f"Nenhum card encontrado na lista '{list_name}'."

    nomes = [f"- {c['name']}" for c in cards]
    return f"Cards em '{list_name}':\n" + "\n".join(nomes)