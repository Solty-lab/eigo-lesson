import json,sys
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from segs import segs
D='/mnt/project-files/english-ipa/site/lessons/lesson-01/'
L=[
("ren","Robo, come here! I woke up early, before dawn, because I had an exciting dream.","/ˈroʊboʊ, ˈkʌm ˈhɪr! aɪ ˈwoʊk ˈʌp ˈɜːrli, bɪˈfɔːr ˈdɔːn, bɪˈkɔːz aɪ ˈhæd ən ɪkˈsaɪtɪŋ ˈdriːm./","ロボ、来て！夜明け前に早起きしちゃった。ワクワクする夢を見たから。"),
("robo","Beep! May I ask a question? What was the dream about?","/ˈbiːp! meɪ aɪ ˈæsk ə ˈkwestʃən? ˈwʌt wəz ðə ˈdriːm əˈbaʊt?/","ピッ！質問してもいいですか？どんな夢でしたか？"),
("ren","I was a fish in a red coat. I could fly fast around the Earth!","/aɪ wəz ə ˈfɪʃ ɪn ə ˈred ˈkoʊt. aɪ kəd ˈflaɪ ˈfæst əˈraʊnd ði ˈɜːrθ!/","赤いコートを着た魚になってたの。地球のまわりを速く飛べたんだ！"),
("mochi","A fish? Meow! I always believe in fish.","/ə ˈfɪʃ? miˈaʊ! aɪ ˈɔːlweɪz bɪˈliːv ɪn ˈfɪʃ./","魚？ニャー！いつだって魚を信じてるニャ。"),
("robo","Beep. I can't find any fish. I can only find a carrot and a cookie.","/ˈbiːp. aɪ ˈkænt ˈfaɪnd ˈeni ˈfɪʃ. aɪ kən ˈoʊnli ˈfaɪnd ə ˈkærət ən ə ˈkʊki./","ピッ。魚は見つかりません。見つかるのはニンジンとクッキーだけです。"),
("ren","Don't touch my cookie! It is my power for drawing.","/ˈdoʊnt ˈtʌtʃ maɪ ˈkʊki! ɪt ɪz maɪ ˈpaʊər fər ˈdrɔːɪŋ./","クッキーにさわらないで！お絵かきのパワーなんだから。"),
("robo","I am a camera. I do not eat. Say \"Cheese!\"","/aɪ əm ə ˈkæmərə. aɪ duː ˈnɑːt ˈiːt. ˈseɪ ˈtʃiːz!/","わたしはカメラです。食べません。はい、「チーズ！」"),
("mochi","Cheese? Where? I feel hungry. My plate is empty!","/ˈtʃiːz? ˈwer? aɪ ˈfiːl ˈhʌŋɡri. maɪ ˈpleɪt ɪz ˈempti!/","チーズ？どこ？おなかすいたニャ。お皿がからっぽ！"),
("ren","Okay, let's begin our adventure! We will find fruit, flowers, and fish.","/oʊˈkeɪ, ˈlets bɪˈɡɪn aʊər ədˈventʃər! wi wɪl ˈfaɪnd ˈfruːt, ˈflaʊərz, ən ˈfɪʃ./","よし、冒険を始めよう！果物と花と魚を見つけるぞ。"),
("robo","Question. Is fish free? Or is fish expensive?","/ˈkwestʃən. ɪz ˈfɪʃ ˈfriː? ɔːr ɪz ˈfɪʃ ɪkˈspensɪv?/","質問。魚はタダですか？それとも高いですか？"),
("mochi","Fish is free for me, because I am very cute.","/ˈfɪʃ ɪz ˈfriː fər ˈmiː, bɪˈkɔːz aɪ əm ˈveri ˈkjuːt./","魚はモチにはタダだニャ。だって、とってもかわいいから。"),
("ren","Look! That cloud is a different color. It is yellow!","/ˈlʊk! ðæt ˈklaʊd ɪz ə ˈdɪfərənt ˈkʌlər. ɪt ɪz ˈjeloʊ!/","見て！あの雲、ちがう色だよ。黄色い！"),
("robo","Checking... I decide: it is a cheese cloud.","/ˈtʃekɪŋ... aɪ dɪˈsaɪd: ɪt ɪz ə ˈtʃiːz ˈklaʊd./","確認中…決定しました。あれはチーズ雲です。"),
("mochi","What a delight! Can I eat it?","/ˈwʌt ə dɪˈlaɪt! kən aɪ ˈiːt ɪt?/","なんてうれしい！食べていい？"),
("ren","No, you can't. But I can draw it. I have drawing ability!","/ˈnoʊ, ju ˈkænt. bət aɪ kən ˈdrɔː ɪt. aɪ ˈhæv ˈdrɔːɪŋ əˈbɪləti!/","だめ！でも描くことはできる。絵の才能があるんだから！"),
("robo","Answer accepted. Your picture is dynamic. It will dazzle the world!","/ˈænsər əkˈseptɪd. jʊr ˈpɪktʃər ɪz daɪˈnæmɪk. ɪt wɪl ˈdæzəl ðə ˈwɜːrld!/","答えを受け付けました。あなたの絵は力強い。世界をあっと言わせるでしょう！"),
("mochi","Then draw eight fish for me. It is my destiny.","/ˈðen ˈdrɔː ˈeɪt ˈfɪʃ fər ˈmiː. ɪt ɪz maɪ ˈdestəni./","じゃあ魚を8匹描いてニャ。それがモチの運命ニャ。"),
("ren","That's easy! This is so much fun. Let's be friends forever!","/ˈðæts ˈiːzi! ˈðɪs ɪz ˈsoʊ ˈmʌtʃ ˈfʌn. ˈlets bi ˈfrendz fərˈevər!/","かんたん！すっごく楽しい。ずっと友だちでいよう！"),
("robo","Mission achieved! We will become the best team. Beep beep!","/ˈmɪʃən əˈtʃiːvd! wi wɪl bɪˈkʌm ðə ˈbest ˈtiːm. ˈbiːp ˈbiːp!/","ミッション達成！最高のチームになります。ピッピッ！"),
("mochi","Good. Now I will enjoy my nap by the window. Zzz...","/ˈɡʊd. ˈnaʊ aɪ wɪl ɪnˈdʒɔɪ maɪ ˈnæp baɪ ðə ˈwɪndoʊ. (zzz…)/","よろしい。じゃ、窓のそばでお昼寝を楽しむニャ。グー…"),
]
W="""Ask|/æsk/|æ-s-k
Answer|/ˈænsər/|æ-n-s-ər
About|/əˈbaʊt/|ə-b-aʊ-t
Always|/ˈɔːlweɪz/|ɔː-l-w-eɪ-z
Ability|/əˈbɪləti/|ə-b-ɪ-l-ə-t-i
Accept|/əkˈsept/|ə-k-s-e-p-t
Achieve|/əˈtʃiːv/|ə-tʃ-iː-v
Adventure|/ədˈventʃər/|ə-d-v-e-n-tʃ-ər
Be|/biː/|b-iː
But|/bʌt/|b-ʌ-t
By|/baɪ/|b-aɪ
Because|/bɪˈkɔːz/|b-ɪ-k-ɔː-z
Before|/bɪˈfɔːr/|b-ɪ-f-ɔː-r
Begin|/bɪˈɡɪn/|b-ɪ-ɡ-ɪ-n
Believe|/bɪˈliːv/|b-ɪ-l-iː-v
Become|/bɪˈkʌm/|b-ɪ-k-ʌ-m
Cookie|/ˈkʊki/|k-ʊ-k-i
Carrot|/ˈkærət/|k-æ-r-ə-t
Cheese|/tʃiːz/|tʃ-iː-z
Cloud|/klaʊd/|k-l-aʊ-d
Camera|/ˈkæmərə/|k-æ-m-ə-r-ə
Coat|/koʊt/|k-oʊ-t
Color|/ˈkʌlər/|k-ʌ-l-ər
Come|/kʌm/|k-ʌ-m
Destiny|/ˈdestəni/|d-e-s-t-ə-n-i
Dynamic|/daɪˈnæmɪk/|d-aɪ-n-æ-m-ɪ-k
Dawn|/dɔːn/|d-ɔː-n
Delight|/dɪˈlaɪt/|d-ɪ-l-aɪ-t
Dazzle|/ˈdæzəl/|d-æ-z-ə-l
Dream|/driːm/|d-r-iː-m
Decide|/dɪˈsaɪd/|d-ɪ-s-aɪ-d
Different|/ˈdɪfərənt/|d-ɪ-f-ə-r-ə-n-t
Easy|/ˈiːzi/|iː-z-i
Eight|/eɪt/|eɪ-t
Enjoy|/ɪnˈdʒɔɪ/|ɪ-n-dʒ-ɔɪ
Earth|/ɜːrθ/|ɜːr-θ
Early|/ˈɜːrli/|ɜːr-l-i
Empty|/ˈempti/|e-m-p-t-i
Exciting|/ɪkˈsaɪtɪŋ/|ɪ-k-s-aɪ-t-ɪ-ŋ
Expensive|/ɪkˈspensɪv/|ɪ-k-s-p-e-n-s-ɪ-v
Fish|/fɪʃ/|f-ɪ-ʃ
Flower|/ˈflaʊər/|f-l-aʊ-ər
Fruit|/fruːt/|f-r-uː-t
Fun|/fʌn/|f-ʌ-n
Fast|/fæst/|f-æ-s-t
Free|/friː/|f-r-iː
Find|/faɪnd/|f-aɪ-n-d
Feel|/fiːl/|f-iː-l"""
P=[
("/æ/ と /ʌ/ のちがい","/æ/ は「エ」の口で「ア」と言う平たい音（ask, answer, fast, carrot, camera, dazzle）。/ʌ/ は口をあまり開けずに短く「ア」（but, come, color, fun, become）。fast と fun を交互に言うと差がわかります。"),
("あいまい母音 /ə/（シュワ）","力を抜いた弱い「ア」。アクセントのない所によく出ます（about, ability, adventure, carrot, camera）。about は「アバウト」ではなく、最初の ə はほとんど聞こえないくらい弱く言います。"),
("二重母音","/aʊ/（about, cloud, flower）、/eɪ/（eight, always）、/oʊ/（coat）、/ɔɪ/（enjoy）、/aɪ/（by, find）。coat は「コート」と伸ばさず「コウト」に近い動きです。"),
("r の母音 /ɜːr/ と /ər/","Earth, early は舌を少し奥に丸めたまま伸ばす音。「アース」と口を開けないのがコツです。answer, color, adventure の語尾 /ər/ はその弱い形です。"),
("θ と ð","Earth の /θ/ は舌先を歯に軽く当てて息だけ出す音（「ス」ではありません）。the, then, that の /ð/ は同じ形で声を出す音です。"),
("/tʃ/ と /dʒ/","cheese, achieve, adventure は /tʃ/（チ）。enjoy は /dʒ/（ヂ）。"),
("f と v、b と v","f/v は上の歯を下くちびるに当てる音（fish, free, feel / believe, very, forever）。believe には /b/ と /v/ が両方入っているので、くちびるの形の練習にぴったりです。"),
("l と r","l は舌先を上の歯ぐきにつける（cloud, color, flower, delight）。r は舌先をどこにもつけない（carrot, fruit, free, dream）。flower と fruit を続けて言う練習がおすすめです。"),
("長い /iː/ と短い /ɪ/","cheese, feel, easy（長くはっきり）と fish, begin, different（短くゆるく）。"),
("音のつながり","woke up は「ウォウカップ」、believe in は「ビリーヴィン」のようにつながります。can は文中で弱く /kən/、can't は強く /kænt/ なので、聞き分けのポイントになります。What a や eat it の t は、アメリカ英語では「ラ」に近い軽い音（ら行のような弾き音）になることが多いです。"),
("最後の子音に母音をつけない","dream は「ドリーム」ではなく /driːm/ で、m で口を閉じて終わります。find, cloud の d も同じです。"),
]
segN=segs(D+'dialogue_normal.mp3',0.6); segS=segs(D+'dialogue_slow.mp3',1.3); segW=segs(D+'words_48.mp3',1.0)
words=[dict(zip(('w','ipa','seg'),r.split('|'))) for r in W.splitlines()]
assert len(L)==len(segN)==len(segS)==20 and len(words)==len(segW)==48, (len(segN),len(segS),len(segW))
lesson={
 "id":"lesson-01","no":1,
 "title":"レンとロボとモチ：チーズ雲",
 "subtitle":"ノート「My Dictionary」A〜Fの48語を全部使った会話",
 "intro":"親子で役を分けて読んでみてください。まず英語を隠して音だけで聞き、次にIPAを見ながらまねすると、耳と口の両方の練習になります。",
 "ipaNote":"発音記号はアメリカ英語（General American）。日本の辞書でよく使う書き方に合わせて、r の音は /r/、アクセントは /ˈ/ で示しています。",
 "characters":[
  {"key":"ren","en":"Ren","ja":"レン","desc":"絵が大好き"},
  {"key":"robo","en":"Robo","ja":"ロボ","desc":"しゃべるカメラロボット"},
  {"key":"mochi","en":"Mochi","ja":"モチ","desc":"くいしん坊のネコ"}],
 "audio":{
  "normal":{"file":"dialogue_normal.mp3","label":"ふつうの速さ","segs":segN},
  "slow":{"file":"dialogue_slow.mp3","label":"ゆっくり","segs":segS},
  "words":{"file":"words_48.mp3","label":"単語48語","segs":segW}},
 "lines":[{"who":w,"en":e,"ipa":i,"ja":j} for w,e,i,j in L],
 "wordsTitle":"ノートの48語",
 "wordsNote":"ノートと同じように、音ごとに「-」で区切った列もつけています。",
 "words":words,
 "points":[{"t":t,"d":d} for t,d in P],
 "notesTitle":"お子さんのノートについて",
 "notesLead":"ノートのIPAはとてもよく書けています。Ask, Answer, About, Always, Ability, Accept, Achieve, Adventure の区切り方は、辞書の発音とほぼ同じです。accept の cc が /k/ と /s/ の2つの音だと気づいているのは、すばらしいところです。",
 "notes":[
  {"t":"Achieve と Adventure","d":"写真では /tʃ/ が「ts」のようにも見えました。正しい記号は /tʃ/（t と ʃ をくっつけた形）です。読み取りちがいかもしれません。"},
  {"t":"例文の IPA","d":"/drɔːɪŋ/, /əˈbɪləti/, /ɡɑːd/（アメリカ英語）はそのとおりです。from は強く言うと /frʌm/、普段の会話では弱く /frəm/ になることが多いです。am も文の中では弱く /əm/ になりやすいです。"},
  {"t":"例文の英語","d":"「I am given drawing ability from God!」は気持ちが伝わる文です。もう少し自然にするなら「I was given drawing ability by God!」（B のページの by を使えます）や「God gave me a gift for drawing!」があります。"}],
 "caveats":[
  "発音記号は音声合成用の発音辞書（espeak）の結果と照らし合わせました。辞書によって書き方がちがう語があります。例：because /bɪˈkʌz/、enjoy /enˈdʒɔɪ/、exciting /ekˈsaɪtɪŋ/、camera /ˈkæmrə/、different /ˈdɪfrənt/、always /ˈɑːlweɪz/、dawn /dɑːn/。どれも実際に使われる発音です。",
  "e は /ɛ/、r は /ɹ/、/ər/ は /ɚ/ と書く辞書もあります。記号がちがうだけで、同じ音です。",
  "音声はオープンソースの音声合成（Kokoro）で作った機械の声で、人の耳では確かめていません。イントネーションや一部の発音が不自然な所があるかもしれないので、気になる単語は辞書アプリの音声でも確かめてください。",
  "1行ずつ・1語ずつの再生は、音声の無音の部分を機械で見つけて区切っています。区切りが少しずれている所があるかもしれません。"]
}
json.dump(lesson,open(D+'lesson.json','w'),ensure_ascii=False,indent=1)
json.dump({"lessons":[{"id":"lesson-01","no":1,"title":lesson["title"],"subtitle":lesson["subtitle"],"date":"2026-12-13","path":"lessons/lesson-01/","tags":["A〜F","48語","会話20行"]}]},open('/mnt/project-files/english-ipa/site/lessons/lessons.json','w'),ensure_ascii=False,indent=1)
print("ok")
