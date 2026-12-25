#!/usr/bin/env python3
"""Copy completed fixture rows to the other GIM pages without inventing results."""
import json, re
from pathlib import Path

def rows(text):
    for line in text.splitlines():
        try:
            row=json.loads(line.strip().rstrip(","))
            if isinstance(row,list) and len(row)>=5 and isinstance(row[2],int) and re.fullmatch(r"\d{4}-\d{2}-\d{2}",str(row[0])):
                yield row
        except (ValueError,TypeError):
            continue

def key(row):
    return (row[0],row[2],re.sub(r"[^\w]+","",re.sub(r"\d+\s*[-–:]\s*\d+","",row[3]).casefold()))

def main():
    source=list(rows(Path("index.html").read_text(encoding="utf-8")))
    completed=[r for r in source if re.search(r"\d+\s*[-–:]\s*\d+",r[3]) and "galatasaray" in r[3].casefold()]
    for name in ("arsiv.html","haftalik.html","haftalar.html"):
        path=Path(name)
        text=path.read_text(encoding="utf-8")
        existing={key(r) for r in rows(text)}
        additions=[]
        for row in completed:
            if key(row) not in existing:
                additions.append(json.dumps(row,ensure_ascii=False))
                existing.add(key(row))
        if additions and "const games=[" in text:
            text=text.replace("const games=[","const games=[\n"+",\n".join(additions)+",",1)
            path.write_text(text,encoding="utf-8")
            print(name, "added",len(additions))
if __name__=="__main__":
    main()
