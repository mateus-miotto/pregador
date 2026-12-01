#!/usr/bin/env python3
"""Converte uma Bíblia no formato HTML do eBible.org (ex.: porbr2018_html.zip) para os arquivos
usados pelo Esboço de Ministração: biblia/<id>/<LIVRO>.json e index.json.

Mantém só o texto dos versículos: remove títulos, notas de rodapé e referências cruzadas.
Uso:  python3 tools/biblia-ebible-html-para-json.py porbr2018_html.zip biblia/blivre
"""
import sys, os, re, json, zipfile, html

BOOKS = "GEN EXO LEV NUM DEU JOS JDG RUT 1SA 2SA 1KI 2KI 1CH 2CH EZR NEH EST JOB PSA PRO ECC SNG ISA JER LAM EZK DAN HOS JOL AMO OBA JON MIC NAM HAB ZEP HAG ZEC MAL MAT MRK LUK JHN ACT ROM 1CO 2CO GAL EPH PHP COL 1TH 2TH 1TI 2TI TIT PHM HEB JAS 1PE 2PE 1JN 2JN 3JN JUD REV".split()

def chapter_verses(doc):
    i = doc.find("class=\"main\""); i = doc.find(">", i) + 1
    j = min([k for k in (doc.find("<ul class='tnav'", i), doc.find('<div class="footnote"', i)) if k > 0] or [len(doc)])
    m = doc[i:j]
    m = re.sub(r'<a href="#FN\d+" class="notemark">.*?</span></a>', '', m, flags=re.S)       # notas
    m = re.sub(r"<span class='rq'>.*?</span>", '', m, flags=re.S)                             # referências cruzadas
    m = re.sub(r"<div class='(?:mt|d|s|s1|s2|ms|mr|r|chapterlabel|cl)'[^>]*>.*?</div>", ' ', m, flags=re.S)  # títulos
    parts = re.split(r'<span class="verse" id="V(\d+)(?:-(\d+))?">.*?</span>', m, flags=re.S)
    out = {}
    for k in range(1, len(parts), 3):
        a = int(parts[k]); b = int(parts[k + 1]) if parts[k + 1] else a
        t = re.sub(r'<[^>]+>', ' ', parts[k + 2])
        t = html.unescape(t).replace('\xa0', ' ')
        t = re.sub(r'\s+', ' ', t).strip()
        t = re.sub(r'\s+([,.;:!?”’)])', r'\1', t)
        out[a] = t
        for v in range(a + 1, b + 1): out[v] = ''   # versículos combinados: texto fica no primeiro
    return out

def main(src, outdir):
    z = zipfile.ZipFile(src); names = set(z.namelist())
    os.makedirs(outdir, exist_ok=True); index = []; total = 0
    for b in BOOKS:
        chs = sorted(int(n[len(b):-4]) for n in names if re.fullmatch(re.escape(b) + r'\d{2,3}\.htm', n) and int(n[len(b):-4]) > 0)
        c = []
        for ch in chs:
            name = next(n for n in (f'{b}{ch:02d}.htm', f'{b}{ch:03d}.htm') if n in names)
            vs = chapter_verses(z.read(name).decode('utf-8-sig'))
            last = max(vs) if vs else 0
            c.append([vs.get(v, '') for v in range(1, last + 1)])
        json.dump({'b': b, 'c': c}, open(os.path.join(outdir, b + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        n = sum(len(x) for x in c); total += n; index.append({'b': b, 'ch': len(c), 'v': n})
    json.dump(index, open(os.path.join(outdir, 'index.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print(f'{len(index)} livros, {total} versículos -> {outdir}')
    return index

if __name__ == '__main__':
    if len(sys.argv) != 3: print(__doc__); sys.exit(1)
    main(sys.argv[1], sys.argv[2])
