import re
import regex as regx
from typing import List, Dict, Tuple
from bs4 import BeautifulSoup

# Compile once
RE_WS_MULTI = re.compile(r"[ \t\u00A0]+")
RE_LINE_WS = re.compile(r"[ \t\f\v]+")
RE_NBSP = re.compile(r"\u00A0")
RE_DASH_HYPHENATION = re.compile(r"(\w)-\n(\w)")  # de-hyphenate line breaks: hyphen at end of line
RE_SOFT_HYPHEN = re.compile(r"\u00AD")
RE_SMART_QUOTES = re.compile(r"[“”]")
RE_SMART_APOS = re.compile(r"[’]")
RE_QUOTES = re.compile(r"[\"“”]")
RE_APOS = re.compile(r"[’']")
RE_BULLET = re.compile(r"^\s*([\-–•\*]|\d+[\.\)])\s+", re.MULTILINE)
RE_URL = re.compile(r"\bhttps?://[^\s]+", re.I)
RE_EMAIL = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{{2,}}\b", re.I)
RE_CITATION_SQ = re.compile(r"\[(?:\d+|[^\]]+)\]")      # [1], [Smith 2020]
RE_CITATION_PAREN = re.compile(r"\((?:[^\)]*\d{{4}}[^\)]*)\)")  # (Smith, 2020) etc.
RE_HEADER_KV = re.compile(r"^(title|author|by|date|published|source)\s*[:\-]\s*(.+)$", re.I|re.M)
RE_SECTION_HEADER = re.compile(r"^\s*(Abstract|Introduction|Background|Methods?|Approach|Results?|Findings|Discussion|Analysis|Conclusion|Summary|References?)\s*[:\.\-]?\s*$", re.I|re.M)
RE_PUNCT = re.compile(r"[^\w\s\.\,\;\:\!\?\-\'\"]+", re.UNICODE)
RE_MULTI_NEWLINES = re.compile(r"\n{3,}")
RE_LIST_ITEM = re.compile(r"^\s*(?:\d+\.|\-|\•|\*)\s+(.*)$", re.M)
RE_HEADING_NUM = re.compile(r"^\s*(\d+(?:\.\d+)*\s+.+)$", re.M)

def strip_html(text: str) -> str:
    if '<' in text and '>' in text:
        soup = BeautifulSoup(text, "html.parser")
        return soup.get_text(separator="\n")
    return text

def normalize(text: str) -> str:
    text = strip_html(text)
    text = RE_SOFT_HYPHEN.sub("", text)
    text = RE_SMART_QUOTES.sub('"', text)
    text = RE_SMART_APOS.sub("'", text)
    # de-hyphenate across line breaks
    text = RE_DASH_HYPHENATION.sub(r"\1\2", text)
    # fix Windows/Mac line endings
    text = text.replace("\r\n","\n").replace("\r","\n")
    # collapse extra whitespace per line
    text = RE_LINE_WS.sub(" ", text)
    # trim trailing spaces
    text = "\n".join([ln.rstrip() for ln in text.split("\n")])
    # collapse many blank lines
    text = RE_MULTI_NEWLINES.sub("\n\n", text)
    return text.strip()

def extract_metadata(text: str) -> Dict[str, str]:
    """Use regex to pull common header metadata and inline markers."""
    md = {}
    for m in RE_HEADER_KV.finditer(text[:2000]):  # only look near top
        key = m.group(1).lower()
        val = m.group(2).strip()
        md[key] = val
    # fallback heuristics
    title_m = re.search(r"^\s*(.+)\n=+\s*$", text, re.M)
    if title_m and "title" not in md:
        md["title"] = title_m.group(1).strip()
    byline_m = re.search(r"^\s*by[:\s]+(.+)$", text, re.I|re.M)
    if byline_m and "author" not in md:
        md["author"] = byline_m.group(1).strip()
    RE_DATE = re.compile(r"(?i)\b(?:published|updated|date)\b[:\s]+([A-Za-z]{3,9}\s+\d{1,2},\s+\d{4}|\d{4}-\d{2}-\d{2})")
    date_m = RE_DATE.search(text)
    if date_m and "date" not in md:
        md["date"] = date_m.group(1)
    return md

def split_sections(text: str) -> List[Tuple[str, str]]:
    """Split by conventional section headers and numbered headings."""
    sections = []
    idx = 0
    last_name = "Preamble"
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        if RE_SECTION_HEADER.match(ln) or RE_HEADING_NUM.match(ln):
            # close previous
            chunk = "\n".join(lines[idx:i]).strip()
            if chunk:
                sections.append((last_name, chunk))
            last_name = ln.strip()
            idx = i+1
    # tail
    tail = "\n".join(lines[idx:]).strip()
    if tail:
        sections.append((last_name, tail))
    return sections

def extract_artifacts(text: str) -> Dict[str, List[str]]:
    """URLs, emails, citations, quotes, list items, headings."""
    return {
        "urls": RE_URL.findall(text),
        "emails": RE_EMAIL.findall(text),
        "citations_square_or_year": RE_CITATION_SQ.findall(text) + RE_CITATION_PAREN.findall(text),
        "bullets": [m.strip() for m in RE_LIST_ITEM.findall(text)],
        "headings": [m.strip() for m in RE_HEADING_NUM.findall(text)],
        "quotes_inline": regx.findall(r"\"([^\"]{10,})\"", text)
    }

def light_punct_clean(text: str) -> str:
    """Keep sentence punctuation but drop stray symbols."""
    return RE_PUNCT.sub(" ", text)

def preprocess(text: str) -> Dict:
    text = normalize(text)
    meta = extract_metadata(text)
    sections = split_sections(text)
    artifacts = extract_artifacts(text)
    cleaned = light_punct_clean(text)
    return {
        "text_normalized": text,
        "text_clean": cleaned,
        "metadata": meta,
        "sections": sections,
        "artifacts": artifacts
    }
