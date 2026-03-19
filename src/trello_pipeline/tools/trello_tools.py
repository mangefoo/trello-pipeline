# trello_tools.py

import os
import requests
from crewai.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field

# --- Trello API Config ---
TRELLO_API_KEY = os.getenv("TRELLO_API_KEY")
TRELLO_TOKEN = os.getenv("TRELLO_TOKEN")
BASE_URL = "https://api.trello.com/1"


# --- Input Schemas (vad agenten skickar in) ---

class GetCardsInput(BaseModel):
    """Input för att hämta kort från en lista."""
    list_id: str = Field(..., description="Trello list ID att hämta kort från")


class MoveCardInput(BaseModel):
    """Input för att flytta ett kort till en annan lista."""
    card_id: str = Field(..., description="Kort-ID att flytta")
    target_list_id: str = Field(..., description="Mål-listans ID")


class GetCardDetailsInput(BaseModel):
    """Input för att hämta detaljer om ett kort."""
    card_id: str = Field(..., description="Kort-ID att hämta")


# --- Tools ---

class GetCardsFromListTool(BaseTool):
    """
    Hämtar alla kort från en Trello-lista.
    
    Agenten använder detta för att se vilka tasks som finns i TODO.
    """
    name: str = "get_trello_cards"
    description: str = "Hämta alla kort från en Trello-lista. Returnerar lista med kort (id, namn, beskrivning)."
    args_schema: Type[BaseModel] = GetCardsInput

    def _run(self, list_id: str) -> str:
        url = f"{BASE_URL}/lists/{list_id}/cards"
        params = {
            "key": TRELLO_API_KEY,
            "token": TRELLO_TOKEN,
            "fields": "id,name,desc"
        }
        
        response = requests.get(url, params=params)
        
        if response.status_code != 200:
            return f"Error: {response.status_code} - {response.text}"
        
        cards = response.json()
        
        # Formatera för agenten
        result = []
        for card in cards:
            result.append(f"- [{card['id']}] {card['name']}: {card['desc'][:100]}...")
        
        return "\n".join(result) if result else "Inga kort i listan."


class MoveCardTool(BaseTool):
    """
    Flyttar ett kort till en annan lista.
    
    Agenten använder detta för att uppdatera task-status:
    TODO → IN PROGRESS → REVIEW → DONE
    """
    name: str = "move_trello_card"
    description: str = "Flytta ett Trello-kort till en annan lista (ändra status)."
    args_schema: Type[BaseModel] = MoveCardInput

    def _run(self, card_id: str, target_list_id: str) -> str:
        url = f"{BASE_URL}/cards/{card_id}"
        params = {
            "key": TRELLO_API_KEY,
            "token": TRELLO_TOKEN,
            "idList": target_list_id
        }
        
        response = requests.put(url, params=params)
        
        if response.status_code != 200:
            return f"Error: {response.status_code} - {response.text}"
        
        return f"Kort {card_id} flyttat till lista {target_list_id}."


class GetCardDetailsTool(BaseTool):
    """
    Hämtar full info om ett specifikt kort.
    
    Agenten använder detta för att läsa task-beskrivningen
    innan den börjar implementera.
    """
    name: str = "get_card_details"
    description: str = "Hämta fullständig information om ett Trello-kort (för att förstå tasken)."
    args_schema: Type[BaseModel] = GetCardDetailsInput

    def _run(self, card_id: str) -> str:
        url = f"{BASE_URL}/cards/{card_id}"
        params = {
            "key": TRELLO_API_KEY,
            "token": TRELLO_TOKEN,
            "fields": "id,name,desc,labels"
        }
        
        response = requests.get(url, params=params)
        
        if response.status_code != 200:
            return f"Error: {response.status_code} - {response.text}"
        
        card = response.json()
        
        return f"""
Task: {card['name']}
ID: {card['id']}
Beskrivning:
{card['desc']}
Labels: {[l['name'] for l in card.get('labels', [])]}
"""