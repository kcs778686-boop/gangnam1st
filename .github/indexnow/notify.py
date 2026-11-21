"""Notify IndexNow of production pages added or edited since the last accepted batch."""
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time
from html.parser import HTMLParser
from urllib.parse import quote, urljoin, urlsplit, urlunsplit
from urllib.robotparser import RobotFileParser
from xml.etree import ElementTree as ET

config = json.loads(Path(os.environ.get("INDEXNOW_CONFIG", ".github/indexnow/site.json")).read_text())
host = config["host"]
origin = "https://" + host
state_file = Path(os.environ.get("INDEXNOW_STATE", ".indexnow-state.json"))
agent = "SiteIndexUpdate/1.0"

def address(url):
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.netloc != host or parts.query or parts.fragment:
        return None
    return urlunsplit(("https", host, quote(parts.path or "/", safe="/%:@!$&'()*+,;=-._~"), "", ""))

def get(url):
    with tempfile.TemporaryDirectory() as folder:
        data, headers = Path(folder)/"body", Path(folder)/"headers"
        p = subprocess.run(["curl", "-sS", "--compressed", "--retry", "1", "--max-time", "30", "-A", agent, "-D", str(headers), "-o", str(data), "-w", "%{http_code}", url], capture_output=True, check=True)
        return int(p.stdout), data.read_bytes(), headers.read_text(errors="replace")

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts, self.links, self.rules = [], set(), []
        self.skip, self.canonical = "", ""
    def handle_starttag(self, tag, pairs):
        a = dict(pairs)
        if tag in ("style", "script") and not (tag == "script" and a.get("type") == "application/ld+json"):
            self.skip = tag
        if tag == "meta":
            name = (a.get("name") or a.get("property") or "").lower()
            value = a.get("content") or ""
            if name in ("robots", "bingbot"): self.rules.append(value)
            if name in ("description","robots","og:title","og:description","og:image"): self.parts.append((name,value))
        if tag == "link" and "canonical" in (a.get("rel") or "").lower().split(): self.canonical = a.get("href") or ""
        if tag == "a" and a.get("href"):
            self.links.add(a["href"])
            self.parts.append(("href",a["href"]))
        if tag in ("img","source"): self.parts.append((tag,a.get("src",""),a.get("srcset",""),a.get("alt","")))
    def handle_endtag(self, tag):
        if self.skip == tag: self.skip = ""
    def handle_data(self, data):
        normalized = " ".join(data.split())
        if normalized and not self.skip: self.parts.append(normalized)

def inspect(url):
    status, body, headers = get(url)
    if status in (301,302,303,307,308,404,410): return None, set()
    if status != 200: raise ValueError(f"{status} {url}")
    if not re.search(r"(?im)^content-type:\s*(?:text/html|application/xhtml\+xml)",headers): return None,set()
    page = Page()
    page.feed(body.decode("utf-8",errors="replace"))
    links = {address(urljoin(url, link)) for link in page.links if not link.startswith(("#","?"))}
    links = {x for x in links if x and not re.search(r"\.[a-z0-9]{1,8}$",urlsplit(x).path,re.I) or x and urlsplit(x).path.endswith(".html")}
    flags = ",".join(page.rules + re.findall(r"(?im)^x-robots-tag:\s*([^\r\n]*)",headers))
    if re.search(r"\b(?:noindex|none)\b",flags,re.I) or (page.canonical and address(urljoin(url,page.canonical)) != url):
        return None, links
    return hashlib.sha256(json.dumps(page.parts,ensure_ascii=False).encode()).hexdigest(),links

def sitemap(url, seen):
    if url in seen: return set()
    seen.add(url)
    status, body, _ = get(url)
    if status != 200: raise RuntimeError(f"sitemap {status}: {url}")
    root = ET.fromstring(body)
    kind = root.tag.rsplit("}",1)[-1]
    if kind not in ("sitemapindex","urlset"): raise ValueError(f"Invalid sitemap {url}")
    group = "sitemap" if kind == "sitemapindex" else "url"
    found = set()
    for item in root.findall("{*}"+group+"/{*}loc"):
        link = address((item.text or "").strip())
        if link:
            if kind == "sitemapindex": found.update(sitemap(link,seen))
            else: found.add(link)
    return found

def main():
    key = config["key"]
    keyurl = origin + "/" + key + ".txt"
    if not os.environ.get("INDEXNOW_SCAN_ONLY"):
        for attempt in range(5):
            status,body,_ = get(keyurl)
            if status == 200 and body.strip() == key.encode(): break
            if attempt == 4: raise ValueError(f"Verification file unavailable, HTTP {status}")
            time.sleep(30)
    robots = RobotFileParser()
    status,body,_ = get(origin+"/robots.txt")
    if status not in (200,404,410): raise ValueError(f"robots.txt HTTP {status}")
    robots.parse(body.decode(errors="replace").splitlines() if status==200 else [])
    crawl = not config.get("sitemap")
    pending = {origin+"/"} if crawl else sitemap(origin+config["sitemap"],set())
    if not pending: raise RuntimeError("No URLs discovered")
    observed, seen = {},set()
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        while pending:
            batch = sorted(u for u in pending-seen if robots.can_fetch("*",u))
            pending.clear()
            seen.update(batch)
            for url,(digest,links) in zip(batch,pool.map(inspect,batch)):
                if digest: observed[url] = digest
                if crawl: pending.update(links-seen)
    if not observed: raise ValueError("No indexable pages found")
    if os.environ.get("INDEXNOW_SCAN_ONLY"):
        state_file.write_text(json.dumps(observed,sort_keys=True)+"\n")
        print(f"{host} {len(observed)} eligible URLs"); return
    if state_file.exists(): previous = json.loads(state_file.read_text())
    else: previous = {}
    seed = set(config.get("previously_submitted",[])) if not state_file.exists() else set()
    changed = sorted(u for u,v in observed.items() if previous.get(u)!=v and u not in seed)
    if changed:
        payload = json.dumps(dict(host=host,key=key,keyLocation=keyurl,urlList=changed)).encode()
        result = subprocess.run(["curl","-sS","--max-time","60","-H","Content-Type: application/json; charset=utf-8","--data-binary","@-","-w","\n%{http_code}","https://api.indexnow.org/indexnow"],input=payload,capture_output=True,check=True)
        body,_,code = result.stdout.strip().rpartition(b"\n") if b"\n" in result.stdout.strip() else (b"",b"",result.stdout.strip())
        if code not in (b"200",b"202"): raise RuntimeError(f"IndexNow {code.decode()}: {body[:300]!r}")
        print(f"{host} accepted {len(changed)} URLs (HTTP {code.decode()})",flush=True)
    else: print(f"{host} checked {len(observed)} URLs; no submission",flush=True)
    state_file.write_text(json.dumps(observed,sort_keys=True)+"\n")

if __name__=="__main__": main()
