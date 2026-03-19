#!/usr/bin/env python
from random import randint

from pydantic import BaseModel

from crewai.flow import Flow, listen, start

from trello_pipeline.crews.development_crew import DevelopmentCrew


class DevelopmentState(BaseModel):
    description: str = ""


class DevelopmentFlow(Flow[DevelopmentState]):

    @start()
    def start(self, crewai_trigger_payload: dict = None):
        print("Kicking off")

    @listen(start)
    def pick_card(self):
        print("Picking card")
        result = (
            DevelopmentCrew()
            .crew()
            .kickoff()
        )

        print("Flow done", result.raw)


def kickoff():
    poem_flow = DevelopmentFlow()
    poem_flow.kickoff()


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
