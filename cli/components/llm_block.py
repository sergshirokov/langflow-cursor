"""OpenAI Chat Completions with optional tool calling (Calculator)."""

from __future__ import annotations

import json
from typing import Any

from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam

from cli.components.calculator_tool import OPENAI_TOOL, TOOL_NAME, dispatch_calculator
from cli.config import Settings


def _assistant_message_payload(msg: Any) -> ChatCompletionMessageParam:
    """Rebuild assistant message for ``messages``, including optional ``tool_calls``."""

    tc_list = getattr(msg, "tool_calls", None)
    serialized = (
        [
            {
                "id": tc.id,
                "type": "function",
                "function": {
                    "name": tc.function.name,
                    "arguments": tc.function.arguments,
                },
            }
            for tc in tc_list
        ]
        if tc_list
        else None
    )
    payload: ChatCompletionMessageParam = {
        "role": "assistant",
        "content": msg.content if msg.content is not None else "",
    }
    if serialized:
        payload["tool_calls"] = serialized
    return payload


class LLMBlock:
    """Single user turn: optional tool rounds, then assistant text."""

    _MAX_TOOL_ROUNDS = 12

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client = OpenAI(api_key=settings.openai_api_key)

    def generate(self, user_message: str) -> str:
        """Legacy path without tools."""

        resp = self._client.chat.completions.create(
            model=self._settings.model,
            messages=[
                {"role": "system", "content": self._settings.system_prompt},
                {"role": "user", "content": user_message},
            ],
            temperature=self._settings.temperature,
            max_tokens=self._settings.max_tokens,
        )
        choice = resp.choices[0]
        content = choice.message.content
        return content.strip() if content else ""

    def generate_with_calculator(self, user_message: str) -> str:
        """Run model with Calculator tool until no tool calls remain or limit hit."""

        system_hint = (
            f"{self._settings.system_prompt}\n\n"
            "When the user asks for numeric calculations, arithmetic, or asks you to evaluate "
            f'a formula, always call the function `{TOOL_NAME}` with an `expression` string and '
            "use its result in your reply. Prefer the tool over mental math."
        )

        messages: list[ChatCompletionMessageParam] = [
            {"role": "system", "content": system_hint},
            {"role": "user", "content": user_message},
        ]

        rounds = 0
        tools = [OPENAI_TOOL]

        while rounds < self._MAX_TOOL_ROUNDS:
            rounds += 1
            resp = self._client.chat.completions.create(
                model=self._settings.model,
                messages=messages,
                tools=tools,
                tool_choice="auto",
                temperature=self._settings.temperature,
                max_tokens=self._settings.max_tokens,
            )

            msg = resp.choices[0].message
            tool_calls = getattr(msg, "tool_calls", None) or []

            if not tool_calls:
                return (msg.content or "").strip()

            messages.append(_assistant_message_payload(msg))

            for tc in tool_calls:
                if tc.function.name != TOOL_NAME:
                    payload = json.dumps({"error": f"unknown_tool:{tc.function.name}"})
                else:
                    payload = dispatch_calculator(tc.function.arguments)

                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": payload,
                    }
                )

        return "Error: exceeded maximum tool-call rounds."
