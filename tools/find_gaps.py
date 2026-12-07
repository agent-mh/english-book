"""List sentences in the Word file where a word looks missing (a particle stands alone).
usage: python3 -I tools/find_gaps.py in.docx notes/원고_확인_필요.md"""
import re, sys, docx

def run(path, out):
    d = docx.Document(path)
    tok = re.compile(r'(?:(?<=\s)|^)(은|는|을|를|의|와|과|가|도|에는|에서는)(?=\s|[.,]|$)')
    extra = [r'(?<=처럼) (이) (?=크게|자연스럽게)', r'(?<=만나면) (이) (?=달라)']
    chapter = sub = ''
    rows = []
    for p in d.paragraphs:
        t = p.text.replace('\xa0', ' ').strip()
        if not t: continue
        runs = [r for r in p.runs if r.text.strip()]
        if runs and all(r.bold for r in runs) and len(t) < 70 and '\n' not in t:
            if re.match(r'^\d+\.\s', t) or t.startswith('부록') or re.match(r'^제\d+부', t): chapter, sub = t, ''
            else: sub = t.lstrip('- ').strip()
            continue
        for line in t.split('\n'):
            spots = [m.start(1) for m in tok.finditer(line)]
            for pat in extra:
                spots += [m.start(1) for m in re.finditer(pat, line)]
            for pos in sorted(set(spots)):
                before = line[max(0, pos - 22):pos].rstrip()
                after = line[pos:pos + 26]
                if after.startswith('은 - 은빛'):
                    continue  # the real word 은 (silver) in a word list
                rows.append((chapter, sub, before, after))
    with open(out, 'w', encoding='utf-8') as f:
        f.write('# 원고에서 글자가 빠진 것으로 보이는 곳\n\n')
        f.write('조사(은, 는, 을, 를, 의 등)가 홀로 남아 있는 문장을 찾은 목록이에요. 빠진 곳을 【　】로 표시했어요. ')
        f.write('"영어"나 "뜻"이 빠진 것으로 보이지만 추측이니, 원본 Word 파일에서 직접 확인해 주세요. 사이트에는 원문 그대로 실었어요.\n\n')
        for n, (c, s, b, a) in enumerate(rows, 1):
            where = c + (' / ' + s if s else '')
            f.write('%d. %s\n   …%s 【　】%s…\n' % (n, where, b, a))
    print(len(rows), 'spots written to', out)

if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2])
