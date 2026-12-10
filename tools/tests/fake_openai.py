"""A stand-in for the OpenAI client: records every request and answers without the network.

Used by the translation regression test. Nothing is sent anywhere.

    client = FakeClient()
    client.chat.completions.create(model=..., messages=[...])
    client.requests   -> list of the keyword arguments of every call

Answers (every Hebrew word becomes "كلمة"; spaces, punctuation and code are kept,
as a real model keeps them):
    numbered segments "[1] ...\n[2] ..."  -> the same numbered lines, translated  (translate_xml)
    a prompt ending in "Input:\n<json>"   -> the same JSON, translated, "code" fields kept
                                             (translate_questions)
    anything else                         -> "ok"  (preflight)
"""
import json
import re
from types import SimpleNamespace

HEB_WORD = re.compile("[א-ת][א-ת\"'׳״]*")


def _tr(text):
    return HEB_WORD.sub("كلمة", text)


def _arabic(obj):
    if isinstance(obj, str):
        return _tr(obj)
    if isinstance(obj, dict):
        if obj.get("type") == "code":
            return obj
        return {k: (v if k in ("code", "codeSnippet", "snippet") else _arabic(v)) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_arabic(v) for v in obj]
    return obj


def answer(messages):
    last = messages[-1]["content"]
    if "\nInput:\n" in last:
        return json.dumps(_arabic(json.loads(last.split("\nInput:\n", 1)[1])), ensure_ascii=False)
    items = re.findall(r"^\[(\d+)\] (.*)$", last, re.M)
    if items:
        return "\n".join(f"[{n}] {_tr(t)}" for n, t in items)
    return "ok"


class _Completions:
    def __init__(self, owner):
        self.owner = owner

    def create(self, **kwargs):
        self.owner.requests.append(kwargs)
        text = answer(kwargs["messages"])
        usage = SimpleNamespace(prompt_tokens=100, completion_tokens=50,
                                completion_tokens_details=None, prompt_tokens_details=None)
        msg = SimpleNamespace(content=text)
        return SimpleNamespace(choices=[SimpleNamespace(message=msg)], usage=usage)


class FakeClient:
    def __init__(self, api_key=None):
        self.requests = []
        self.chat = SimpleNamespace(completions=_Completions(self))
