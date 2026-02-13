import requests
from bs4 import BeautifulSoup
import re

def scrape_url(url: str) -> str:
    """Scrapes text content from a URL."""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.extract()
            
        text = soup.get_text()
        
        # Break into lines and remove leading and trailing whitespace
        lines = (line.strip() for line in text.splitlines())
        # Break multi-headlines into a line each
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        # Drop blank lines
        text = '\n'.join(chunk for chunk in chunks if chunk)
        
        return text
    except Exception as e:
        return f"Error scraping {url}: {str(e)}"

def clean_text(text: str) -> str:
    """Cleans the extracted text."""
    # Remove multiple newlines
    text = re.sub(r'\n+', '\n', text)
    # Remove redundant spaces
    text = re.sub(r' +', ' ', text)
    return text.strip()
