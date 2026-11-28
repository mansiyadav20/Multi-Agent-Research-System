from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from tools import get_web_info,web_scrapper
load_dotenv()

#Model
llm=ChatGroq(model="openai/gpt-oss-120b",temperature=0.7,max_tokens=2000)

#agents
def build_search_agent():
    return create_agent(
        model=llm,
        tools=[get_web_info]
        )

def build_reader_agent():
    return create_agent(
        model=llm,
        tools=[web_scrapper]
        )



prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert research writer. Write clear, structured and insightful reports."),
    ("human", """Write a detailed research report on the topic below.

Topic: {topic}

Research Gathered:
{research}

Structure the report as:
- Introduction
- Key Findings (minimum 3 well-explained points)
- Conclusion
- Sources (list all URLs found in the research)

Be detailed, factual and professional."""),
])

#chain1 
chain= prompt | llm | StrOutputParser()

#rating chain

rating_prompt = ChatPromptTemplate.from_messages([
     ("system", "You are a sharp and constructive research critic. Be honest and specific."),
    ("human", """Review the research report below and evaluate it strictly.

Report:
{report}

Respond in this exact format:

Score: X/10

Strengths:
- ...
- ...

Areas to Improve:
- ...
- ...

One line verdict:
..."""),
])


chain2 = rating_prompt | llm | StrOutputParser()