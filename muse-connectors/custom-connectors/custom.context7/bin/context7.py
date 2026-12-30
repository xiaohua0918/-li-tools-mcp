#!/usr/bin/env python3
"""Context7 docs lookup via public API (no key, rate-limited)."""
import sys, urllib.request, urllib.parse, json
def search(q):
    url="https://context7.com/api/v1/search?query="+urllib.parse.quote(q)
    req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"})
    d=json.load(urllib.request.urlopen(req,timeout=30))
    for r in d.get("results",[])[:5]:
        print(r.get("id"),"|",r.get("title"),"|",r.get("description","")[:80])
def docs(lib,tokens=5000,topic=""):
    url=f"https://context7.com/api/v1{lib}?type=txt&tokens={tokens}"
    if topic: url+="&topic="+urllib.parse.quote(topic)
    req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"})
    print(urllib.request.urlopen(req,timeout=60).read().decode()[:12000])
if __name__=="__main__":
    if sys.argv[1]=="search": search(" ".join(sys.argv[2:]))
    elif sys.argv[1]=="docs": docs(sys.argv[2],topic=" ".join(sys.argv[3:]))
