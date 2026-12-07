"""Convert the Word book into tools/book.original.js (run with: python3 -I tools/convert.py in.docx tools/book.original.js)."""
import sys, re, json
import docx
from docx.table import Table
from docx.text.paragraph import Paragraph

HANGUL = re.compile(r'[가-힣]')
LATIN = re.compile(r'[A-Za-z]')

def iter_blocks(d):
    body = d.element.body
    for ch in body.iterchildren():
        tag = ch.tag.split('}')[1]
        if tag == 'p':
            yield Paragraph(ch, d)
        elif tag == 'tbl':
            yield Table(ch, d)

def is_bold_only(p):
    runs = [r for r in p.runs if r.text.strip()]
    return bool(runs) and all(r.bold for r in runs)

def split_top(s):
    """split on commas not inside () or （）"""
    out, depth, cur = [], 0, ''
    for c in s:
        if c in '(（': depth += 1
        elif c in ')）': depth = max(0, depth - 1)
        if c == ',' and depth == 0:
            out.append(cur.strip()); cur = ''
        else:
            cur += c
    if cur.strip(): out.append(cur.strip())
    return [x for x in out if x]

def kind(t):
    h = len(HANGUL.findall(t)); l = len(LATIN.findall(t))
    if h == 0 and l > 0: return 'en'
    if h > 0 and h >= l: return 'ko'
    return 'mix'

def clean_head(t):
    t = t.strip()
    t = re.sub(r'^[-.]\s*', '', t)
    return t.strip()

def convert(path):
    d = docx.Document(path)
    items = list(iter_blocks(d))
    out = []           # flat list of blocks
    warn = []
    i = 0
    while i < len(items):
        it = items[i]
        if isinstance(it, Table):
            rows = [[c.text.strip() for c in r.cells] for r in it.rows]
            out.append({'t': 'table', 'rows': rows})
            i += 1; continue
        text = it.text.replace('\xa0', ' ').strip()
        if not text:
            i += 1; continue
        k = kind(text)
        # headings
        if is_bold_only(it) and len(text) < 90 and '\n' not in text:
            out.append({'t': 'h', 'text': clean_head(text), 'raw': text})
            i += 1; continue
        # English line -> look ahead for Korean partner
        if k == 'en':
            j = i + 1
            blanks = 0
            while j < len(items) and isinstance(items[j], Paragraph) and not items[j].text.strip():
                j += 1; blanks += 1
            partner = None
            note = ''
            # a short marker such as "— 명사 / 형용사" may sit between the English line and its meanings
            if j < len(items) and isinstance(items[j], Paragraph):
                mt = items[j].text.replace('\xa0', ' ').strip()
                if mt.startswith('—') and len(mt) < 40:
                    note = mt.lstrip('—').strip()
                    j += 1; blanks += 1
                    while j < len(items) and isinstance(items[j], Paragraph) and not items[j].text.strip():
                        j += 1
            if blanks and j < len(items) and isinstance(items[j], Paragraph):
                pt = items[j].text.replace('\xa0', ' ').strip()
                if kind(pt) == 'ko' and not is_bold_only(items[j]):
                    partner = pt
            lines = [x.strip() for x in text.split('\n') if x.strip()]
            sentence_mode = len(lines) > 1 or re.search(r'[.?!]["”’)]*$', text) is not None
            if sentence_mode:
                ko_lines = [x.strip() for x in partner.split('\n') if x.strip()] if partner else []
                group_ko = ''
                if partner and len(ko_lines) == 1 and len(lines) > 1:
                    parts = split_top(ko_lines[0])
                    if len(parts) == len(lines):
                        ko_lines = parts
                if partner and len(ko_lines) == 1 and len(lines) > 1:
                    group_ko, ko_lines = ko_lines[0], []
                elif partner and len(ko_lines) != len(lines):
                    warn.append(('sent-count', i, len(lines), len(ko_lines), text[:50]))
                    ko_lines = ko_lines + [''] * (len(lines) - len(ko_lines))
                pairs = [{'en': e, 'ko': (ko_lines[n] if n < len(ko_lines) else '')} for n, e in enumerate(lines)]
                blk = {'t': 'sent', 'items': pairs}
                if group_ko: blk['ko_all'] = group_ko
                out.append(blk)
            else:
                en = split_top(text)
                merged = []
                for e in en:
                    if merged and re.fullmatch(r'D[-.]C\.?', e):
                        merged[-1] += ', D.C.'
                    else:
                        merged.append(e)
                en = merged
                ko = split_top(partner) if partner else []
                if partner and len(en) != len(ko):
                    warn.append(('list-count', i, len(en), len(ko), text[:50]))
                    ko = ko + [''] * (len(en) - len(ko))
                    ko = ko[:len(en)] if len(ko) > len(en) else ko
                blk = {'t': 'words', 'items': [{'en': e, 'ko': (ko[n] if n < len(ko) else '')} for n, e in enumerate(en)], 'paired': bool(partner)}
                if note: blk['note'] = note
                out.append(blk)
            i = j + 1 if partner else i + 1
            continue
        # plain text (Korean / mixed), keeping bold runs as **...**
        segs = []
        for r in it.runs:
            tx = r.text.replace('\xa0', ' ')
            if not tx: continue
            if segs and segs[-1][1] == bool(r.bold):
                segs[-1][0] += tx
            else:
                segs.append([tx, bool(r.bold)])
        def wrap(t, b):
            if not (b and t.strip()): return t
            lead = t[:len(t) - len(t.lstrip())]; trail = t[len(t.rstrip()):]
            return lead + '**' + t.strip() + '**' + trail
        md = ''.join(wrap(t, b) for t, b in segs).strip()
        out.append({'t': 'p', 'text': md or text})
        i += 1
    return out, warn

def structure(blocks):
    # drop the printed table of contents: from "목차" to the LAST "제1부" heading
    heads = [(n, b['text']) for n, b in enumerate(blocks) if b['t'] == 'h']
    toc = next(n for n, t in heads if t == '목차')
    start = [n for n, t in heads if t.startswith('제1부')][-1]
    blocks = blocks[:toc] + blocks[start:]
    chapters, cur, part, in_app = [], None, '', False
    def new(title, part_, kind_):
        nonlocal cur
        cur = {'id': 'c%d' % (len(chapters) + 1), 'title': title, 'part': part_, 'kind': kind_, 'blocks': []}
        chapters.append(cur)
    new('이 책을 시작하며', '', 'intro')
    for b in blocks:
        if b['t'] == 'h':
            t = b['text']
            if re.match(r'^제\d+부', t):
                part = t; continue
            if t.startswith('부록'):
                in_app = True; part = '부록'
                new(re.sub(r'^부록[:：]?\s*', '', t), part, 'appendix'); continue
            m = re.match(r'^(\d+)\.\s*(.+)$', t)
            if m and not in_app:
                new(t, part, 'chapter'); continue
            level = 4 if ('—' in t or len(t) <= 4) else 3
            if m and in_app:
                level = 2
            cur['blocks'].append({'t': 'h', 'text': t, 'lv': level}); continue
        cur['blocks'].append(b)
    # number every block for stable ids
    n = 0
    for ch in chapters:
        for b in ch['blocks']:
            b['n'] = n; n += 1
    return chapters

if __name__ == '__main__':
    blocks, warn = convert(sys.argv[1])
    chapters = structure(blocks)
    with open(sys.argv[2], 'w', encoding='utf-8') as f:
        f.write('window.BOOK = ')
        json.dump({'title': '만들어진 영어', 'chapters': chapters}, f, ensure_ascii=False, separators=(',', ':'))
        f.write(';\n')
    for ch in chapters:
        nw = sum(len(b['items']) for b in ch['blocks'] if b['t'] == 'words')
        print(ch['id'], ch['kind'], ch['part'][:12], '|', ch['title'][:34], '| blocks', len(ch['blocks']), '| words', nw)
    blocks = [b for ch in chapters for b in ch['blocks']]
    from collections import Counter
    print(Counter(b['t'] for b in blocks))
    print('warnings', len(warn))
    for w in warn[:60]: print(w)
