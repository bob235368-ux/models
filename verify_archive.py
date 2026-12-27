import hashlib, pathlib, argparse
p=argparse.ArgumentParser(); p.add_argument("files",nargs="*"); p.add_argument("--check",action="store_true"); a=p.parse_args()
base=pathlib.Path(__file__).resolve().parent
checks=base/"checksums"; checks.mkdir(exist_ok=True)
def digest(f):
 h=hashlib.sha256()
 with f.open("rb") as stream:
  for chunk in iter(lambda:stream.read(1024*1024),b""): h.update(chunk)
 return h.hexdigest()
if a.check:
 failed=False
 for record in checks.glob("*.sha256"):
  expected=record.read_text().split()[0]; target=base/"models"/record.stem
  if not target.is_file(): print("MISSING",target); failed=True; continue
  ok=digest(target)==expected; print("OK" if ok else "MISMATCH",target); failed |= not ok
 raise SystemExit(int(failed))
else:
 for name in a.files:
  f=pathlib.Path(name).resolve()
  try: rel=f.relative_to(base/"models")
  except ValueError: raise SystemExit("Files must be inside models/")
  if len(rel.parts)!=1: raise SystemExit("Place model files directly inside models/")
  value=digest(f); (checks/(f.name+".sha256")).write_text(value+"  "+f.name+"\n")
  print(value,f.name)
