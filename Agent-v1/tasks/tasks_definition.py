from crewai import Task

def get_search_task(agent, product_title):
    return Task(
        description=f"Search Amazon.sa and Amazon.ae for the most relevant match to: '{product_title}'. Return 1-2 product URLs.",
        expected_output="Best matching product URLs from Amazon.sa and Amazon.ae.",
        agent=agent
    )
