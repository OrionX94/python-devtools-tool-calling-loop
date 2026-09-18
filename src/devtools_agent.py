"""A small tool-calling loop for build, release, and developer diagnostics."""

from __future__ import annotations

import json
import os
from typing import Any, Literal

from openai import OpenAI
from pydantic import BaseModel, Field


class AutomationRequest(BaseModel):
    repository: str = Field(min_length=1)
    branch: str = Field(min_length=1)
    release: Literal["build", "release"]
    diagnostics: list[str] = Field(default_factory=list)


class AutomationResult(BaseModel):
    status: Literal["ready", "blocked"]
    summary: str
    events: list[str]


def build_event(request: AutomationRequest) -> dict[str, Any]:
    return {"event": "build.started", "repository": request.repository, "branch": request.branch}


def release_operation(request: AutomationRequest) -> dict[str, Any]:
    blocked = bool(request.diagnostics)
    return {
        "event": "release.blocked" if blocked else "release.ready",
        "repository": request.repository,
        "diagnostics": request.diagnostics,
    }


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "build_event",
            "description": "Record the beginning of a repository build.",
            "parameters": {
                "type": "object",
                "properties": {
                    "repository": {"type": "string"},
                    "branch": {"type": "string"},
                },
                "required": ["repository", "branch"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "release_operation",
            "description": "Decide whether a release is ready after diagnostics.",
            "parameters": {
                "type": "object",
                "properties": {"diagnostics": {"type": "array", "items": {"type": "string"}}},
                "required": ["diagnostics"],
                "additionalProperties": False,
            },
        },
    },
]


def run_automation(request: AutomationRequest, client: OpenAI | None = None) -> AutomationResult:
    """Run one model/tool handoff, then make the release decision locally."""
    client = client or OpenAI(
        base_url="https://api.infrai.cc/v1", api_key=os.environ["INFRAI_API_KEY"]
    )
    messages: list[dict[str, Any]] = [
        {"role": "system", "content": "You coordinate developer tools. Call build_event, then release_operation."},
        {"role": "user", "content": request.model_dump_json()},
    ]
    events: list[str] = []
    for _ in range(3):
        response = client.chat.completions.create(model="auto", messages=messages, tools=TOOLS, tool_choice="auto")
        message = response.choices[0].message
        messages.append(message.model_dump())
        if not message.tool_calls:
            break
        for call in message.tool_calls:
            result = build_event(request) if call.function.name == "build_event" else release_operation(request)
            events.append(result["event"])
            messages.append({"role": "tool", "tool_call_id": call.id, "content": json.dumps(result)})
    blocked = bool(request.diagnostics)
    return AutomationResult(
        status="blocked" if blocked else "ready",
        summary="release requires diagnostic fixes" if blocked else "release can proceed",
        events=events,
    )
