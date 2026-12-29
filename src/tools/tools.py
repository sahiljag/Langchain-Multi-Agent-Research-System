from langchain.tools import tool
import requests
from dotenv import load_dotenv
import os
from tavily import TavilyClient
from bs4 import BeautifulSoup
from readability import Document
import trafilatura
import re

load_dotenv()

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


@tool
def web_search(query:str)->str:
    """search the web for recent and rliable given topic"""
    results = tavily.search(query=query,max_results=5)

    out = []

    for r in results['results']:
        out.append(f"Title : {r['title']}\nURL : {r['url']}\nSnippet : {r['content'][:300]}\n")

    return "\n----\n".join(out)



import requests
from bs4 import BeautifulSoup

@tool
def web_scraping(url: str) -> str:
    """
    Scrape a webpage using its URL and return
    the title and readable text content.
    """

    try:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (compatible; ResearchBot/1.0)"
            )
        }

        response = requests.get(
            url,
            headers=headers,
            timeout=10
        )

        response.raise_for_status()

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        # Remove unnecessary elements
        for tag in soup([
            "script",
            "style",
            "nav",
            "footer",
            "header"
        ]):
            tag.decompose()

        # Extract title
        title = (
            soup.title.get_text(strip=True)
            if soup.title
            else "No title found"
        )

        # Extract readable text
        text = soup.get_text(
            separator=" ",
            strip=True
        )

        # Limit content to avoid excessive LLM tokens
        text = text[:8000]

        return (
            # f"Title: {title}\n"
            # f"URL: {url}\n"
            f"Content: {text}"
        )

    except requests.exceptions.Timeout:
        return "Error: The website took too long to respond."

    except requests.exceptions.ConnectionError:
        return "Error: Unable to connect to the website."

    except requests.exceptions.HTTPError as e:
        return f"HTTP Error: {e}"

    except requests.exceptions.InvalidURL:
        return "Error: The provided URL is invalid."

    except requests.exceptions.RequestException as e:
        return f"Request failed: {e}"

    except Exception as e:
        return f"An unexpected error occurred: {e}"