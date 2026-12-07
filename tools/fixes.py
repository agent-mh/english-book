"""Every change made to the manuscript after conversion. Applied by apply_fixes.py, which always starts from
tools/book.original.js, so deleting an entry here undoes only that change.

FIXES: (block n, text before, text after). The 'before' text must occur exactly once inside that block.
OPS:   structural changes, (method name of apply_fixes.Book, arguments...), run in order after FIXES.
       Block numbers always refer to the untouched manuscript; blocks added later get new numbers.
"""

FIXES = [
    # 뜻 -------------------------------------------------------------
    (353, 'patient처럼 이 크게', 'patient처럼 뜻이 크게'),
    (422, '기본 동사는 과 쓰임을', '기본 동사는 뜻과 쓰임을'),
    (445, 'help처럼 이 자연스럽게', 'help처럼 뜻이 자연스럽게'),
    (445, '‘예약하다’로 이 달라지는', '‘예약하다’로 뜻이 달라지는'),
    (598, '눕다**라는 입니다', '눕다**라는 뜻입니다'),
    (612, '만나면 이 달라집니다', '만나면 뜻이 달라집니다'),
    (653, '모든 을 정확하게', '모든 뜻을 정확하게'),
    (654, '‘위로’라는 이지만', '‘위로’라는 뜻이지만'),
    (654, '**포기하다**라는 입니다', '**포기하다**라는 뜻입니다'),
    (673, 'to eat의 은 항상', 'to eat의 뜻은 항상'),
    (888, '실제로는 의 차이', '실제로는 뜻의 차이'),
    (891, '따라 이 달라지는', '따라 뜻이 달라지는'),
    (973, '이동 등의 도 나타냅니다', '이동 등의 뜻도 나타냅니다'),
    (1148, '전체 표현의 을 바꿉니다', '전체 표현의 뜻을 바꿉니다'),
    (1158, '동사의 을 도와주는', '동사의 뜻을 도와주는'),
    (1161, '문장의 이 달라집니다', '문장의 뜻이 달라집니다'),
    (1210, '해냈다는 으로는', '해냈다는 뜻으로는'),
    (1233, '않다는 을 나타냅니다', '않다는 뜻을 나타냅니다'),
    (1316, '‘감히 ～하다’라는 이며', '‘감히 ～하다’라는 뜻이며'),
    # 영어 -----------------------------------------------------------
    (413, '영국 에서는', '영국 영어에서는'),
    (689, '를 배우는 데에는 시간이', '영어를 배우는 데에는 시간이'),
    (693, '일상 에서는', '일상 영어에서는'),
    (699, '내 목표는 를 배우는', '내 목표는 영어를 배우는'),
    (713, '그들은 를 배우기', '그들은 영어를 배우기'),
    (818, '를 배우는 데에는 시간이', '영어를 배우는 데에는 시간이'),
    (842, '나는 를 배우는 데', '나는 영어를 배우는 데'),
    (868, '내 손자가 를 배우는 것', '내 손자가 영어를 배우는 것'),
    (869, '손자가 를 배우는 것이 기쁩니다', '손자가 영어를 배우는 것이 기쁩니다'),
    (934, '에서는 전치사가 명사 앞에 옵니다', '영어에서는 전치사가 명사 앞에 옵니다'),
    (1027, '아침에 를 공부합니다', '아침에 영어를 공부합니다'),
    (1169, '나는 를 공부하고', '나는 영어를 공부하고'),
    (1171, '는 많은 나라에서 사용됩니다', '영어는 많은 나라에서 사용됩니다'),
    (1174, '많은  단어를', '많은 영어 단어를'),
    (1181, '그녀는 를 합니까', '그녀는 영어를 합니까'),
    (1202, '그녀는 를 할 수', '그녀는 영어를 할 수'),
    (1206, '는 어려울 수 있습니다', '영어는 어려울 수 있습니다'),
    (1218, '나는 를 말할', '나는 영어를 말할'),
    (1256, '손자는 를 공부할', '손자는 영어를 공부할'),
    (1377, '에서는 일반적으로 법조동사', '영어에서는 일반적으로 법조동사'),
    # 숫자: 영어 쪽에 숫자가 남아 있는 곳은 그 숫자에 맞춰 한국어를 채움 ----------
    (667, '나는 매일 아침 시에', '나는 매일 아침 7시에'),
    (1021, '시에', '7시에'),
    (1023, '월 일에', '5월 일에'),
    (1025, '월에', '9월에'),
    (1025, '세기에', '20세기에'),
    (1027, '나는 시에 일어납니다', '나는 7시에 일어납니다'),
    (1027, '우리는 월 일에 서울', '우리는 5월 일에 서울'),
    (1036, '시부터 시까지', '9시부터 5시까지'),
    (1038, '시까지', '5시까지'),
    (1039, '나는 시부터 시까지 일합니다', '나는 9시부터 5시까지 일합니다'),
    (1043, '시까지 일을 끝내세요', '5시까지 일을 끝내세요'),
    (1043, '시까지 이곳에 머무르세요', '5시까지 이곳에 머무르세요'),
    (1044, 'by five는 시 이전', 'by five는 5시 이전'),
    (1044, 'until five는 시까지', 'until five는 5시까지'),
    (1049, '년 동안', '10년 동안'),
    (1050, '나는 년 동안 이곳에', '나는 6년 동안 이곳에'),
    (1174, '이곳에서 년 동안', '이곳에서 10년 동안'),
    (1256, '그녀는 시에 도착', '그녀는 10시에 도착'),
    (1275, '매월 일에', '매월 1일에'),
    (1281, '회의는 시에 끝날', '회의는 5시에 끝날'),
    # 뜻 글자가 단어 안에서 지워진 곳 (notes/2026-10-09_analysis.md A-1) ----------------------------------
    (108, '따함', '따뜻함'),
    (118, '(대로 되지', '(뜻대로 되지'),
    (214, '따함', '따뜻함'),
    (238, '따한', '따뜻한'),
    (248, '마음이 따한', '마음이 따뜻한'),
    (447, '따하게 하다(따한)', '따뜻하게 하다(따뜻한)'),
    (480, '따함 - 따한 - 따하게 하다', '따뜻함 - 따뜻한 - 따뜻하게 하다'),
    (519, '따한 - 더 따한 - 가장 따한', '따뜻한 - 더 따뜻한 - 가장 따뜻한'),
    (559, '따한 - 시원한', '따뜻한 - 시원한'),
    (559, '쌀쌀한 - 따한', '쌀쌀한 - 따뜻한'),
    (1091, '그 단어의', '그 단어의 뜻'),
    (1095, '나타내는 여러', '나타내는 여러 뜻'),
    (1146, '전치사에 따라 달라지는', '전치사에 따라 달라지는 뜻'),
    (1247, 'must not은 **금지**, do not have to는 **불필요**를 합니다', 'must not은 **금지**를, do not have to는 **불필요**를 뜻합니다'),
    # 영어가 빠진 곳, 숫자·표기 (A-2, A-3, A-6) --------------------------------------------
    (824, '우리는 로 말하는', '우리는 영어로 말하는'),
    (852, '매일 로 말하는', '매일 영어로 말하는'),
    (1190, '인칭 단수라도', '3인칭 단수라도'),
    (282, '나타냅니다-', '나타냅니다.'),
    (293, '나타냅니다-', '나타냅니다.'),
    (665, 'Get up – got up – gotten up', 'get up - got up - gotten up'),
    # 앞뒤 설명이 모순되는 곳 (A-5) ------------------------------------------------------
    (1175, '첫 번째 have는 조동사이고, 그 뒤에는 과거분사가 옵니다.', '위 문장들의 have는 조동사이고, 그 뒤에는 과거분사가 옵니다. 그러나 have는 본동사로도 쓰입니다.'),
    # 서문에서 20장으로 연결 (B-6) --------------------------------------------------------
    (26, '조사와 어미가 있다.', '조사와 어미가 있다. 자세한 내용은 20장 ‘전치사’에서 다룬다.'),
    # 내용 정확성 (C) ---------------------------------------------------------------------
    (334, 'delighting', 'delightful'),
    (334, '기쁘게 하는', '기쁨을 주는'),
    (539, '뒤쪽의 - 둘 중 뒤의', '늦은(순서상 뒤의) - 둘 중 뒤의'),
    (506, '그림·서랍', '그림·서랍(drawer는 ‘서랍’의 뜻이 일반적)'),
    (586, 'have bet', 'has bet'),
    (597, 'have done', 'has done'),
    (597, 'have eaten', 'has eaten'),
    (893, '이야기하기 위해 가던 일을', '이야기하기 위해 하던 일을'),
    (1174, '집에 가고 지금', '집에 가서 지금'),
    (1356, '길이 막히지 않았다면', '길이 폐쇄되지 않았다면'),
    (767, '주의 깊게 읽힐 필요가 있습니다', '주의 깊게 읽어야 합니다'),
    (679, '있다·되는 것', '～이다·있다·～인 것'),
    (345, '발작·옷 등이 맞는 정도', '옷 등이 맞는 정도'),
    (347, '아파트의 한 세대', '아파트의 한 세대(영국)'),
]

# 구성 수정. 위에서 아래로 차례로 실행합니다. (이름, 인자…) -> tools/apply_fixes.py의 Book 메서드
OPS = [
    # 장 제목 (A-6, B-2) ----------------------------------------------------------------
    ('set_title', 'c2', '1. 명사 단어'),
    ('set_title', 'c6', '5. 명사로도 형용사로도 쓰이는 단어'),
    ('set_title', 'c9', '8. 명사로도 동사로도 쓰이는 단어'),
    ('set_title', 'c10', '9. 동사로도 형용사로도 쓰이는 단어'),
    ('set_title', 'c15', '14. 동사의 과거형과 과거분사형'),

    # 문단으로 되어 있던 소제목을 진짜 소제목으로 (B-3, A-6)
    ('auto_headings', ['c2', 'c3', 'c4', 'c7', 'c11']),
    ('insert_before', 51, {'t': 'h', 'text': '기초 명사', 'lv': 2}),
    ('insert_before', 81, {'t': 'h', 'text': '확장 명사', 'lv': 2}),
    ('set_heading', 91, '감정과 마음의 상태 ①'),
    ('set_heading', 169, '감정과 마음의 상태 ②'),
    ('set_heading', 364, '먹기·장보기와 준비'),

    # 영어 단어와 뜻이 두 문단으로 갈라져 짝이 끊긴 목록 (A-4, B-4)
    ('fill_words_ko', 29, 30),
    ('pair_to_words', 258, 259, ['helpful와 별개의 ']),
    ('pair_to_words', 271, 272, ['woolen과 별개의 ']),
    ('pair_to_words', 305, 306, ['washable와 다른 ']),
    ('pair_to_words', 308, 309, ['suitable과 다른 ']),
    ('pair_to_words', 312, 313, ['sensitive와 다른 ']),
    ('pair_to_words', 410, 411, ['simplify와 별개의 ']),
    ('pair_to_words', 462, 463),

    # 소제목 계층·중복 (B-5)
    ('set_heading', 314, None, 3),
    ('set_heading', 317, None, 3),
    ('set_heading', 758, '진행형—to be + 현재분사'),
    ('delete_block', 759, '위 소제목에 합침'),
    ('set_heading', 761, '완료형—to have + 과거분사'),
    ('delete_block', 762, '위 소제목에 합침'),
    ('set_heading', 764, '수동형—to be + 과거분사'),
    ('delete_block', 765, '위 소제목에 합침'),
    ('delete_block', 734, '바로 위 소제목과 같은 내용'),
    ('delete_block', 742, '바로 위 소제목과 같은 내용'),
    ('delete_block', 937, '내용이 없는 제목이라 아래 소제목에 합침'),
    ('set_heading', 941, '전치사 뒤에 올 수 있는 말—전치사 + 명사·대명사·동명사'),
    ('set_heading', 1149, '전치사구의 역할—전치사 + 명사 = 전치사구'),
    ('delete_block', 1151, '위 소제목에 합침'),
    ('set_heading', 1199, 'can·could·be able to—능력·허락·가능성'),
    ('set_heading', 1203, None, 3),
    ('set_heading', 1322, '조동사의 부정문—주어 + 조동사 + not + 동사원형'),
    ('delete_block', 1324, '위 소제목에 합침'),
    ('set_heading', 1329, '조동사의 의문문—조동사 + 주어 + 동사원형?'),
    ('delete_block', 1331, '위 소제목에 합침'),
    ('delete_block', 1336, '같은 제목이 두 번 나옴'),
    ('delete_block', 1367, '같은 제목이 두 번 나옴'),
    ('delete_block', 1371, '같은 제목이 두 번 나옴'),

    # 20장 첫머리: 한국어와 영어를 나란히 (B-6)
    ('insert_before', 934, {'t': 'h', 'text': '영어', 'lv': 4}),

    # 문단 위치 (B-7)
    ('insert_before', 422, {'t': 'h', 'text': '정리: 접미사가 없는 동사', 'lv': 3}),
    ('delete_block', 470, 'fish와 person 설명을 해당 목록 바로 아래로 옮김'),
    ('insert_after', 466, {'t': 'p', 'text': '※ fish는 여러 종류의 물고기를 가리킬 때 fishes도 씁니다.'}),
    ('insert_after', 459, {'t': 'p', 'text': '※ person은 보통 people로 바뀌지만, 공식적인 문서에서는 persons도 쓰입니다.'}),
    ('delete_item', 508, 'adjustment - adjustable - adjust', False, '같은 장 앞쪽(b494)에 이미 있음'),

    # 빈 머리글 (B-8)
    ('set_table_header', 789, ['역할', '해석', '예문', '뜻']),
    ('set_table_header', 928, ['예문', '-ing의 역할', '뜻']),

    # 잘못된 형태 → 바른 형태를 한 줄에 짝지어 (B-9, B-10)
    ('set_heading', 681, '잘못된 형태 → 바른 형태'),
    ('set_items', 682, [('to goes', '→ to go'), ('to went', '→ to go'), ('to eating', '→ to eat'), ('to studied', '→ to study')]),
    ('delete_block', 683, '위 짝지은 목록에 합침'),
    ('delete_block', 684, '위 짝지은 목록에 합침'),
    ('set_heading', 949, '잘못된 형태 → 바른 형태'),
    ('set_items', 950, [('before I leaving', '→ before leaving'), ('after she eating', '→ after eating')]),
    ('delete_block', 951, '위 짝지은 목록에 합침'),
    ('delete_block', 952, '위 짝지은 목록에 합침'),
    ('set_heading', 1112, '잘못된 형태 → 바른 형태'),
    ('set_items', 1113, [('with I', '→ with me'), ('for he', '→ for him'), ('to she', '→ to her'), ('between we', '→ between us')]),
    ('delete_block', 1114, '위 짝지은 목록에 합침'),
    ('delete_block', 1115, '위 짝지은 목록에 합침'),
    ('set_heading', 1194, '잘못된 형태 → 바른 형태'),
    ('set_items', 1195, [('can to swim', '→ can swim'), ('must to go', '→ must go'), ('should to study', '→ should study')]),
    ('delete_block', 1196, '위 짝지은 목록에 합침'),
    ('delete_block', 1197, '위 짝지은 목록에 합침'),
    ('set_heading', 1378, '잘못된 형태 → 바른 형태'),
    ('set_items', 1379, [('will can', '→ will be able to (할 수 있게 될 것이다)'), ('may can', '→ may be able to (할 수 있을지도 모른다)'),
                         ('must can', '→ must be able to (반드시 할 수 있어야 한다)'), ('should can', '→ should be able to (할 수 있어야 한다)')]),
    ('delete_block', 1380, '위 짝지은 목록에 합침'),
    ('delete_block', 1381, '위 짝지은 목록에 합침'),
]
OPS += [
    ('append_text', 953, ' 주어와 동사를 함께 쓰려면 before I leave, after she eats처럼 접속사로 씁니다.'),

    # 줄임말 표 (A-4, C)
    ('set_words_block', 1327, [
        ('cannot - can’t', '할 수 없다'),
        ('could not - couldn’t', '할 수 없었다'),
        ('will not - won’t', '하지 않을 것이다'),
        ('would not - wouldn’t', '하지 않으려 했다·하지 않을 것이다(가정)'),
        ('should not - shouldn’t', '하지 않는 것이 좋다'),
        ('must not - mustn’t', '하면 안 된다'),
        ('may not', '하지 않을지도 모른다(줄여 쓰지 않는 것이 일반적)'),
        ('might not', '하지 않을지도 모른다(mightn’t는 거의 쓰지 않음)'),
    ]),
    ('delete_block', 1328, '위 단어 목록에 합침'),

    # 내용 정확성 (C)
    ('delete_item', 539, 'near - nearer - the next', False, 'next는 near의 최상급이 아님'),
    ('insert_after', 513, {'t': 'p', 'text': '※ further는 ‘더 나아간·추가의’라는 뜻으로도 쓰입니다. 예: further information(추가 정보)'}),
    ('replace_item', 510, 'popularity - popular - popularize', 'popularization - popular - popularize', '대중화 - 인기 있는 - 대중화하다'),
    ('delete_item', 567, 'persistent - inconsistent', False, '반대말이 아님'),
    ('delete_item', 557, 'daily - occasional', False, '정확한 반대말이 아님'),
    ('delete_item', 559, 'rusty - new', False, '정확한 반대말이 아님'),
    ('delete_item', 559, 'faulty - perfect', False, '정확한 반대말이 아님'),
    ('delete_item', 559, 'slippery - rough', False, '정확한 반대말이 아님'),
    ('delete_item', 575, 'precious - common', False, '정확한 반대말이 아님'),
    ('delete_item', 575, 'overdue - current', False, '정확한 반대말이 아님'),
    ('move_item', 557, 'present - absent', 551, 'available - unavailable'),
    ('delete_item', 600, 'light - lit - lit', True, 'b604에 규칙형과 함께 이미 있음'),
    ('delete_item', 844, 'give up', False, '전치사가 아니라 부사(구동사)'),
    ('delete_item', 844, 'keep on', False, '전치사가 아니라 부사(구동사)'),
    ('replace_item', 844, 'prevent from', 'prevent A from', 'A가 ～하지 못하게 막다'),
    ('insert_after', 844, {'t': 'p', 'text': 'give up, keep on 뒤에도 동명사가 옵니다. 이때 up, on은 전치사가 아니라 구동사의 일부입니다.'}),
    ('replace_item', 180, 'dedication', None, '전념(헌신)'),
    ('replace_item', 180, 'devotion', None, '깊은 애정(헌신)'),
    ('replace_item', 180, 'reduction', None, '줄임(축소)'),
    ('replace_item', 180, 'exploration', None, '탐색(탐구)'),
    ('replace_item', 184, 'amazement', None, '크게 놀람(경탄)'),

    # 표기 통일 (A-6)
    ('replace_in_chapters', ['c12', 'c13', 'c14'], ' – ', ' - '),
    ('replace_in_block', 665, ' – ', ' - '),
]

# 책 맨 끝: 차민호 작가의 책 (교보문고) -----------------------
OPS += [
    ('add_chapter', 'c24', '차민호 작가의 책', '', 'outro', [
        {'t': 'p', 'text': '차민호 작가의 책이에요. 이름을 누르면 서점 페이지가 새 창에서 열려요.'},
        {'t': 'links', 'items': [
            {'text': '저울 위의 세계사 1: 정의', 'url': 'https://product.kyobobook.co.kr/detail/S000219862491', 'note': '교보문고'},
            {'text': '저울 위의 세계사 2: 정당성', 'url': 'https://product.kyobobook.co.kr/detail/S000219862582', 'note': '교보문고'},
            {'text': '초보 투자자를 위한 주식 투자 수업', 'url': 'https://product.kyobobook.co.kr/detail/S000221329695', 'note': '교보문고'},
            {'text': '초보 투자자를 위한 주식 투자 수업 (eBook)', 'url': 'https://ebook-product.kyobobook.co.kr/dig/epd/ebook/E000013745485', 'note': '교보문고 eBook'},
            {'text': '지적 대화를 위한 일반화학', 'url': 'https://product.kyobobook.co.kr/detail/S000216880423', 'note': '교보문고'},
            {'text': '주식자동매매 이렇게 한다', 'url': 'https://product.kyobobook.co.kr/detail/S000001393310', 'note': '교보문고 · 품절'},
        ]},
    ]),
]

NOTES = """## 고치지 않은 곳

원고에서 **영어와 한국어 양쪽 모두 숫자가 빠진 곳**이 있어요. 예를 들어 `The building was built in .` / `그 건물은 년에 지어졌다.`처럼
연도·날짜의 숫자가 없어요. 이 자리에는 어떤 숫자가 들어가도 되는 것으로 보고(원고 작성자 확인), 숫자를 넣지 않고 그대로 두었어요.
한쪽에만 숫자가 남아 있는 곳(예: `at seven` / `시에`)은 남은 숫자에 맞춰 다른 쪽을 채웠어요.
양쪽 모두 빈 곳은 `docs/data/book.js`에서 `년에`, `since .`, `월 일`을 찾으면 나와요.

문체가 장마다 다른 것(서문은 “~다”, 본문은 “~습니다”, 표 일부는 반말 등, notes/2026-10-09_analysis.md B-1)은 고치지 않았어요.
"""
