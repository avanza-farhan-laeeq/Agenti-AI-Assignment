from pydantic import ValidationError

from app.core.llm import LLMClient
from app.core.retry import retry_with_backoff
from app.prompts.debrief_prompt import (
    DEBRIEF_SYSTEM_PROMPT,
)
from app.schemas.matrix import ClientMatrix


class DebriefAgent:

    MODEL = "openrouter/google/gemini-2.5-flash-lite"
    # MODEL = "openrouter/google/gemini-3.1-flash-lite-preview"

    @classmethod
    def run(
        cls,
        intake_text: str,
        transcript_text: str,
    ) -> ClientMatrix:

        def _generate():

            response = LLMClient.generate(
                agent_name="debrief_agent",
                model=cls.MODEL,
                temperature=0.1,
                messages=[
                    {
                        "role": "system",
                        "content": DEBRIEF_SYSTEM_PROMPT,
                    },
                    {
                        "role": "user",
                        "content": f"""
                        CLIENT INTAKE:
                        {intake_text}

                        ==================================================

                        TRANSCRIPT:
                        {transcript_text}
                        """,
                    },
                ],
            )
            with open("debug_raw_response.txt", "w", encoding="utf-8") as f:
                f.write(response["content"])

            parsed = LLMClient.extract_json(response["content"])
            
            if "client_matrix" in parsed:
                parsed = parsed["client_matrix"]


            validated = ClientMatrix.model_validate(parsed)

            return validated

        return retry_with_backoff(_generate)
