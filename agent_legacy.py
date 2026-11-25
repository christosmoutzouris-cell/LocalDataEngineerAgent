
import argparse
import json
import urllib.request
import urllib.error

from tools.csv_profiler import profile_csv


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen3:4b"


from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INSTRUCTIONS_FILE = BASE_DIR / "AGENTS.md"


def load_instructions() -> str:
    if not INSTRUCTIONS_FILE.exists():
        raise FileNotFoundError(
            f"Instructions file not found: {INSTRUCTIONS_FILE}"
        )

    return INSTRUCTIONS_FILE.read_text(encoding="utf-8")


def ask_ollama(report: dict) -> str:
    """Send a profiling report to the local Ollama model."""

    payload = {
    "model": MODEL,
    "stream": False,
    "think": False,
    "keep_alive": "5m",
    "messages": [
        {
            "role": "system",
            "content": load_instructions()
        },
        {
            "role": "user",
            "content": (
                "Analyze the following CSV profiling report.\n"
                "Report only findings supported by the data.\n"
                "Do not infer business-rule or referential-integrity violations.\n"
                "Keep the analysis concise, with actionable recommendations.\n\n"
                + json.dumps(report, indent=2, ensure_ascii=False)
            )
        }
    ],
    "options": {
        "temperature": 0.2,
        "num_predict": 500
    }
     }

    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            result = json.loads(response.read().decode("utf-8"))

        return result["message"]["content"]

    except urllib.error.URLError as error:
        raise RuntimeError(
            f"Could not connect to Ollama: {error}"
        ) from error

    except (KeyError, json.JSONDecodeError) as error:
        raise RuntimeError(
            "Invalid response received from Ollama."
        ) from error


def main():
    parser = argparse.ArgumentParser(
        description="Local Data Engineer Agent"
    )

    parser.add_argument(
        "file",
        help="CSV file to analyze"
    )

    args = parser.parse_args()

    try:
        print("\n[1/2] Profiling CSV file...\n")

        report = profile_csv(args.file)

        print("[2/2] Sending report to Qwen3...\n")

        analysis = ask_ollama(report)

        print("=" * 60)
        print("LOCAL DATA ENGINEER AGENT")
        print("=" * 60)
        print(analysis)
        print("=" * 60)

    except Exception as error:
        print(f"\nERROR: {error}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
