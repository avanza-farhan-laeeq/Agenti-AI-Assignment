import json
import os
import time

from dotenv import load_dotenv
from litellm import completion

from app.core.logging import logger

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

DEFAULT_MODEL = "openrouter/google/gemini-2.5-flash-lite"

class LLMClient:

    @staticmethod
    def generate(
        *,
        agent_name: str,
        messages: list,
        model: str = DEFAULT_MODEL,
        temperature: float = 0.2,
    ):

        start_time = time.time()

        response = completion(
            model=model,
            messages=messages,
            api_key=OPENROUTER_API_KEY,
            api_base=OPENROUTER_BASE_URL,
            temperature=temperature,
        )

        latency = round(time.time() - start_time, 2)

        content = response.choices[0].message.content

        usage = getattr(response, "usage", {})

        logger.info(
            "llm_call",
            agent=agent_name,
            model=model,
            latency=latency,
            usage=str(usage),
        )

        return {
            "content": content,
            "usage": usage,
            "latency": latency,
        }

    @staticmethod
    def extract_json(content: str):

        content = content.strip()

        # Remove markdown fences
        if content.startswith("```json"):
            content = content.replace("```json", "", 1)

        if content.startswith("```"):
            content = content.replace("```", "", 1)

        if content.endswith("```"):
            content = content[:-3]

        content = content.strip()

        # Try direct parse first
        try:
            return json.loads(content)

        except Exception:
            pass

        # Try extracting JSON object
        try:

            start = content.find("{")
            end = content.rfind("}")

            if start != -1 and end != -1:

                json_str = content[start:end + 1]

                return json.loads(json_str)

        except Exception:
            pass

        # Debug helper
        print("\\n====== RAW MODEL OUTPUT ======\\n")
        print(content[:3000])
        print("\\n==============================\\n")

        raise ValueError(
            "Model output was not valid JSON"
        )