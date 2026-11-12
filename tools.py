from dotenv import load_dotenv
load_dotenv()
from langchain.tools import tool
import requests
from bs4 import BeautifulSoup #tool for webscraping
from tavily import TavilyClient
import os
from rich import print

tavily=TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

#TOOL 1 (get urls and snippets from the web)
@tool
def get_web_info(query:str)->str:
    """ search the web for recent and reliable information on a given topic and return titles,URLs  ans snippets """  #docstring
    tavily_response=tavily.search(query=query,max_results=5)


    output=[]
    for result in tavily_response["results"]:
        output.append (
        f"Title:{result["title"]}\n"
        f"URL:{result["url"]}\n"
        f"Snippet:{result["content"][:300]}"
        )

    return "\n-----------\n".join(output)

print(get_web_info.invoke({"query":"what to do to get job in AI"}))


#TOOL 2(webscraping)

@tool
def web_scrapper(url:str)->str:
    """scrape the web page and return the text content for deeper analysis""" #doctsring
    try:
        response=requests.get(url,timeout=10,headers={"User-Agent":"Mozilla/5.0"})
        soup=BeautifulSoup(response.content,"html.parser")
        for tag in soup(["script","style","nav","footer"]):
            tag.decompose()
            return soup.get_text(separator="",strip=True)[:3000]

    except Exception as e:
        return f"Error occurred while scraping the web page: {str(e)}"


print(web_scrapper.invoke({"url":"https://business.purdue.edu/graduate-programs/blog/posts/4-tips-on-how-to-get-a-job-in-ai.php"}))



