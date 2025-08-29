# agents/search_agent.py

from crewai_tools import WebSearchTool
from crewai import Agent

search_agent = Agent(
    role="Product URL Search Agent",
    goal="Find the best product URL from AnaNinja and Noon",
    tools=[WebSearchTool()],
    backstory="Expert in finding e-commerce products on Ninja and Noon websites."
)
