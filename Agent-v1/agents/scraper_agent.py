from crewai import Agent
from langchain_groq import ChatGroq
import os
from dotenv import load_dotenv
load_dotenv()

llm = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model="groq/gemma2-9b-it",  # ✅ Prefix with provider name
    temperature=0.7
)

scraper_agent = Agent(
	role="Scraper Agent",
	goal="Extract structured product details from Amazon.sa and Amazon.ae product URLs.",
	backstory="Expert at scraping web pages for product information using browser automation.",
	allow_delegation=False,
	llm=llm
)
