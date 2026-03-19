#!/usr/bin/env python
from pydantic import BaseModel

from crewai.flow import Flow, listen, start

from trello_pipeline.crews.developer_crew import DeveloperCrew
from trello_pipeline.tools.trello_tools import GetCardsFromListTool, MoveCardTool, GetCardDetailsTool

TODO_LIST_ID = "69839ad328b1da2d0e4d8430"
INPROGRESS_LIST_ID = "69839ad9f59c31386053fa07"


class DevelopmentState(BaseModel):
    description: str = ""
    has_card: bool = False


class DevelopmentFlow(Flow[DevelopmentState]):

    @start()
    def start(self, crewai_trigger_payload: dict = None):
        print("Kicking off")

    @listen(start)
    def pick_card(self):
        print("Picking card")

        cards = GetCardsFromListTool()._run(list_id=TODO_LIST_ID)
        if cards == "Inga kort i listan.":
            print("No cards in TODO, skipping")
            return

        first_card_id = cards.split("[")[1].split("]")[0]
        MoveCardTool()._run(card_id=first_card_id, target_list_id=INPROGRESS_LIST_ID)
        details = GetCardDetailsTool()._run(card_id=first_card_id)

        self.state.description = details
        self.state.has_card = True
        print("Card picked:", details)

    @listen(pick_card)
    def develop_code(self):
        if not self.state.has_card:
            print("No card to develop, skipping")
            return

        print("Developing code")
        result = (
            DeveloperCrew()
            .crew()
            .kickoff(inputs={"task_description": self.state.description})
        )

        print("Development done", result.raw)


def kickoff():
    DevelopmentFlow().kickoff()


def serve(interval: int = 60):
    """Poll Trello for new cards and run the flow continuously."""
    import time

    print(f"Trello pipeline running (polling every {interval}s). Ctrl+C to stop.")
    while True:
        try:
            DevelopmentFlow().kickoff()
        except Exception as e:
            print(f"Flow error: {e}")
        time.sleep(interval)


def plot():
    poem_flow = DevelopmentFlow()
    poem_flow.plot()


def run_with_trigger():
    """
    Run the flow with trigger payload.
    """
    import json
    import sys

    # Get trigger payload from command line argument
    if len(sys.argv) < 2:
        raise Exception("No trigger payload provided. Please provide JSON payload as argument.")

    try:
        trigger_payload = json.loads(sys.argv[1])
    except json.JSONDecodeError:
        raise Exception("Invalid JSON payload provided as argument")

    # Create flow and kickoff with trigger payload
    # The @start() methods will automatically receive crewai_trigger_payload parameter
    poem_flow = DevelopmentFlow()

    try:
        result = poem_flow.kickoff({"crewai_trigger_payload": trigger_payload})
        return result
    except Exception as e:
        raise Exception(f"An error occurred while running the flow with trigger: {e}")


if __name__ == "__main__":
    kickoff()
