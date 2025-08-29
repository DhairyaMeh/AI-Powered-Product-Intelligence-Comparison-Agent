from crewai import Agent
from langchain_groq import ChatGroq
import os
from dotenv import load_dotenv

load_dotenv()

# Solution 1: Use the correct model name format for LiteLLM
llm = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model="groq/gemma2-9b-it",  # ✅ Prefix with provider name
    temperature=0.7
)

# Alternative Solution 2: Use LiteLLM directly
# from litellm import completion
# import litellm
# 
# def create_litellm_llm():
#     def llm_call(messages, **kwargs):
#         return litellm.completion(
#             model="groq/gemma2-9b-it",
#             messages=messages,
#             api_key=os.getenv("GROQ_API_KEY"),
#             **kwargs
#         )
#     return llm_call

# Alternative Solution 3: Use CrewAI's built-in LLM configuration
# from crewai import LLM
# 
# llm = LLM(
#     model="groq/gemma2-9b-it",
#     api_key=os.getenv("GROQ_API_KEY")
# )

search_agent = Agent(
    role="Search Agent",
    goal="Find the most accurate product page links for a given product title from Amazon.sa and Amazon.ae.",
    backstory="Expert in ecommerce product search and understanding product title variations across platforms.",
    allow_delegation=False,
    llm=llm
)

# If you're still having issues, you can also try these alternative model names:
# "groq/llama3-8b-8192"
# "groq/llama3-70b-8192"
# "groq/mixtral-8x7b-32768"