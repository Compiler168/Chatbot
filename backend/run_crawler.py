import requests
from bs4 import BeautifulSoup
import json
import urllib.parse
import os
import time
import io
import traceback
import hashlib
import re

# Try to import pdfplumber. If it fails, we'll gracefully skip PDFs.
try:
    import pdfplumber
    HAS_PDF_SUPPORT = True
except ImportError:
    HAS_PDF_SUPPORT = False
    print("Warning: pdfplumber not installed. PDF extraction will be skipped.")

BASE_URL = 'https://ul.edu.pk'
MAX_PAGES = 300
MAX_DEPTH = 3

visited_urls = set()
rag_chunks = []

def categorize_url(url):
    lower_url = url.lower()
    if 'faculty' in lower_url: return 'faculty'
    elif 'department' in lower_url: return 'department'
    elif 'program' in lower_url or 'degree' in lower_url: return 'program'
    elif 'admission' in lower_url or 'merit' in lower_url or 'fee' in lower_url: return 'admission'
    elif 'scholarship' in lower_url: return 'scholarship'
    elif 'polic' in lower_url or 'rule' in lower_url: return 'policy'
    elif 'about' in lower_url or 'contact' in lower_url: return 'university_profile'
    return 'general'

def chunk_text(text, chunk_size=500, overlap=100):
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size - overlap):
        chunk_words = words[i:i + chunk_size]
        if len(chunk_words) > 30: # minimum size to be useful
            chunks.append(" ".join(chunk_words))
    return chunks

def extract_pdf_text(url):
    if not HAS_PDF_SUPPORT:
        return ""
    try:
        response = requests.get(url, timeout=15)
        if response.status_code == 200:
            with pdfplumber.open(io.BytesIO(response.content)) as pdf:
                text = "\n".join(page.extract_text() or "" for page in pdf.pages)
            return text
    except Exception as e:
        print(f"Error extracting PDF {url}: {e}")
    return ""

def crawl_recursive(url, depth=0):
    if depth > MAX_DEPTH or len(visited_urls) >= MAX_PAGES:
        return
        
    url = urllib.parse.urldefrag(url)[0] # remove fragments
    
    if url in visited_urls:
        return
        
    print(f"Crawling ({len(visited_urls)}/{MAX_PAGES}) [D:{depth}]: {url}")
    visited_urls.add(url)
    
    try:
        response = requests.get(url, timeout=10)
        
        # Check if PDF
        if url.lower().endswith('.pdf') or 'application/pdf' in response.headers.get('Content-Type', ''):
            text = extract_pdf_text(url)
            title = url.split('/')[-1]
            category = categorize_url(url)
        else:
            if response.status_code != 200:
                return
                
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract title
            title = soup.title.string.strip() if soup.title else url
            
            # Remove junk
            for script in soup(["script", "style", "nav", "footer", "header", "aside"]):
                script.decompose()
                
            text = soup.get_text(separator=' ')
            # Clean up whitespace
            text = re.sub(r'\s+', ' ', text).strip()
            category = categorize_url(url)
            
            # Find all links
            for link in soup.find_all('a', href=True):
                href = link['href']
                full_url = urllib.parse.urljoin(url, href)
                # Only crawl same domain
                if full_url.startswith(BASE_URL) and full_url not in visited_urls:
                    crawl_recursive(full_url, depth + 1)
                    
        # Chunk and save text
        if text and len(text) > 100:
            chunks = chunk_text(text)
            for i, chunk in enumerate(chunks):
                chunk_id = hashlib.md5(f"{url}_{i}".encode()).hexdigest()
                rag_chunks.append({
                    "id": chunk_id,
                    "url": url,
                    "title": title,
                    "category": category,
                    "content": chunk
                })
                
    except Exception as e:
        print(f"Failed to crawl {url}: {e}")

if __name__ == "__main__":
    print("Starting deep crawl of ul.edu.pk...")
    
    # Start URLs - key areas to prioritize
    start_urls = [
        BASE_URL,
        f"{BASE_URL}/admissions",
        f"{BASE_URL}/programs",
        f"{BASE_URL}/faculties",
        f"{BASE_URL}/fee-structure",
        f"{BASE_URL}/scholarships",
        f"{BASE_URL}/departments"
    ]
    
    for url in start_urls:
        crawl_recursive(url, depth=0)
        
    print(f"Crawl completed. Visited {len(visited_urls)} pages.")
    print(f"Generated {len(rag_chunks)} semantic chunks.")
    
    # Save to file
    output_path = os.path.join(os.path.dirname(__file__), 'data', 'rag_chunks.json')
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(rag_chunks, f, ensure_ascii=False, indent=2)
        
    # Also overwrite the root file since the user looks at it
    root_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'rag_chunks.json')
    with open(root_path, 'w', encoding='utf-8') as f:
        json.dump(rag_chunks, f, ensure_ascii=False, indent=2)
        
    print(f"Saved new database to {output_path}")
