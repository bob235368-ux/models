import argparse, pathlib, shutil, urllib.request
p=argparse.ArgumentParser(description="Download one public HTTPS model file")
p.add_argument("url"); p.add_argument("name"); p.add_argument("--reserve-gb",type=float,default=10); a=p.parse_args()
if not a.url.startswith("https://"): p.error("HTTPS required")
if pathlib.Path(a.name).name!=a.name or not a.name.endswith(".gguf"): p.error("Use a plain .gguf filename")
if a.reserve_gb<0: p.error("Reserve must be nonnegative")
base=pathlib.Path(__file__).resolve().parent; dest=base/"models"/a.name; temp=dest.with_suffix(".part")
dest.parent.mkdir(exist_ok=True)
if dest.exists() or temp.exists(): p.error("Destination or partial file exists; move it aside before retrying")
req=urllib.request.Request(a.url,headers={"User-Agent":"AIArchiveKit/1.0"})
with urllib.request.urlopen(req) as r:
 size=r.headers.get("Content-Length")
 if not size: p.error("Server did not provide file size; download manually")
 if shutil.disk_usage(base).free-int(size)<a.reserve_gb*10**9: p.error("Not enough space with requested reserve")
 with temp.open("xb") as out:
  while True:
   chunk=r.read(1024*1024)
   if not chunk: break
   out.write(chunk)
if temp.stat().st_size!=int(size): p.error("Incomplete download; partial file retained")
temp.rename(dest)
print("Downloaded",dest,"Verify against a trusted checksum.")
