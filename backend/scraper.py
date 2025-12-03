import requests
from bs4 import BeautifulSoup
from typing import Optional, List, Dict, Tuple


def fetch_html(url: str) -> Optional[str]:
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        return response.text
    except Exception as e:
        raise Exception(f"Failed to fetch URL: {str(e)}")


def parse_html(html: str) -> Tuple[str, List[Dict[str, str]]]:
    soup = BeautifulSoup(html, 'html.parser')
    
    for script in soup(["script", "style", "meta", "link", "noscript"]):
        script.decompose()
    
    for comment in soup.find_all(string=lambda text: isinstance(text, str) and text.strip().startswith('<!--')):
        comment.extract()
    
    text = soup.get_text(separator=' ', strip=True)
    
    lines = (line.strip() for line in text.splitlines())
    chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
    text = ' '.join(chunk for chunk in chunks if chunk)
    
    # Extract HTML elements with content for chunking
    html_chunks = []
    for element in soup.find_all(['div', 'section', 'article', 'p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
        element_text = element.get_text(strip=True)
        if element_text and len(element_text) > 20:  # Only meaningful content
            html_chunks.append({
                'text': element_text,
                'html': str(element),
                'tag': element.name
            })
    
    return text, html_chunks

