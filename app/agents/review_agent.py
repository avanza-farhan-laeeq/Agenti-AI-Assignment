from app.core.llm import LLMClient
from app.core.retry import retry_with_backoff
from app.prompts.review_prompt import (
    REVIEW_SYSTEM_PROMPT,
)
from app.schemas.review import (
    StructuredReview,
)


class ReviewAgent:

    MODEL = "openrouter/google/gemini-2.5-flash-lite"
    # MODEL = "openrouter/google/gemini-3.1-flash-lite-preview"

    @classmethod
    def critique(
        cls,
        proposal_markdown: str,
        matrix_json: dict,
        prior_feedback: str = "",
    ):

        def _generate():

            response = LLMClient.generate(
                agent_name="review_agent",
                model=cls.MODEL,
                temperature=0.2,
                messages=[
                    {
                        "role": "system",
                        "content": REVIEW_SYSTEM_PROMPT,
                    },
                    {
                        "role": "user",
                        "content": f"""
                        CLIENT MATRIX:
                        {matrix_json}

                        ==================================================

                        PROPOSAL:
                        {proposal_markdown}

                        ==================================================

                        PRIOR FEEDBACK:
                        {prior_feedback}

                        Return structured review JSON.
                        """,
                    },
                ],
            )

            parsed = LLMClient.extract_json(response["content"])
            
            for key in [
                "client_matrix",
                "review",
                "proposal",
                "response",
                "data",
            ]:
                if key in parsed and isinstance(parsed[key], dict):
                    parsed = parsed[key]
                    break

            validated = StructuredReview.model_validate(parsed)

            return validated
        
        return retry_with_backoff(_generate)

    @classmethod
    def translate_feedback(
        cls,
        human_feedback: str,
    ):

        def _generate():

            response = LLMClient.generate(
                agent_name="feedback_translation",
                model=cls.MODEL,
                temperature=0.1,
                messages=[
                    {
                        "role": "system",
                        "content": """
                        You translate human proposal feedback
                        into structured implementation directives.

                        Return ONLY valid JSON.
                        """,
                    },
                    {
                        "role": "user",
                        "content": f"""
                        Human Feedback:

                        {human_feedback}

                        Convert this into:
                        - summary
                        - directives
                        - priority
                        - rationale
                        """,
                    },
                ],
            )

            parsed = LLMClient.extract_json(response["content"])

            return parsed

        return retry_with_backoff(_generate)
