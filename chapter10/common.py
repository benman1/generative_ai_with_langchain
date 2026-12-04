"""Scripted chat models so every listing in chapter 10 runs without an API key.

A scripted model replays the messages you give it, in order. That is enough to
test a guardrail, because a guardrail reacts to messages and not to how they
were produced. Set CH10_MODEL (for example "anthropic:claude-sonnet-5-5") and
the matching API key to run a listing against a real model instead.
"""

import os
from itertools import count, cycle

from langchain.chat_models import init_chat_model
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage
from pydantic import Field


class ScriptedModel(GenericFakeChatModel):
    """Replays AIMessage objects, accepts bind_tools and records every call."""

    calls: list = Field(default_factory=list)

    def bind_tools(self, tools, **kwargs):
        return self

    def _generate(self, messages, *args, **kwargs):
        self.calls.append(messages)
        return super()._generate(messages, *args, **kwargs)


def scripted(*messages, loop=False):
    """A model that replays `messages`; with loop=True it repeats them forever."""
    return ScriptedModel(messages=cycle(messages) if loop else iter(messages))


def say(text):
    return AIMessage(content=text)


_ids = count()


def call(name, **args):
    """An AIMessage that asks for one tool call, with a unique call id."""
    tool_call = {"name": name, "args": args, "id": f"call_{name}_{next(_ids)}"}
    return AIMessage(content="", tool_calls=[tool_call])


def looping_model(name, **args):
    """A model that requests the same tool call every turn, without end."""
    return ScriptedModel(messages=(call(name, **args) for _ in iter(int, 1)))


def get_model(*script):
    """The model named in CH10_MODEL, or a scripted one that replays `script`."""
    name = os.environ.get("CH10_MODEL")
    return init_chat_model(name) if name else scripted(*script)
