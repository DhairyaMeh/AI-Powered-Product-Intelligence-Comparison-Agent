# tasks/tasks_definition.py

from crewai import Task

def get_search_task(agent, sku, description):
    return Task(
        description=(
            f"Search for the product URL for the following SKU and description:\n\n"
            f"SKU: {sku}\nDescription: {description}\n\n"
            f"Make sure to provide only direct product page URLs. "
            f"Search using:\n"
            f"- site:ananinja.com/sa/en\n"
            f"- site:noon.com/uae-en"
        ),
        agent=agent,
        expected_output="A list of product page URLs (one per site if available)."
    )
