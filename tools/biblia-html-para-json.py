#!/usr/bin/env python3
"""Converte a Bíblia no formato HTML do eBible.org (ex.: porbr2018_html.zip, Bíblia Livre)
para os arquivos do Esboço de Ministração: biblia/<id>/<LIVRO>.json e index.json.
Remove notas de rodapé, referências cruzadas, títulos de seção e títulos de salmos,
mantendo apenas o texto de cada versículo.

Uso:  python3 tools/biblia-html-para-json.py porbr2018_html.zip biblia/blivre
"""
import sys, os, re, json, zipfile, html

ORDER = ['GEN','EXO','LEV','NUM','DEU','JOS','JDG','RUT','1SA','2SA','1KI','2KI','1CH','2CH','EZR','NEH','EST','JOB','PSA','PRO','ECC','SNG','ISA','JER','LAM','EZK','DAN','HOS','JOL','AMO','OBA','JON','MIC','NAM','HAB','ZEP','HAG','ZEC','MAL',
         'MAT','MRK','LUK','JHN','ACT','ROM','1CO','2CO','GAL','EPH','PHP','COL','1TH','2TH','1TI','2TI','TIT','PHM','HEB','JAS','1PE','2PE','1JN','2JN','3JN','JUD','REV']

def files(src):
    if src.lower().endswith('.zip'):
        z = zipfile.ZipFile(src)
        for n in z.namelist():
            yield os.path.basename(n), z.read(n).decode('utf-8', 'replace')
    else:
        for n in os.listdir(src):
            yield n, open(os.path.join(src, n), encoding='utf-8', errors='replace').read()

def verses_of(page):
    i = page.find('<div class="main">')
    if i < 0: return {}
    j = page.find("<ul class='tnav'>", i + 10)
    body = page[i:j if j > 0 else len(page)]
    body = re.sub(r'<a [^>]*class="notemark"[^>]*>.*?</a>', ' ', body, flags=re.S)              # notas
    body = re.sub(r"<span class=['\"]rq['\"]>.*?</span>", ' ', body, flags=re.S)                  # referências cruzadas
    body = re.sub(r"<div class=['\"](?:mt\d?|chapterlabel|d|s\d?|ms\d?|r|toc\d?)['\"][^>]*>.*?</div>", ' ', body, flags=re.S)  # títulos
    parts = re.split(r'<span class="verse" id="V(\d+)">.*?</span>', body, flags=re.S)
    out = {}
    for k in range(1, len(parts) - 1, 2):
        v = int(parts[k]); t = re.sub(r'<[^>]+>', ' ', parts[k + 1])
        t = html.unescape(t).replace(' ', ' ')
        t = re.sub(r'\s+', ' ', t).strip()
        t = re.sub(r'\s+([,.;:!?”’)])', r'\1', t)
        if t: out[v] = (out.get(v, '') + ' ' + t).strip()
    return out

def main(src, out):
    books = {}
    for name, page in files(src):
        m = re.match(r'^([1-3A-Z][A-Z0-9]{2})(\d+)\.htm$', name)
        if not m or m.group(1) not in ORDER: continue
        ch = int(m.group(2))
        if ch < 1: continue
        books.setdefault(m.group(1), {})[ch] = verses_of(page)
    os.makedirs(out, exist_ok=True)
    index = []
    for b in ORDER:
        if b not in books: print('faltando:', b); continue
        chs = books[b]; n = max(chs); c = []
        for ch in range(1, n + 1):
            vs = chs.get(ch, {}); last = max(vs) if vs else 0
            c.append([vs.get(v, '') for v in range(1, last + 1)])
        json.dump({'b': b, 'c': c}, open(os.path.join(out, b + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        index.append({'b': b, 'ch': n, 'v': sum(len(x) for x in c)})
    json.dump(index, open(os.path.join(out, 'index.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print(f'{len(index)} livros, {sum(i["v"] for i in index)} versículos -> {out}')

if __name__ == '__main__':
    if len(sys.argv) != 3: print(__doc__); sys.exit(1)
    main(sys.argv[1], sys.argv[2])
