"""会話の中での実際の出し方の印（lesson.json の lines[].cs）を、発音記号から自動でつけるスクリプト。
使い方: python3 -I tools/connected.py lessons/lesson-01
1語ごとに、空白で区切った印を入れる（英文・発音記号の語の数と同じ）。
  lk : 次の語とつなげる（語の終わりが子音で、次が母音。間に句読点なし）    例 woke‿up, believe‿in
  fl : 語の終わりの t が軽い「ラ」のようになる（母音か r のあとの t で、次が母音）  例 What a, eat it
  el : 語の終わりの破裂音（p b t d k g）を止めるだけで、はっきり出さない（次が子音、または句読点の前）  例 can't find, best team
  as : 強く読む語の頭の p t k は、息が先に出て、声はあとから   例 come, touch, team
  br : ここで息つぎ（句読点の所）。それまでは息を止めずに吐き続ける
アメリカ英語のふつうの速さでよく起きることの目安で、いつも必ずそうなるわけではない。
"""
import json, os, re, sys

VOW = set('aeiouæɑɒɔəɛɜɪʊʌᵻ')
STOPS = set('ptkbdɡg')
PUNCT = ',.!?:;…)"'


def core(w):
    return re.sub(r'[ˈˌ' + re.escape(PUNCT) + r'(/]', '', w)


def marks(ipa):
    ws = ipa.strip().strip('/').split(' ')
    out = []
    for j, w in enumerate(ws):
        f = []
        c = core(w)
        pa = bool(re.search('[' + re.escape(PUNCT) + ']$', w.rstrip('/')))
        nx = core(ws[j + 1]) if j + 1 < len(ws) else ''
        last = c[-1:] if c else ''
        aff = c.endswith('tʃ') or c.endswith('dʒ')
        if w.lstrip('(').startswith('ˈ') and c[:1] in 'ptk':
            f.append('as')
        if pa:
            f.append('br')
            if last in STOPS and not aff:
                f.append('el')
        elif nx:
            if last and last not in VOW and last not in 'ː' and nx[:1] in VOW:
                f.append('lk')
                if last == 't' and len(c) > 1 and (c[-2] in VOW or c[-2] in 'ːr'):
                    f.append('fl')
            elif last in STOPS and not aff and nx[:1] not in VOW:
                f.append('el')
        out.append(' '.join(f))
    return out


if __name__ == '__main__':
    d = sys.argv[1]
    p = os.path.join(d, 'lesson.json')
    L = json.load(open(p, encoding='utf-8'))
    for x in L['lines']:
        x['cs'] = marks(x['ipa'])
        en = x['en'].split(' ')
        print(' '.join(f'{w}[{m}]' if m else w for w, m in zip(en, x['cs'])))
    L['csNote'] = '‿ つなげる　薄い字 止めるだけ（はっきり出さない）　緑の波線 軽い「ラ」　ʰ 息が先、声はあと　∨ 息つぎ（そこまでは息を吐き続ける）'
    json.dump(L, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
