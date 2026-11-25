
import json
import urllib.request
import urllib.error

from config.settings import (
    OLLAMA_CHAT_ENDPOINT,
    MODEL,
    TEMPERATURE,
    NUM_PREDICT,
    THINK,
    REQUEST_TIMEOUT,
)


class OllamaClient:
    """Client for communicating with the local Ollama API."""

    def __init__(self, model: str = MODEL):
        self.model = model

    def chat(self, messages: list, tools: list | None = None) -> dict:
        """Send messages and optional tool definitions to Ollama."""

        payload = {
            "model": self.model,
            "stream": False,
            "think": THINK,
            "keep_alive": "5m",
            "messages": messages,
            "options": {
                "temperature": TEMPERATURE,
                "num_predict": NUM_PREDICT,
            },
        }

        if tools:
            payload["tools"] = tools

        request = urllib.request.Request(
            OLLAMA_CHAT_ENDPOINT,
            data=json.dumps(
                payload,
                ensure_ascii=False
            ).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urllib.request.urlopen(
                request,
                timeout=REQUEST_TIMEOUT
            ) as response:
                result = json.loads(
                    response.read().decode("utf-8")
                )

            if "message" not in result:
                raise RuntimeError(
                    "Ollama response does not contain a message."
                )

            return result

        except urllib.error.HTTPError as error:
            details = error.read().decode(
                "utf-8",
                errors="replace"
            )
            raise RuntimeError(
                f"Ollama HTTP error {error.code}: {details}"
            ) from error

        except urllib.error.URLError as error:
            raise RuntimeError(
                f"Cannot connect to Ollama: {error}"
            ) from error

        except json.JSONDecodeError as error:
            raise RuntimeError(
                "Ollama returned invalid JSON."
            ) from error
