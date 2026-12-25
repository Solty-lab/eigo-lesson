"""レッスンに出てくる発音記号の一覧（lesson.json の symbols）を作るスクリプト。

使い方: python3 -I tools/ipa_chart.py lessons/lesson-01
- lines と words の ipa 欄を記号に分け、出てくる記号ごとに例を最大3つ選ぶ。
  例はまず単語カード（words、音は words の音声）から選び、無ければ会話の中の単語（音は会話の音声の単語の時刻）から選ぶ。
  強勢のある音節・語の頭・短い語を優先する。
- 口の形の説明（HINTS）は一般的な目安。アメリカ英語の発音記号の書き方（このレッスンの ipa 欄の書き方）に合わせている。
"""
import json, os, sys

MULTI = ['ɜːr', 'aɪ', 'eɪ', 'ɔɪ', 'aʊ', 'oʊ', 'tʃ', 'dʒ', 'iː', 'uː', 'ɑː', 'ɔː', 'ɜː', 'ər']
VOWEL_START = set('aeiouæɑɒɔəɛɜɪʊʌ')

# (記号, グループ, 説明)。並び順もこの順。
HINTS = [
    ('ɪ', '短い母音', '「イ」と「エ」の間の短い音。力を抜いて。'),
    ('e', '短い母音', '日本語の「エ」に近い短い音。'),
    ('æ', '短い母音', '「ア」と「エ」の間。口を横に大きく開けて。'),
    ('ʌ', '短い母音', '短く強めの「ア」。口はあまり開けない。'),
    ('ʊ', '短い母音', '唇を軽く丸めた、短くゆるい「ウ」。'),
    ('ə', '短い母音', '力を抜いた弱い「ア」。強く読まない所に出る。'),
    ('i', '短い母音', '語の終わりなどの、軽く短い「イ」。'),
    ('u', '短い母音', '軽く短い「ウ」。you などを弱く読んだとき。'),
    ('iː', '長い母音', '口を横に引いて、長く「イー」。'),
    ('uː', '長い母音', '唇を丸めて前に出し、長く「ウー」。'),
    ('ɑː', '長い母音', '口を縦に大きく開けて「アー」。'),
    ('ɔː', '長い母音', '口を縦に開け、唇を少し丸めて「オー」。'),
    ('eɪ', '二重母音', '「エイ」。エからイへすべらせる。'),
    ('aɪ', '二重母音', '「アイ」。アを強めに。'),
    ('ɔɪ', '二重母音', '「オイ」。オを強めに。'),
    ('aʊ', '二重母音', '「アウ」。アを強めに。'),
    ('oʊ', '二重母音', '「オウ」。「オー」とのばさずにウへ。'),
    ('ər', 'r のつく母音', '弱い「ア」を言いながら、舌先を丸めて奥へ。'),
    ('ɜːr', 'r のつく母音', '舌先を丸めたまま、のばして「アー」。'),
    ('p', 'はじく音', '唇を閉じて、息だけで「プッ」とはじく。'),
    ('b', 'はじく音', '唇を閉じて、声を出しながらはじく。'),
    ('t', 'はじく音', '舌先を上の歯ぐきにつけて、息だけではじく。'),
    ('d', 'はじく音', '舌先を上の歯ぐきにつけて、声を出しながらはじく。'),
    ('k', 'はじく音', '舌の奥を上あごにつけて、息だけではじく。'),
    ('ɡ', 'はじく音', '舌の奥を上あごにつけて、声を出しながらはじく。'),
    ('f', 'こする音', '上の歯を下くちびるに軽く当てて、息を出す。'),
    ('v', 'こする音', '上の歯を下くちびるに軽く当てて、声を出す。'),
    ('θ', 'こする音', '舌先を上の歯に軽く当てて、息を出す。'),
    ('ð', 'こする音', '舌先を上の歯に軽く当てて、声を出す。'),
    ('s', 'こする音', '歯のすき間から「スー」と息。'),
    ('z', 'こする音', '歯のすき間から「ズー」と声。'),
    ('ʃ', 'こする音', '唇を丸めて「シュー」と息。'),
    ('h', 'こする音', 'のどから息だけの「ハ」。'),
    ('tʃ', 'こする音', '唇を丸めて「チ」。'),
    ('dʒ', 'こする音', '唇を丸めて「ヂ」。'),
    ('m', '鼻の音・そのほか', '唇を閉じて、鼻から「ム」。'),
    ('n', '鼻の音・そのほか', '舌先を上の歯ぐきにつけて、鼻から「ヌ」。'),
    ('ŋ', '鼻の音・そのほか', '舌の奥を上あごにつけて、鼻から「ン」。'),
    ('l', '鼻の音・そのほか', '舌先を上の歯ぐきにつけたまま声を出す。'),
    ('r', '鼻の音・そのほか', '舌先をどこにもつけず、丸めて奥へ引く。'),
    ('w', '鼻の音・そのほか', '唇を丸めて前に出してから、次の音へ。'),
    ('j', '鼻の音・そのほか', '「ヤ・ユ・ヨ」の始まりの音。'),
]
ORDER = {s: n for n, (s, _, _) in enumerate(HINTS)}


# 口の形（絵にするための目安）。母音 o=開き(0-3) w=横の広さ(0-2) r=丸め。二重母音は a→b。子音は形の種類と声の有無。
V = lambda o, w, r=0: {'k': 'v', 'o': o, 'w': w, 'r': r}
MOUTH = {
    'iː': V(0.3, 2), 'ɪ': V(0.8, 1.3), 'e': V(1.2, 1.4), 'æ': V(2.2, 2), 'ʌ': V(1.3, 1), 'ʊ': V(0.8, 0.6, 1),
    'ə': V(0.9, 1), 'i': V(0.5, 1.6), 'u': V(0.6, 0.5, 1), 'uː': V(0.4, 0.3, 1), 'ɑː': V(3, 1), 'ɔː': V(2.4, 0.6, 1),
    'ər': V(0.9, 0.7, 1), 'ɜːr': V(1, 0.7, 1),
    'eɪ': {'k': 'd', 'a': V(1.2, 1.4), 'b': V(0.6, 1.4)}, 'aɪ': {'k': 'd', 'a': V(2.8, 1.2), 'b': V(0.7, 1.4)},
    'ɔɪ': {'k': 'd', 'a': V(2.2, 0.6, 1), 'b': V(0.7, 1.4)}, 'aʊ': {'k': 'd', 'a': V(2.8, 1.2), 'b': V(0.7, 0.5, 1)},
    'oʊ': {'k': 'd', 'a': V(1.8, 0.7, 1), 'b': V(0.6, 0.4, 1)},
}
CONS = {'p': ('lips', 0), 'b': ('lips', 1), 'm': ('lips', 1), 'f': ('teeth', 0), 'v': ('teeth', 1), 'θ': ('tongue', 0), 'ð': ('tongue', 1),
        'ʃ': ('round', 0), 'tʃ': ('round', 0), 'dʒ': ('round', 1), 'w': ('round', 1), 'r': ('round', 1),
        't': ('tip', 0), 'd': ('tip', 1), 'n': ('tip', 1), 'l': ('tip', 1), 's': ('tip', 0), 'z': ('tip', 1),
        'k': ('back', 0), 'ɡ': ('back', 1), 'ŋ': ('back', 1), 'h': ('open', 0), 'j': ('open', 1)}
# tip＝舌先を上の歯ぐきへ上げる（絵では舌先が上がって見える）、back＝舌の奥を上げる（前からは舌先が下に見える）
FAMILY = {'前の母音': ['iː', 'ɪ', 'e', 'æ', 'i'], '真ん中の母音': ['ʌ', 'ə', 'ər', 'ɜːr'], '丸い母音': ['ʊ', 'u', 'uː', 'ɔː', 'ɑː'],
          '二重母音': ['eɪ', 'aɪ', 'ɔɪ', 'aʊ', 'oʊ']}
COLOR = {'前の母音': 'vf', '真ん中の母音': 'vc', '丸い母音': 'vb', '二重母音': 'vd'}


def look(t):
    if t in CONS:
        k, v = CONS[t]
        return {'k': k, 'v': v}, 'cs'
    fam = next(f for f, xs in FAMILY.items() if t in xs)
    return MOUTH[t], COLOR[fam]


def tokens(ipa):
    """[(記号, 文字の位置, 強勢があるか)]。強勢記号は記号として数えない。"""
    s = ipa.replace('g', 'ɡ')
    raw, i = [], 0
    while i < len(s):
        for m in MULTI:
            if s.startswith(m, i):
                raw.append((m, i)); i += len(m); break
        else:
            c = s[i]
            if c in 'ˈˌ':
                raw.append((c, i))
            elif c.isalpha() or c in 'ʃʒθðŋæɑɒɔəɛɜɪʊʌ':
                raw.append((c, i))
            i += 1
    nvow = sum(1 for t, _ in raw if t[0] in VOWEL_START)
    out = []
    for k, (t, p) in enumerate(raw):
        if t in 'ˈˌ':
            continue
        st = nvow <= 1
        for b in range(k - 1, -1, -1):          # 前にたどって、母音より先に強勢記号があれば強勢あり
            if raw[b][0] == 'ˈ':
                st = True; break
            if raw[b][0][0] in VOWEL_START:
                break
        if t[0] in VOWEL_START:                 # 母音は、その母音の音節の頭に強勢記号があるか
            st = nvow <= 1
            for b in range(k - 1, -1, -1):
                if raw[b][0] == 'ˈ':
                    st = True; break
                if raw[b][0][0] in VOWEL_START:
                    break
        out.append((t, p, st, k == 0 or raw[k - 1][0] in 'ˈˌ' and k == 1))
    return out


def build(L):
    cands = {}
    for wi, w in enumerate(L.get('words', [])):
        body = w['ipa'].strip().strip('/')
        seen = set()
        for t, p, st, head in tokens(body):
            if t in seen:
                continue
            seen.add(t)
            cands.setdefault(t, []).append((0, not st, not head, len(body), {'w': wi, 'en': w['w'], 'pre': body[:p], 'hit': body[p:p + len(t)], 'post': body[p + len(t):]}))
    for li, x in enumerate(L.get('lines', [])):
        ws = x['ipa'].strip().strip('/').split(' ')
        en = x['en'].split(' ')
        for j, body in enumerate(ws):
            b = body.strip(',.!?:;…()"')
            off = body.index(b) if b else 0
            for t, p, st, head in tokens(b):
                if t in ORDER and not any(c[0] == 0 for c in cands.get(t, [])):
                    word = en[j].strip(',.!?:;…"') if j < len(en) else ''
                    cands.setdefault(t, []).append((1, not st, not head, len(b), {'line': li, 'j': j, 'en': word, 'pre': b[:p], 'hit': b[p:p + len(t)], 'post': b[p + len(t):]}))
    out = []
    for t in sorted(cands, key=lambda t: ORDER.get(t, 999)):
        if t not in ORDER:
            print('説明のない記号:', t); continue
        _, g, hint = HINTS[ORDER[t]]
        ex, used = [], set()
        for c in sorted(cands[t], key=lambda c: c[:4]):
            key = c[4]['en'].lower()
            if key in used:
                continue
            used.add(key); ex.append(c[4])
            if len(ex) == 3:
                break
        m, c = look(t)
        out.append({'s': t, 'g': g, 'hint': hint, 'm': m, 'c': c, 'ex': ex})
    return out


if __name__ == '__main__':
    d = sys.argv[1]
    p = os.path.join(d, 'lesson.json')
    L = json.load(open(p, encoding='utf-8'))
    L['symbols'] = build(L)
    L['symbolsNote'] = '口の絵を触ると、その音が入った単語が流れます。色は音のなかま、絵は口の形の目安です。'
    for pr in L.get('pairs', []):                     # くらべっこ：くらべる音に印をつける
        sa, sb = [x.strip() for x in pr['s'].split('と')]
        for side, sym in (('a', sa), ('b', sb)):
            body = pr[side]['ipa'].strip().strip('/')
            hit = next(((t, q) for t, q, *_ in tokens(body) if t == sym), None)
            if hit:
                t, q = hit
                pr[side].update(pre=body[:q], hit=body[q:q + len(t)], post=body[q + len(t):])
            else:
                print('印がつけられない:', pr[side]['w'], sym)
    json.dump(L, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for s in L['symbols']:
        print(s['g'], s['s'], [e['en'] + ('(会話)' if 'line' in e else '') for e in s['ex']])
