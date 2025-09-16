
import re
from bs4 import BeautifulSoup

def clean_text(raw_text):
    """
    Cleans raw text or HTML content by extracting visible text and removing noise.
    """
    text = raw_text
    # If it's HTML, extract visible text using BeautifulSoup
    if "<html" in raw_text.lower():
        soup = BeautifulSoup(raw_text, "html.parser")
        text = soup.get_text(separator=" ", strip=True)

    # Replace multiple spaces, newlines, and tabs with a single space
    text = re.sub(r'\s+', ' ', text)

    # Return the text with leading/trailing whitespace removed
    return text.strip()

