"""Search Wikimedia Commons for files; print width height url. Usage: commons_search.py "query" [limit]"""
import json, sys, urllib.parse, urllib.request

q = sys.argv[1]
n = sys.argv[2] if len(sys.argv) > 2 else "15"
params = {"action": "query", "generator": "search", "gsrsearch": q, "gsrnamespace": "6", "gsrlimit": n,
          "prop": "imageinfo", "iiprop": "url|size", "format": "json"}
url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
req = urllib.request.Request(url, headers={"User-Agent": "studio-poster/1.0"})
d = json.load(urllib.request.urlopen(req, timeout=30))
for p in d.get("query", {}).get("pages", {}).values():
    ii = p["imageinfo"][0]
    print(ii["width"], ii["height"], ii["url"])
