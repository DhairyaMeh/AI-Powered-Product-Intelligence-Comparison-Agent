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

parser_agent = Agent(
	role="Parser Agent",
	goal="Extract structured product attributes like size, unit, packaging, and SKU quantity from product title and description.",
	backstory="Expert in understanding product names and grammage, including parsing sizes like '2x500g', '300 ml', and converting to standard fields.",
	allow_delegation=False,
	llm=llm
)
