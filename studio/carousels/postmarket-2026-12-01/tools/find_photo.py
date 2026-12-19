import json, urllib.parse, urllib.request
for q in ["Reserve Bank of India building", "Reserve Bank of India Mumbai", "Bombay Stock Exchange building Dalal Street"]:
    u = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({
        "action": "query", "generator": "search", "gsrsearch": q + " filetype:bitmap", "gsrnamespace": 6, "gsrlimit": 12,
        "prop": "imageinfo", "iiprop": "url|size", "format": "json"})
    d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "RMBot/1.0"})))
    print("==", q)
    for p in d.get("query", {}).get("pages", {}).values():
        i = p["imageinfo"][0]
        if i["width"] >= 1400:
            print(p["title"], i["width"], i["height"], i["url"])
