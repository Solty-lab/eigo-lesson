"""Build one self-contained HTML file (all lessons, audio embedded) for opening without any account.
Usage: python3 -I build_offline.py   -> writes ../offline/英会話レッスン.html
Content is written as plain HTML so it is readable even where scripts do not run;
the script only adds view switching and line-by-line playback."""
import base64, html, json, os, re, subprocess, tempfile

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(SITE, 'offline')
e = lambda s: html.escape(str(s if s is not None else ''), quote=True)


def audio_b64(path):
    # 48 kbps mono CBR keeps the file small; speech stays clear. Timings are unchanged.
    with tempfile.TemporaryDirectory() as t:
        o = os.path.join(t, 'a.mp3')
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', path, '-ac', '1', '-ar', '24000',
                        '-codec:a', 'libmp3lame', '-b:a', '48k', o], check=True)
        return 'data:audio/mpeg;base64,' + base64.b64encode(open(o, 'rb').read()).decode()


def img_b64(path):
    return 'data:image/png;base64,' + base64.b64encode(open(path, 'rb').read()).decode()


PRNOTE = ''
PIPE = ''
HOWTO2 = ''
PAIRNOTE = ''
HOWTO = ''   # index.html の HOWTO をそのまま使う（main で読み込む）


def span_w(t):
    return ' '.join(f'<span class="w" data-j="{j}">{e(w)}</span>' for j, w in enumerate(str(t).split(' ')))


def cs_word(w, f):
    m = re.match(r'^([("“]*)(.*?)([,.!?:;…"”)]*)$', w)
    pre, core, post = m.groups() if m else ('', w, '')
    if not core:
        return e(w)
    if len(core) == 1:
        z = core
        Z = f'<span class="ff" title="軽い「ラ」">{e(z)}</span>' if 'fl' in f else f'<span class="fx" title="止めるだけ">{e(z)}</span>' if 'el' in f else e(z)
        return e(pre) + (f'<span class="fa">{Z}</span>' if 'as' in f else Z) + e(post)
    a, mid, z = core[0], core[1:-1], core[-1]
    A = f'<span class="fa">{e(a)}</span>' if 'as' in f else e(a)
    Z = f'<span class="ff" title="軽い「ラ」">{e(z)}</span>' if 'fl' in f else f'<span class="fx" title="止めるだけ">{e(z)}</span>' if 'el' in f else e(z)
    return e(pre) + A + e(mid) + Z + e(post)


def span_ln(en, ipa, cs=None):
    iw = re.sub(r'^/|/$', '', str(ipa).strip()).split(' ')
    cls = lambda j: '' if j >= len(iw) else (' st' if 'ˈ' in iw[j] else ' wk')
    fl = lambda j: (cs[j] if cs and j < len(cs) else '').split()
    enh = ' '.join(f'<span class="w{cls(j)}{" lk" if "lk" in fl(j) else ""}{" br" if "br" in fl(j) else ""}" data-j="{j}">{cs_word(w, fl(j))}</span>' for j, w in enumerate(str(en).split(' ')))
    iph = '/' + ' '.join(f'<span class="w{cls(j)}" data-j="{j}">{e(w)}</span>' for j, w in enumerate(iw)) + '/'
    return enh, iph


def span_ipa(t):
    m = re.match(r'^/(.*)/$', str(t).strip(), re.S)
    return '/' + span_w(m.group(1)) + '/' if m else span_w(t)

PLAY = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M5 3l12 7-12 7z" fill="currentColor"/></svg>'


def lesson_html(item, l):
    lid = e(item['id'])
    names = {c['key']: c for c in l.get('characters', [])}
    out = [f'<section class="view lesson" id="{lid}" data-lesson="{lid}">',
           '<header class="band"><div class="wrap"><a class="back" href="#home">← レッスン一覧</a><div class="lhead">',
           f'<div>レッスン {e(l.get("no"))}</div><h1>{e(l.get("title"))}</h1><p>{e(l.get("subtitle"))}</p><div class="cast">',
           ''.join(f'<span><i>{e(c["ja"])}</i> {e(c.get("desc"))}</span>' for c in l.get('characters', [])),
           '</div></div></div></header><main class="wrap">']
    au = l.get('audio', {})
    players = []
    if au:
        for k, a in au.items():
            if a.get('hidden'):
                continue
            src = audio_b64(os.path.join(SITE, item['path'], a['file']))
            segs = json.dumps(a.get('segs', []))
            wds = json.dumps(a.get('words'))
            players.append(f'<div><label>{e(a.get("label"))}</label><audio controls preload="metadata" data-kind="{e(k)}" '
                           f'data-label="{e(a.get("label"))}" data-segs="{e(segs)}" data-words="{e(wds)}" src="{src}"></audio></div>')
        for k, a in au.items():   # 画面に出さない音声（くらべっこ）
            if a.get('hidden'):
                out.append(f'<audio hidden preload="metadata" data-kind="{e(k)}" data-segs="{e(json.dumps(a.get("segs", [])))}" src="{audio_b64(os.path.join(SITE, item["path"], a["file"]))}"></audio>')
    pl = ('<div class="players">' + ''.join(players) + '</div>') if players else ''
    if l.get('lines'):
        out.append('<h2>会話</h2><section class="panel js-only"><div class="ctrls top"><button class="bigplay" data-all data-label="会話をぜんぶ聞く" aria-pressed="false">'
                   '<span class="i" aria-hidden="true">▶</span><span class="tx">会話をぜんぶ聞く</span></button><div class="seg" role="group" aria-label="はやさ">'
                   '<button data-speed="normal">ふつう</button><button data-speed="slow">ゆっくり</button></div></div>'
                   '<div class="ctrls practice"><span class="t">れんしゅう：</span><button class="pbtn" data-practice="mimic" aria-pressed="false">まねっこ</button>'
                   + ''.join(f'<button class="pbtn" data-practice="role" data-role="{e(c["key"])}" aria-pressed="false">{e(c["ja"])}役</button>' for c in l.get('characters', []))
                   + f'</div></section><p class="howto js-only">{HOWTO}</p>' + (f'<p class="legend">{e(l["csNote"])}</p>' if l.get('csNote') else '') + '<details class="tips"><summary>使い方・メモ・再生バー</summary>'
                   f'<p class="sub js-only">{HOWTO2}</p><p class="sub js-only">{PRNOTE}</p><p class="sub">{e(l.get("intro"))}</p><p class="sub">{e(l.get("ipaNote"))}</p>'
                   '<p class="sub">大きい字は強く、小さい字は弱く読む語です。</p>'
                   + (f'<p class="sub">とちゅうから聞きたいときは、この再生バーを使えます。</p>{pl}' if pl else '') + '</details><ol class="lines">')
        for i, x in enumerate(l['lines']):
            c = names.get(x['who'], {'en': x['who'], 'ja': ''})
            out.append(f'<li class="line" data-who="{e(x["who"])}"><button class="play js-only" data-line="{i}" aria-label="{i+1}行目を再生">{PLAY}</button>'
                       f'<div><div class="who {e(x["who"])}">{i+1}. {e(c["en"])}（{e(c["ja"])}）</div>'
                       f'<div class="en" lang="en" tabindex="0">{span_ln(x["en"], x["ipa"], x.get("cs"))[0]}</div><div class="ipa" tabindex="0">{span_ln(x["en"], x["ipa"], x.get("cs"))[1]}</div><div class="ja" tabindex="0">{e(x["ja"])}</div></div></li>')
        out.append('</ol>')
    elif pl:
        out.append(f'<section class="panel">{pl}</section>')
    if l.get('words'):
        out.append(f'<h2>{e(l.get("wordsTitle", "単語"))}</h2><p class="sub">{e(l.get("wordsNote"))} 単語のカードをタップすると音が出ます。</p>'
                   + ('<button class="midplay js-only" data-allw data-label="48語を順に聞く" aria-pressed="false"><span class="i" aria-hidden="true">▶</span> <span class="tx">48語を順に聞く</span></button>' if au.get('words') else '')
                   + '<div class="words">')
        last = ''
        for i, w in enumerate(l['words']):
            L = str(w['w'])[0].upper()
            if L != last:
                out.append(f'<div class="letter">{e(L)}</div>')
                last = L
            out.append(f'<button class="word" data-word="{i}" aria-label="{e(w["w"])}を再生"><b lang="en">{e(w["w"])}</b><span class="ipa">{e(w["ipa"])}</span><small>{e(w.get("seg"))}</small></button>')
        out.append('</div>')
    if l.get('breath'):
        BL = {'hold': '止める', 'burst': 'パッ', 'air': '息だけ', 'voice': '声', 'flow': '息', 'vflow': '声と息'}
        out.append(f'<h2>息の流れ</h2><p class="sub">{e(l.get("breathNote"))}</p><div class="bcards">')
        for c in l['breath']:
            out.append(f'<div class="bcard"><h3>{e(c["t"])}</h3><p class="cue">{e(c["cue"])}</p>')
            for r in c['rows']:
                src = f'data-seg="{r["seg"]}"' if r.get('seg') is not None else f'data-bl="{r["line"]},{r["j"][0]},{r["j"][1]}"'
                tl = ''.join(f'<i class="k-{k}" style="flex-grow:{ms}">{BL[k]}</i>' for k, ms in r['ph'])
                out.append(f'<button class="brow js-only" data-ph="{e(json.dumps(r["ph"]))}" {src} aria-label="{e(r["w"])} の息の流れを見る"><span class="bw"><span class="i" aria-hidden="true">▶</span>'
                           f'<b lang="en">{e(r["w"])}</b><small>{e(r.get("ja", ""))}</small></span>{PIPE}<span class="tl">{tl}<u></u></span><span class="say"></span></button>')
            out.append('</div>')
        out.append('</div>')
    if l.get('pairs'):
        def pc(p, k, side):
            x = p[side]
            ip = (e(x['pre']) + '<mark>' + e(x['hit']) + '</mark>' + e(x['post'])) if x.get('hit') else e(x['ipa'].strip('/'))
            return (f'<button class="pc" data-pr="{k}" data-side="{side}" aria-label="{e(x["w"])}（{e(x["ja"])}）を再生"><span class="pic" aria-hidden="true">{e(x["pic"])}</span>'
                    f'<b lang="en">{e(x["w"])}</b><span class="ipa">/{ip}/</span><small>{e(x["ja"])}</small></button>')
        out.append(f'<h2>くらべっこ</h2><p class="sub">{PAIRNOTE}</p><div class="pairs">' + ''.join(
            f'<div class="pair" data-p="{k}"><div class="ph">{e(p["s"])}</div>{pc(p, k, "a")}<button class="pq" data-q="{k}" aria-label="どっちかな（どちらかが流れます）">？</button>{pc(p, k, "b")}<p class="tip">{e(p["tip"])}</p></div>'
            for k, p in enumerate(l['pairs'])) + '</div>')
    if l.get('symbols'):
        out.append(f'<h2>音のかたち</h2><p class="sub">{e(l.get("symbolsNote"))}</p>')
        syl = l['symbols']
        att = lambda x: f'data-word="{x["w"]}"' if 'w' in x else f'data-lw="{x["line"]},{x["j"]}"'
        panels, chips, last = [], [], ''
        for k, y in enumerate(syl):
            ex = y.get('ex', []); br = y.get('br', [0, '']); sv = y.get('sv', {})
            exs = ''.join(f'<button class="exw" {att(x)}><b lang="en">{e(x["en"])}</b> <span class="ipa">/{e(x["pre"])}<mark>{e(x["hit"])}</mark>{e(x["post"])}/</span></button>' for x in ex)
            panels.append(f'<div class="sti c-{e(y.get("c", "cs"))}" data-k="{k}"{" hidden" if k else ""}><p class="sts"><span class="ipa">{e(y["s"])}</span><span class="vb">{"声あり" if sv.get("v") else "声なし"}</span></p>'
                          f'<p class="fc"><span class="fk">意識</span><b>{e("・".join(y.get("focus", [])))}</b></p>'
                          f'<p class="brr"><span class="fk">息</span><span class="bm b{br[0]}" aria-label="息の量 {br[0]}"><i></i><i></i><i></i></span></p><div class="ex">{exs}</div>'
                          f'<details><summary>くわしく</summary><p class="hint">{e(y["hint"])}</p><p class="hint">息：{e(br[1])}</p></details></div>')
            if y['g'] != last:
                chips.append(('</div></div>' if last else '') + f'<div class="symg"><h3>{e(y["g"])}</h3><div class="syms">'); last = y['g']
            vw = ' data-vw' if '母音' in y['g'] else ''
            chips.append(f'<button class="symc c-{e(y.get("c", "cs"))}" data-k="{k}" data-s="{e(y["s"])}" data-sv="{e(json.dumps(sv, ensure_ascii=False))}" data-fn="{e(json.dumps(y.get("focus", []), ensure_ascii=False))}"{vw} '
                         f'{att(ex[0]) if ex else ""} aria-label="{e(y["s"])} の形を見て、{e(ex[0]["en"]) if ex else ""} を聞く"><span class="ipa">{e(y["s"])}</span></button>')
        if last:
            chips.append('</div></div>')
        out.append(f'<div class="stage"><div class="stv"></div><div class="stc">{"".join(panels)}</div></div><div class="chips">{"".join(chips)}</div>')
    if l.get('points'):
        out.append('<details class="more"><summary>発音のポイント（くわしい説明）</summary><ol class="points">' + ''.join(
            f'<li><b>{e(p["t"])}</b><span>{e(p["d"])}</span></li>' for p in l['points']) + '</ol></details>')
    if l.get('notes'):
        out.append(f'<details class="more"><summary>{e(l.get("notesTitle", "メモ"))}</summary><p class="sub">{e(l.get("notesLead"))}</p><ul class="notes">' + ''.join(
            f'<li><b>{e(p["t"])}</b><span>{e(p["d"])}</span></li>' for p in l['notes']) + '</ul></details>')
    if l.get('caveats'):
        out.append('<details class="more"><summary>正確さについて</summary><ul class="cav">' + ''.join(f'<li>{e(c)}</li>' for c in l['caveats']) + '</ul></details>')
    out.append('</main><footer class="wrap"><a href="#home">← レッスン一覧へもどる</a></footer></section>')
    return ''.join(out)


def main():
    idx = open(os.path.join(SITE, 'index.html'), encoding='utf-8').read()
    css = re.search(r'<style>(.*?)</style>', idx, re.S).group(1)
    hero = re.search(r'const HERO=`(.*?)`;', idx, re.S).group(1)
    global HOWTO
    HOWTO = re.search(r"const HOWTO='(.*?)';", idx, re.S).group(1)
    global PRNOTE, HOWTO2, PAIRNOTE, PIPE
    PIPE = re.search(r"const PIPE='(.*?)';", idx, re.S).group(1)
    PRNOTE = re.search(r"const PRNOTE='(.*?)';", idx, re.S).group(1)
    HOWTO2 = re.search(r"const HOWTO2='(.*?)';", idx, re.S).group(1)
    PAIRNOTE = re.search(r"const PAIRNOTE='(.*?)';", idx, re.S).group(1)
    follow = re.search(r'/\*FOLLOW\*/(.*?)/\*/FOLLOW\*/', idx, re.S).group(1)
    lst = sorted(json.load(open(os.path.join(SITE, 'lessons/lessons.json'), encoding='utf-8'))['lessons'], key=lambda x: x['no'])
    lessons = [(it, json.load(open(os.path.join(SITE, it['path'], 'lesson.json'), encoding='utf-8'))) for it in lst]
    cards = ''.join(f'<li><a class="lcard" href="#{e(it["id"])}"><span class="num">{e(it["no"])}</span><span><b>{e(it["title"])}</b>'
                    f'<small>{e(it.get("subtitle"))}</small><span class="tags">{"".join(f"<span>{e(t)}</span>" for t in it.get("tags", []))}</span></span></a></li>'
                    for it in lst)
    icon = img_b64(os.path.join(SITE, 'icon-180.png'))
    extra_css = '.js .view{display:none}.js .view.cur{display:block}.js-only{display:none}.js .play.js-only{display:grid}.js .ctrls.js-only{display:flex}.js .howto.js-only{display:block}.js .panel.js-only{display:block}.js .midplay.js-only{display:inline-flex}.js .brow.js-only{display:grid}.js .sub.js-only{display:block}html:not(.js) .line{grid-template-columns:minmax(0,1fr)}'
    doc = f'''<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>えいごレッスン</title>
<meta name="apple-mobile-web-app-title" content="えいごレッスン"><meta name="theme-color" content="#1f7ae0">
<link rel="apple-touch-icon" href="{icon}"><link rel="icon" type="image/png" href="{icon}">
<link href="https://fonts.googleapis.com/css2?family=M+PLUS+Rounded+1c:wght@400;700;800&family=Charis+SIL:wght@400;700&display=swap" rel="stylesheet">
<style>{css}{extra_css}</style></head><body>
<script>document.documentElement.classList.add('js')</script>
<section class="view" id="home"><header class="band"><div class="wrap"><div class="hero"><div><h1>親子の英会話レッスン</h1>
<p>会話を聞いて、IPA（発音記号）を見て、まねして言ってみよう。</p></div>{hero}</div></div></header>
<main class="wrap"><h2>レッスン一覧</h2><ul class="shelf">{cards}</ul>
<h2>使い方</h2><ol class="sub"><li>レッスンを選ぶ</li><li>文字はぼかしてあるので、まず▶で音だけを聞く</li><li>聞き取れたか、英文・発音記号・日本語訳をタッチして1つずつたしかめる</li><li>発音記号を見ながら、1行ずつまねして言う</li><li>「まねっこ」や「〇〇役」で、親子で役を分けて言ってみる</li></ol></main>
<footer class="wrap">発音記号はアメリカ英語。音声は機械の合成音です。</footer></section>
{''.join(lesson_html(it, l) for it, l in lessons)}
<script>{OFFLINE_JS.replace('/*FOLLOW_HERE*/', follow)}</script></body></html>'''
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, '英会話レッスン.html')
    open(p, 'w', encoding='utf-8').write(doc)
    print(p, round(os.path.getsize(p) / 1e6, 2), 'MB')


OFFLINE_JS = r'''{
const st={get(k,d){try{const v=localStorage.getItem('ipa-off:'+k);return v==null?d:JSON.parse(v)}catch(e){return d}},set(k,v){try{localStorage.setItem('ipa-off:'+k,JSON.stringify(v))}catch(e){}}};
const au=new Audio();let stopAt=0,raf=0,on=null;
/*FOLLOW_HERE*/
const fdc=new Map();
function flData(a){if(!fdc.has(a))fdc.set(a,{kind:a.dataset.kind,label:a.dataset.label,segs:JSON.parse(a.dataset.segs||'[]'),words:JSON.parse(a.dataset.words||'null')});return fdc.get(a)}
const prAudio=()=>au,prKind=()=>st.get('speed','normal'),prBefore=()=>stop();
function prData(k,root){const p=root.querySelector('audio[data-kind="'+k+'"]');if(!p)return null;const d=flData(p);return{src:p.src,segs:d.segs,words:d.words}}
function stop(){if(PR.on)prStop();rgStop();au.pause();cancelAnimationFrame(raf);if(on)on.classList.remove('on');on=null;if(FL.au===au)flEnd()}
function tick(){if(au.currentTime>=stopAt||au.paused){stop();return}raf=requestAnimationFrame(tick)}
function cur(){return document.querySelector('.view.cur')}
async function play(kind,i,el){const v=cur();const p=v&&v.querySelector('audio[data-kind="'+kind+'"]');if(!p)return;
 const segs=JSON.parse(p.dataset.segs||'[]');if(!segs[i])return;const same=on===el&&!au.paused;stop();if(same)return;
 v.querySelectorAll('audio').forEach(a=>a.pause());if(au.src!==p.src)au.src=p.src;stopAt=segs[i][1];on=el;el.classList.add('on');
 try{au.currentTime=segs[i][0];await au.play();raf=requestAnimationFrame(tick);if(kind!=='words')flStart(au,flData(p),v,false,i)}catch(e){stop()}}
function show(){const sp=st.get('speed','normal');document.querySelectorAll('[data-speed]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.speed===sp))}
function route(){stop();flEnd();document.querySelectorAll('audio').forEach(a=>a.pause());const id=location.hash.slice(1);let v=id&&document.getElementById(id);
 if(!v||!v.classList.contains('view'))v=document.getElementById('home');document.querySelectorAll('.view').forEach(x=>x.classList.toggle('cur',x===v));window.scrollTo(0,0)}
function toggleLine(li){const t=[...li.querySelectorAll('.en,.ipa,.ja')];const all=t.every(x=>x.classList.contains('clear'));t.forEach(x=>x.classList.toggle('clear',!all))}
function textTap(ev){const el=ev.target.closest('.line .en,.line .ipa,.line .ja');if(el){el.classList.toggle('clear');return true}
 const w=ev.target.closest('.line .who');if(w){toggleLine(w.closest('.line'));return true}return false}
document.addEventListener('keydown',ev=>{if((ev.key==='Enter'||ev.key===' ')&&ev.target.matches&&ev.target.matches('.line .en,.line .ipa,.line .ja')){ev.preventDefault();ev.target.classList.toggle('clear')}});
document.addEventListener('click',ev=>{if(textTap(ev))return;const b=ev.target.closest('[data-line],[data-word],[data-speed]');if(!b)return;
 if(b.dataset.speed){st.set('speed',b.dataset.speed);show();return}
 if(b.dataset.line!=null)play(st.get('speed','normal'),+b.dataset.line,b.closest('.line'));else play('words',+b.dataset.word,b)});
document.addEventListener('play',ev=>{if(ev.target.tagName==='AUDIO'){stop();document.querySelectorAll('audio').forEach(a=>{if(a!==ev.target)a.pause()})}},true);
addEventListener('hashchange',route);fillMouths(document);show();route();
}'''

if __name__ == '__main__':
    main()
