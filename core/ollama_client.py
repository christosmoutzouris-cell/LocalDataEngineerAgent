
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

    def chat(
    self,
    messages: list,
    tools: list | None = None,
    think: bool | None = None,
    num_predict: int | None = None,
    response_format: str | dict | None = None,
    ) -> dict:
        """Send messages and optional tool definitions to Ollama."""
    
        # Use the global THINK setting when no specific value is provided.
        # This preserves the existing behavior of the Agent.
        effective_think = THINK if think is None else think
    # Use the default token limit unless the caller specifies another value.
        effective_num_predict = (
            NUM_PREDICT if num_predict is None else num_predict
        )
        # Build the request payload for Ollama.
        payload = {
            "model": self.model,
            "stream": False,
            "think": effective_think,
            "keep_alive": "5m",
            "messages": messages,
            "options": {
                "temperature": TEMPERATURE,
                "num_predict": effective_num_predict,
            },
        }
        if response_format is not None:
            payload["format"] = response_format
    
        # Include tool definitions only when tools are provided.
        if tools:
            payload["tools"] = tools
    
        # Create the HTTP POST request.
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
            # Send the request and wait for Ollama's response.
            with urllib.request.urlopen(
                request,
                timeout=REQUEST_TIMEOUT
            ) as response:
                result = json.loads(
                    response.read().decode("utf-8")
                )
    
            # Validate the response structure.
            if "message" not in result:
                raise RuntimeError(
                    "Ollama response does not contain a message."
                )
    
            return result
    
        except urllib.error.HTTPError as error:
            # Capture the error details returned by Ollama.
            details = error.read().decode(
                "utf-8",
                errors="replace"
            )
            raise RuntimeError(
                f"Ollama HTTP error {error.code}: {details}"
            ) from error
    
        except urllib.error.URLError as error:
            # Handle connection errors.
            raise RuntimeError(
                f"Cannot connect to Ollama: {error}"
            ) from error
    
        except json.JSONDecodeError as error:
            # Handle invalid JSON responses.
            raise RuntimeError(
                "Ollama returned invalid JSON."
            ) from error