"""A graph for `langgraph dev`: the langgraph.json file names it as `./graph.py:agent`."""

from itertools import count

from langchain.agents import create_agent
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage


class ScriptedModel(GenericFakeChatModel):
    def bind_tools(self, tools, **kwargs):
        return self


# a fresh message per turn: a reused AIMessage keeps its id, so LangGraph would update it in place
replies = (AIMessage(f"A change on LHR-KEF costs 40 GBP. (reply {n})") for n in count(1))

agent = create_agent(ScriptedModel(messages=replies), system_prompt="You are a concise assistant.")
