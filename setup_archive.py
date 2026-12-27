"""Download three public GGUF files and verify publisher LFS SHA-256."""
import hashlib, json, os, pathlib, shutil, sys, time, urllib.request, urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent
MODELS = [
("tensorblock/Qwen2.5-32B-Instruct-abliterated-GGUF", "Qwen2.5-32B-Instruct-abliterated-Q4_K_M.gguf"),
("stokemctoke/Qwen2.5-14B-Instruct-abliterated-GGUF", "Qwen2.5-14B-Instruct-abliterated-Q4_K_M.gguf"),
("tensorblock/Qwen2.5-7B-Instruct-abliterated-v2-GGUF", "Qwen2.5-7B-Instruct-abliterated-v2-Q4_K_M.gguf"),
]
API = "https://huggingface.co/api/models/"
BASE = "https://huggingface.co/"
def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent":"portable-ai-archive/1.0"}), timeout=60)
def metadata(repo, name):
    with get(API+repo) as r: revision=json.load(r)["sha"]
    with get(API+repo+"/tree/"+revision) as r: entries=json.load(r)
    entry=next(x for x in entries if x["path"]==name)
    return revision, entry["size"], entry["lfs"]["oid"]
def digest(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for b in iter(lambda:f.read(4*1024*1024),b""): h.update(b)
    return h.hexdigest()
def download(repo,name,revision,size,sha):
    dest=ROOT/"models"/name
    part=dest.with_suffix(".gguf.part")
    if dest.exists() and dest.stat().st_size==size and digest(dest)==sha:
        print("Already verified:",name); return dest
    if dest.exists(): raise RuntimeError("Existing file failed verification; move it aside: "+str(dest))
    offset=part.stat().st_size if part.exists() else 0
    if offset>=size:
        if offset==size and digest(part)==sha:
            os.replace(part,dest); return dest
        part.unlink(); offset=0
    url=BASE+repo+"/resolve/"+revision+"/"+urllib.parse.quote(name)
    headers={"User-Agent":"portable-ai-archive/1.0"}
    if offset: headers["Range"]="bytes=%d-"%offset
    with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=120) as r:
        if offset and (r.status!=206 or not r.headers.get("Content-Range","").startswith("bytes %d-"%offset)):
            raise RuntimeError("Server did not honor resume request; partial file retained.")
        with open(part,"ab") as f:
            while True:
                block=r.read(4*1024*1024)
                if not block: break
                f.write(block); offset+=len(block)
                print("\r%s: %.1f%%"%(name,100*offset/size),end="",flush=True)
    print()
    if part.stat().st_size!=size or digest(part)!=sha:
        raise RuntimeError("Size or SHA-256 mismatch; partial file retained: "+str(part))
    os.replace(part,dest)
    return dest
def main():
    (ROOT/"models").mkdir(exist_ok=True)
    (ROOT/"docs").mkdir(exist_ok=True)
    specs=[(repo,name,*metadata(repo,name)) for repo,name in MODELS]
    total=sum(s[3] for s in specs)
    # Space for remaining downloads plus 5 GB, accounting for already downloaded files.
    needed=5_000_000_000
    for repo,name,rev,size,sha in specs:
        dest=ROOT/"models"/name
        part=dest.with_suffix(".gguf.part")
        if not dest.exists(): needed+=max(0,size-(part.stat().st_size if part.exists() else 0))
    free=shutil.disk_usage(ROOT).free
    print("Model total: %.2f GB; free: %.2f GB; required including reserve: %.2f GB"%(total/1e9,free/1e9,needed/1e9))
    if free<needed: raise RuntimeError("Not enough free space. Use an SD card with more capacity.")
    manifest=[]
    for repo,name,rev,size,sha in specs:
        print("Downloading",name)
        download(repo,name,rev,size,sha)
        manifest.append(dict(repository=repo,revision=rev,filename=name,bytes=size,sha256=sha,model_card=BASE+repo))
        with get(BASE+repo+"/resolve/"+rev+"/README.md") as r:
            (ROOT/"docs"/(name+".md")).write_bytes(r.read())
        (ROOT/"manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    print("Done. All model weights verified. Open README.md for offline use.")
if __name__=="__main__":
    try: main()
    except Exception as e:
        print("Setup failed:",e,"\nRun again to retry.")
        sys.exit(1)
