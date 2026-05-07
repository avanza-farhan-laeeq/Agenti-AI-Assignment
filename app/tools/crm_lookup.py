from crewai.tools import tool


@tool("crm_lookup")
def crm_lookup(company_name: str) -> str:
    """
    Lookup prior consulting engagements
    similar to the current client.
    """

    mock_data = {
        "client": company_name,
        "similar_engagements": [
            {
                "name": "Cascade Freight",
                "outcome": (
                    "Reduced dispatch processing time "
                    "by 28 percent in 5 months."
                ),
            }
        ],
    }

    return str(mock_data)