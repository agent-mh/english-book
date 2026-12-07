"""Build docs/data/book.js from the untouched converted manuscript plus every fix in fixes.py, and write the record.
usage: python3 -I tools/apply_fixes.py docs/data/book.js notes/수정_기록.md             (build)
       python3 -I tools/apply_fixes.py docs/data/book.js notes/수정_기록.md --revert    (go back to the untouched manuscript)

The untouched manuscript is tools/book.original.js (the output of convert.py). Because every run starts from it,
running the script twice gives the same result, and removing an entry from fixes.py undoes just that change.
After tools/convert.py rebuilds the book, copy its output to tools/book.original.js and run this script again."""
import json, os, re, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fixes

HEAD = 'window.BOOK = '
ORIGINAL = os.path.join(HERE, 'book.original.js')


def load(path):
    src = open(path, encoding='utf-8').read()
    return json.loads(src[len(HEAD):].rstrip().rstrip(';'))


def save(path, data):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(HEAD)
        json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
        f.write(';\n')


def split_top(s):
    """split on commas that are not inside () or （）"""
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


def slots(b):
    """every editable string of a block as (container, key)"""
    if b['t'] in ('p', 'h'):
        yield b, 'text'
    elif b['t'] in ('sent', 'words'):
        for it in b['items']:
            yield it, 'en'
            yield it, 'ko'
        if 'ko_all' in b:
            yield b, 'ko_all'
    elif b['t'] == 'table':
        for row in b['rows']:
            for i in range(len(row)):
                yield row, i


class Book:
    def __init__(self, data):
        self.data = data
        self.next_n = 1 + max(b['n'] for ch in data['chapters'] for b in ch['blocks'])

    # ---- lookup ----------------------------------------------------------------------
    def find(self, n):
        for ch in self.data['chapters']:
            for i, b in enumerate(ch['blocks']):
                if b['n'] == n:
                    return ch, i, b
        raise KeyError('block %s not found' % n)

    def chapter(self, cid):
        return next(ch for ch in self.data['chapters'] if ch['id'] == cid)

    def new_block(self, block):
        block = dict(block)
        block['n'] = self.next_n
        self.next_n += 1
        return block

    # ---- text fixes ------------------------------------------------------------------
    def text_fix(self, n, before, after):
        ch, _, b = self.find(n)
        hits = [(c, k) for c, k in slots(b) if isinstance(c[k], str) and before in c[k]]
        if len(hits) != 1 or hits[0][0][hits[0][1]].count(before) != 1:
            raise ValueError('block %d: %r must occur exactly once (found %d)' % (n, before, len(hits)))
        c, k = hits[0]
        c[k] = c[k].replace(before, after)
        return ch['title']

    # ---- structural operations (each returns lines for the record) ----------------------
    def set_title(self, cid, title):
        ch = self.chapter(cid)
        old, ch['title'] = ch['title'], title
        return ['장 제목 `%s` → `%s`' % (old, title)]

    def set_heading(self, n, text=None, lv=None):
        ch, _, b = self.find(n)
        assert b['t'] == 'h', 'block %d is not a heading' % n
        old = (b['text'], b['lv'])
        if text is not None: b['text'] = text
        if lv is not None: b['lv'] = lv
        return ['소제목 b%d `%s`(%d단계) → `%s`(%d단계)' % (n, old[0], old[1], b['text'], b['lv'])]

    def delete_block(self, n, why=''):
        ch, i, b = self.find(n)
        del ch['blocks'][i]
        shown = b.get('text') or (b['items'][0]['en'] + ' …' if b.get('items') else b['t'])
        return ['블록 b%d 삭제 `%s`%s' % (n, shown[:60], (' — ' + why) if why else '')]

    def add_chapter(self, cid, title, part, kind, blocks):
        assert all(ch['id'] != cid for ch in self.data['chapters']), cid
        ch = {'id': cid, 'title': title, 'part': part, 'kind': kind, 'blocks': [self.new_block(b) for b in blocks]}
        self.data['chapters'].append(ch)
        return ['맨 끝에 새 장 %s `%s` 추가' % (cid, title)] + ['b%d: %s' % (b['n'], describe(b)) for b in ch['blocks']]

    def insert_before(self, n, block):
        ch, i, _ = self.find(n)
        blk = self.new_block(block)
        ch['blocks'].insert(i, blk)
        return ['b%d 앞에 새 블록 b%d 추가: %s' % (n, blk['n'], describe(blk))]

    def insert_after(self, n, block):
        ch, i, _ = self.find(n)
        blk = self.new_block(block)
        ch['blocks'].insert(i + 1, blk)
        return ['b%d 뒤에 새 블록 b%d 추가: %s' % (n, blk['n'], describe(blk))]

    def set_items(self, n, pairs):
        ch, _, b = self.find(n)
        assert b['t'] == 'words'
        b['items'] = [{'en': e, 'ko': k} for e, k in pairs]
        b['paired'] = True
        return ['목록 b%d 항목 교체: %s' % (n, '; '.join('%s → %s' % p for p in pairs))]

    def append_text(self, n, extra):
        _, _, b = self.find(n)
        b['text'] += extra
        return ['b%d 끝에 문장 추가: `%s`' % (n, extra.strip())]

    def set_words_block(self, n, pairs):
        """turn a paragraph into a word list with the given (English, meaning) pairs"""
        ch, i, b = self.find(n)
        ch['blocks'][i] = {'t': 'words', 'items': [{'en': e, 'ko': k} for e, k in pairs], 'paired': True, 'n': n}
        return ['문단 b%d를 단어 목록(%d개)으로 바꿈' % (n, len(pairs))]

    def fill_words_ko(self, words_n, ko_n):
        """a words block whose meanings sit in the next paragraph: join them"""
        ch, _, w = self.find(words_n)
        _, _, p = self.find(ko_n)
        ko = split_top(p['text'])
        assert w['t'] == 'words' and len(ko) == len(w['items']), (words_n, len(ko), len(w['items']))
        for it, k in zip(w['items'], ko): it['ko'] = k
        w['paired'] = True
        self.delete_block(ko_n)
        return ['목록 b%d: 따로 적힌 뜻 문단 b%d를 영어 단어와 짝지음 (%d개)' % (words_n, ko_n, len(ko))]

    def pair_to_words(self, en_n, ko_n, remove=()):
        """an English paragraph followed by its Korean paragraph becomes one word list"""
        ch, i, en = self.find(en_n)
        _, _, ko = self.find(ko_n)
        text = en['text']
        for r in remove:
            assert r in text, (en_n, r)
            text = text.replace(r, '')
        e_list, k_list = split_top(text), split_top(ko['text'])
        assert en['t'] == 'p' and ko['t'] == 'p' and len(e_list) == len(k_list), (en_n, len(e_list), len(k_list))
        ch['blocks'][i] = {'t': 'words', 'items': [{'en': e, 'ko': k} for e, k in zip(e_list, k_list)], 'paired': True, 'n': en_n}
        self.delete_block(ko_n)
        lines = ['문단 b%d·b%d를 단어 목록(%d개)으로 바꿈' % (en_n, ko_n, len(e_list))]
        lines += ['  - 본문에 남아 있던 편집 메모 `%s` 삭제' % r.strip() for r in remove]
        return lines

    def _item_index(self, b, en, prefix=False):
        idx = [i for i, it in enumerate(b['items']) if (it['en'].startswith(en) if prefix else it['en'] == en)]
        assert len(idx) == 1, (b['n'], en, idx)
        return idx[0]

    def delete_item(self, n, en, prefix=False, why=''):
        ch, _, b = self.find(n)
        it = b['items'].pop(self._item_index(b, en, prefix))
        return ['목록 b%d에서 `%s=%s` 삭제%s' % (n, it['en'], it['ko'], (' — ' + why) if why else '')]

    def move_item(self, src_n, en, dst_n, after_en):
        _, _, s = self.find(src_n)
        _, _, d = self.find(dst_n)
        it = s['items'].pop(self._item_index(s, en))
        d['items'].insert(self._item_index(d, after_en) + 1, it)
        return ['`%s=%s`를 b%d에서 b%d(`%s` 다음)로 옮김' % (it['en'], it['ko'], src_n, dst_n, after_en)]

    def replace_item(self, n, en, new_en=None, ko=None):
        _, _, b = self.find(n)
        it = b['items'][self._item_index(b, en)]
        before = '%s=%s' % (it['en'], it['ko'])
        if new_en is not None: it['en'] = new_en
        if ko is not None: it['ko'] = ko
        return ['목록 b%d `%s` → `%s=%s`' % (n, before, it['en'], it['ko'])]

    def set_table_header(self, n, row):
        _, _, b = self.find(n)
        assert b['t'] == 'table' and len(row) == len(b['rows'][0])
        old, b['rows'][0] = b['rows'][0], list(row)
        return ['표 b%d 머리글 %s → %s' % (n, old, list(row))]

    def replace_in_chapters(self, cids, before, after):
        count = 0
        for cid in cids:
            for b in self.chapter(cid)['blocks']:
                for c, k in slots(b):
                    if isinstance(c[k], str) and before in c[k]:
                        c[k] = c[k].replace(before, after); count += 1
        return ['%s 장의 `%s` %d곳을 `%s`로 통일' % ('·'.join(cids), before, count, after)]

    def replace_in_block(self, n, before, after):
        _, _, b = self.find(n)
        count = 0
        for c, k in slots(b):
            if isinstance(c[k], str) and before in c[k]:
                c[k] = c[k].replace(before, after); count += 1
        return ['b%d의 `%s` %d곳을 `%s`로 통일' % (n, before, count, after)]

    def auto_headings(self, cids):
        """short paragraphs that act as sub-headings (often printed with a leading '- ') become real headings"""
        lines = []
        for cid in cids:
            blocks = self.chapter(cid)['blocks']
            for i, b in enumerate(blocks[:-1]):
                t = b.get('text', '')
                if b['t'] != 'p' or '\n' in t or len(t) > 40 or '.' in t.replace('. -', '-', 1) or '**' in t:
                    continue
                if t.startswith(('예', '※', '—', '–')):
                    continue
                nxt = blocks[i + 1]
                latin = sum(ch.isascii() and ch.isalpha() for ch in nxt.get('text', ''))
                follows = nxt['t'] == 'words' or (nxt['t'] == 'p' and (nxt['text'].startswith('—') or (',' in nxt['text'] and latin > 0.5 * len(nxt['text']))))
                if not follows:
                    continue
                new = re.sub(r'^[-.]\s+', '', t).strip()
                blocks[i] = {'t': 'h', 'text': new, 'lv': 3, 'n': b['n']}
                lines.append('b%d `%s` → 소제목 `%s`' % (b['n'], t, new))
        return ['문단 형태의 소제목 %d개를 진짜 소제목으로 바꿈 (앞의 `- `도 삭제)' % len(lines)] + ['  - ' + x for x in lines]


def describe(blk):
    if blk['t'] == 'h': return '소제목 `%s`' % blk['text']
    if blk['t'] == 'links':
        return '링크 목록 ' + ', '.join('[%s](%s)' % (it['text'], it.get('url', '')) for it in blk['items'])
    return '문단 `%s`' % blk['text'][:70]


def build(js_path, log_path):
    book = Book(load(ORIGINAL))
    text_rows, op_lines = [], []
    for n, before, after in fixes.FIXES:
        title = book.text_fix(n, before, after)
        text_rows.append((title, n, before, after))
    for name, *args in fixes.OPS:
        op_lines.append((name, getattr(book, name)(*args)))
    save(js_path, book.data)
    with open(log_path, 'w', encoding='utf-8') as f:
        f.write('# 원고를 고친 기록\n\n')
        f.write('원고에서 빠진 단어를 채우고 흐름이 이상한 곳을 고친 기록이에요. 모든 수정은 `tools/fixes.py`에 있고, 아래 내용과 같아요.\n\n')
        f.write('- 적용: `python3 -I tools/apply_fixes.py docs/data/book.js notes/수정_기록.md` (손대지 않은 원고 `tools/book.original.js`에서 매번 처음부터 만들어요)\n')
        f.write('- 전부 되돌리기: `python3 -I tools/apply_fixes.py docs/data/book.js notes/수정_기록.md --revert`\n')
        f.write('- 일부만 되돌리기: `tools/fixes.py`에서 그 수정만 지우고 적용 명령을 다시 실행하세요.\n')
        f.write('- 원본 Word 파일은 고치지 않았어요. `tools/convert.py`로 다시 만들면 새 결과를 `tools/book.original.js`에 두고 적용 명령을 한 번 더 실행하세요. 그다음 `python3 -I tools/build_pages.py`로 장별 페이지를 다시 만들어요.\n\n')
        f.write('## 1. 글자·문장 수정 (%d건)\n\n| # | 장 | 블록 | 고치기 전 | 고친 뒤 |\n|---|---|---|---|---|\n' % len(text_rows))
        for i, (t, n, b4, af) in enumerate(text_rows, 1):
            f.write('| %d | %s | %d | `%s` | `%s` |\n' % (i, t, n, b4.replace('|', '\\|'), af.replace('|', '\\|')))
        f.write('\n## 2. 구성 수정 (%d건)\n\n' % len(op_lines))
        for i, (name, lines) in enumerate(op_lines, 1):
            f.write('%d. %s\n' % (i, lines[0]))
            for extra in lines[1:]:
                f.write('   %s\n' % extra)
        f.write('\n' + fixes.NOTES)
    print('built', js_path, '-', len(text_rows), 'text fixes,', len(op_lines), 'structure changes')


if __name__ == '__main__':
    if '--revert' in sys.argv:
        shutil.copyfile(ORIGINAL, sys.argv[1])
        print('restored the untouched manuscript to', sys.argv[1])
    else:
        build(sys.argv[1], sys.argv[2])
