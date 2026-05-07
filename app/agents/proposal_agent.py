from app.core.llm import LLMClient
from app.core.retry import retry_with_backoff
from app.prompts.proposal_prompt import (
    PROPOSAL_SYSTEM_PROMPT,
)
from app.tools.crm_lookup import crm_lookup


class ProposalAgent:

    MODEL = "openrouter/google/gemini-2.5-flash-lite"
    # MODEL = "openrouter/google/gemini-3.1-flash-lite-preview"

    @classmethod
    def run(
        cls,
        intake_text: str,
        matrix_json: dict,
        prior_feedback: str = "",
    ):

        def _generate():

            crm_data = crm_lookup.run("Northwind Logistics")

            response = LLMClient.generate(
                agent_name="proposal_agent",
                model=cls.MODEL,
                temperature=0.3,
                messages=[
                    {
                        "role": "system",
                        "content": PROPOSAL_SYSTEM_PROMPT,
                    },
                    {
                        "role": "user",
                        "content": f"""
                        CLIENT INTAKE:
                        {intake_text}

                        ==================================================

                        CLIENT MATRIX:
                        {matrix_json}

                        ==================================================

                        CRM LOOKUP:
                        {crm_data}

                        ==================================================

                        PRIOR FEEDBACK:
                        {prior_feedback}
                        """,
                    },
                ],
            )

            return response["content"]

        return retry_with_backoff(_generate)
