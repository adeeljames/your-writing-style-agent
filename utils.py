import requests
from bs4 import BeautifulSoup
import re
from pypdf import PdfReader
import io
import cloudscraper
from fpdf import FPDF

def scrape_url(url: str) -> str:
    """Scrapes text content from a URL using cloudscraper to bypass anti-bot protections."""
    try:
        scraper = cloudscraper.create_scraper(
            browser={
                'browser': 'chrome',
                'platform': 'windows',
                'desktop': True
            }
        )
        response = scraper.get(url, timeout=20)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Remove script and style elements
        for element in soup(["script", "style", "nav", "footer", "header", "aside"]):
            element.extract()
            
        # specifically for Forbes and similar sites, try to get main content
        content = soup.find('article') or soup.find('main') or soup
        text = content.get_text()
        
        # Break into lines and remove leading and trailing whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)
        
        return text
    except Exception as e:
        return f"Error scraping {url}: {str(e)}"

def extract_text_from_pdf(pdf_file) -> str:
    """Extracts text from an uploaded PDF file."""
    try:
        reader = PdfReader(pdf_file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    except Exception as e:
        return f"Error reading PDF: {str(e)}"

def create_pdf(text: str) -> bytes:
    """Generates a PDF from the provided text."""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    
    # Use a basic font
    pdf.set_font("helvetica", size=12)
    
    # Clean up text for Latin-1 compatibility
    text = text.encode('latin-1', 'replace').decode('latin-1')
    
    pdf.multi_cell(0, 10, text)
    return pdf.output()

def clean_text(text: str) -> str:
    """Cleans the extracted text."""
    # Remove multiple newlines
    text = re.sub(r'\n+', '\n', text)
    # Remove redundant spaces
    text = re.sub(r' +', ' ', text)
    return text.strip()
