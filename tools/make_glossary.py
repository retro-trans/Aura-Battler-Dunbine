import json,re
# id|jp|English full|short|gender|role, voice|source   sources: W=en.wikipedia Aura_Battler_Dunbine, J=ja.wikipedia 聖戦士ダンバイン, G=game text, S=series knowledge (no page checked), R=own romanisation
C='''1|ショウ・ザマ|Sho Zama|Sho|m|18, Japanese holy warrior. Hot-blooded, blunt, young casual speech|W J
2|マーベル・フローズン|Marvel Frozen|Marvel|f|18, Texan holy warrior. Calm, principled, frank|W J
3|ニー・ギブン|Nie Givun|Nie|m|23, heir of House Givun, captain of the Zelana. Serious, impatient, leaderly|W J
4|キーン・キッス|Keen Kiss|Keen|f|16, pilot. Cheerful, lively|W J
5|ロムン・ギブン|Romun Givun|Romun|m|46, lord, Nie's father. Shrewd, courteous|J R
6|ドワ・グロウ|Dwa Glow|Dwa|m|Zelana helmsman. Plain-spoken crewman|J S
7|ドルプル・ギロン|Dolpul Giron|Dolpul|m|Zelana engineer. Practical|J S
8|ホン・ワン|Hon Wan|Hon|?|Garou Ran scout serving the Givuns|J
9|ドレイク・ルフト|Drake Luft|Drake|m|43, lord then king of A, chief antagonist. Bold, calculating, weighty formal speech. Retainers call him "my lord"|W J
a|リムル・ルフト|Rimul Luft|Rimul|f|17, Drake's daughter, loves Nie. Sheltered, wilful, polite|W J
b|ルーザ・ルフト|Luza Luft|Luza|f|38, Drake's wife. Proud, cutting, cruel|W J
c|バーン・バニングス|Burne Bannings|Burne|m|23, Drake's knight commander. Proud, stiff military speech|W J
d|黒騎士|Black Knight|Black Knight|m|Masked Burne. Hate-filled, theatrical. Do not reveal identity where the text hides it|W J
e|ガラリア・ニャムヒー|Garalia Nyamhee|Garalia|f|21, Drake knight. Hungry for glory, sharp soldierly speech|W J
f|ショット・ウェポン|Shott Weapon|Shott|m|28, Californian inventor of Aura Machines. Cool, sardonic|W J
10|ゼット・ライト|Zet Light|Zet|m|American engineer. Blunt craftsman|J R
11|トッド・ギネス|Todd Guinness|Todd|m|23, Bostonian holy warrior. Breezy, cocky, slangy|W J
12|トカマク・ロブスキー|Tokamak Robsky|Tokamak|m|22, ex-soldier from Kharkov, holy warrior. Easygoing|J S
13|ミュージィ・ポー|Musy Poe|Musy|f|Rimul's music tutor turned warrior, devoted to Shott|J R
14|ジェリル・クチビ|Jeryll Coochibie|Jeryll|f|22, Irish rock singer, holy warrior. Violent, coarse, mocking|W J
15|アレン・ブレディ|Allen Brady|Allen|m|US Air Force pilot, holy warrior. Overconfident, relaxed|J R
16|フェイ・チェンカ|Fei Chenka|Fei|m|Chinese actor, holy warrior. Level-headed, slightly affected|J G
17|ミズル・ズロム|Mizuru Zurom|Mizuru|m|Drake officer, ship captain|J S
18|ドレイク兵|Drake Soldier|Drake Soldier|?|soldier|G
19|シーラ・ラパーナ|Ciela Lapana|Ciela|f|17, queen of Na. Dignified, regal, resolute|W J
1a|カワッセ・グー|Kawasse Goo|Kawasse|m|Ciela's retainer, captain of the Gran-Garan. Loyal, formal|J S
1b|ナの国兵士|Na Soldier|Na Soldier|?|soldier|G
1c|ピネガン・ハンム|Pinegan Humm|Pinegan|m|King of Mi, Elle's father|J
1d|エレ・ハンム|Elle Humm|Elle|f|13, princess of Mi, later queen of Rau, psychic. Gentle, earnest|W J
1e|パットフット・ハンム|Patfoot Humm|Patfoot|f|Queen of Mi, Phaezon's daughter|J R
1f|ミの国兵士|Mi Soldier|Mi Soldier|?|soldier|G
20|フォイゾン・ゴウ|Phaezon Gow|Phaezon|m|Old king of Rau. Martial, upright, "washi" speech: weighty|W J
21|エイブ・タマリ|Eib Tamari|Eib|m|Phaezon's retainer, ship captain. Gruff elder|J S
22|ナブロの隊長|Nabro Captain|Nabro Captain|?|fort commander|G
23|プラドン|Pradon|Pradon|?|Rau retainer, chivalrous|J
24|ラウの国兵士|Rau Soldier|Rau Soldier|?|soldier|G
25|チャム・ファウ|Cham Huau|Cham|f|Mi Ferario, Sho's companion. Bratty, chatty, childish|W J
26|エル・フィノ|El Fino|El|f|Mi Ferario serving Ciela. Big-sisterly, rude|J
27|ベル・アール|Bell Ahl|Bell|f|Young Mi Ferario serving Ciela. Babyish crybaby|J S
28|シルキー・マウ|Silky Mau|Silky|f|E Ferario held by Drake to summon warriors. Soft, sorrowful|W J
29|ナックル・ビー|Knuckle Bee|Knuckle|f|E Ferario fallen among the Garou Ran. Coarse|J S
2a|ジャコバ・アオン|Jacoba Aon|Jacoba|f|Head of the Ferario. Haughty, archaic|J
2c|フラオン・エルフ|Fraon Elf|Fraon|m|King of A. Petty, arrogant, capricious|J
2d|イセル・ハレル|Isel Harel|Isel|?|officer of A, polite. Check scene for pronoun|G
2e|キャン・プット|Can Putt|Can|?|retainer of King Fraon|G
2f|アの国兵士|A Soldier|A Soldier|?|soldier of the Land of A|G
30|ビショット・ハッタ|Bishot Hate|Bishot|m|King of Ku. Affected dandy, smooth, polite|W J
31|ハラム・サドキン|Haram Sadkin|Haram|?|Ku officer|G
32|ベロー・フロン|Bello Fron|Bello|?|Ku officer, loyal to King Bishot|G
33|ガラミティ・マンガン|Garamity Mangan|Garamity|m|Leader of the Red Three Knights of Ku|J S
34|ダー|Da|Da|?|Red Three Knights|J
35|ニエット|Nyet|Nyet|?|Red Three Knights|J
36|クの国兵士|Ku Soldier|Ku Soldier|?|soldier|G
37|アメリカ大統領|US President|President|?|president|G
38|イギリス女王|Queen of England|British Queen|f|queen|J
39|ニジェンスキー|Nijinsky|Nijinsky|m|Soviet secretary, cunning|J
3a|ノルウェー大統領|Norwegian President|President|?|firm defender of citizens|J
3b|マグガバン|McGovern|McGovern|?|US officer|G
3c|ラナ・パーキンスン|Lana Parkinson|Lana|f|IBN staff, dealmaker|J S
3d|チャーリー・カミングス|Charlie Cummings|Charlie|m|IBN New Delhi staff|J S
3e|皆川三等海尉|Ensign Minagawa|Minagawa|m|Japanese officer, courteous|J S
3f|仕官|Officer|Officer|?||G
40|エンタープライズ艦長|Enterprise Captain|Captain|?||G
41|トルストール・チェシレンコ|Tolstol Cheshirenko|Tolstol|m|Soviet officer, gallant toward Elle|J
42|スコット艦長|Captain Scott|Scott|m|US carrier captain, bold|J S
43|司令官|Commander|Commander|?||G
44|書記長|General Secretary|Gen. Secretary|?||G
45|ギリシャ軍司令|Greek Commander|Greek Cmdr.|?||G
46|ジェット戦闘機パイロット|Jet Fighter Pilot|Pilot|?||G
47|ゴド・オン|Godo On|Godo|?|Garou Ran chief|J
48|シン・ドロ|Shin Dro|Shin Dro|?|Garou Ran leader|J
49|ガロウ・ラン男１|Garou Ran Man 1|Garou Ran 1|m|thug|G
4a|ガロウ・ラン男２|Garou Ran Man 2|Garou Ran 2|m|thug|G
4b|ガロウ・ラン男３|Garou Ran Man 3|Garou Ran 3|m|thug|G
4c|ボウ・ダトラ|Bow Datra|Bow|?|works at the machine hall of Ri (engineer reports)|G
4d|リの国兵士|Ri Soldier|Ri Soldier|?|soldier|G
4e|シュンジ・イザワ|Shunji Izawa|{N}|m|player, Earth-born king of Ri. Polite to elders and allies, plain and warm to friends|J G
4f|ガロウ・ラン女１|Garou Ran Woman 1|Garou Ran 1|f|thug|G
50|ガロウ・ラン女２|Garou Ran Woman 2|Garou Ran 2|f|thug|G
51|ガロウ・ラン女３|Garou Ran Woman 3|Garou Ran 3|f|thug|G
52|サーラ・ティップ|Sara Tip|Sara|f|Garou Ran spy of Ri. Frank, brash, irreverent|G
53|フィナ・エスティナ|Fina Estina|Fina|?|Mi Ferario with amnesia, the player's companion. Shy at first, polite, warms up. Use scene evidence for pronouns|G
54|ゴード・トルール|Ghord Trurl|Ghord|m|Wise king of Ri. Kind, dignified|G
55|オウエン・アグライト|Owen Aglight|Owen|?|Elder statesman of Ri. Very polite, old-fashioned|G
56|ザン・ブラス|Zan Brass|Zan|m|Knight commander of Ri. Folksy, wry veteran|G
57|レン・ブラス|Ren Brass|Ren|m|Zan's son, knight. Earnest, idealistic, polite|G
58|ラージャ・デスト|Raja Dest|Raja|?|knight|G
59|バラフ・クリエ|Baraf Crie|Baraf|?|knight|G
5a|ナラシ・ハモニ|Narasi Hamoni|Narasi|?|knight|G
5b|修羅|Shura|Shura|m|Masked knight (Sho). Vengeful. Do not reveal identity where hidden|J G
5c|ヴァルキリア|Valkyria|Valkyria|f|Masked woman knight (Garalia)|J G
5e|ドレイク軍エリート兵|Drake Elite Soldier|Elite Soldier|?||G
5f|クの国近衛兵|Ku Royal Guard|Ku Guard|?||G
60|「黒金の刃」騎士団兵|Black Blade Knight|Black Blade|?||G
61|ラウの国近衛兵|Rau Royal Guard|Rau Guard|?||G
62|シーラ・ラパーナ親衛隊|Ciela's Royal Guard|Ciela's Guard|?||G'''
T='''バイストン・ウェル=Byston Well;コモン/コモンの民/コモン人=the Common (world), Commons (people), a Common;ウォ・ランドン=Wa Landon;ボッブ・レッス=Bob Less;カ・オス=Ka Os;ワーラー・カーレン=Warra Carren;地上/地上界=Upper Earth ("the surface" only when it means ground level);地上人=Upper Earther (formal), someone from Upper Earth;聖戦士=holy warrior;騎士団=knights / order of knights;騎士団長=knight commander;御館様=my lord / his lordship;オーラ=Aura;オーラ力=Aura Power;霊力=spirit power;オーラ・マシン=Aura Machine;オーラ・バトラー=Aura Battler;オーラ・ボム=Aura Bomb;オーラ・シップ=Aura Ship;オーラ・ボンバー=Aura Bomber;オーラ・ファイター=Aura Fighter;オーラ・バトル・シップ=Aura Battle Ship;巨大戦艦=giant battleship;ウィング・キャリバー=Wing Caliber;グライ・ウィング=Gly Wing;オーラ・コンバーター/コンバーター=Aura Converter / converter;オーラ・バリア=Aura Barrier;オーラ増幅器=Aura Amplifier;オーラマルス=Aura Muscle;マルス=Muscle;オーラ・ロード=Aura Road;オーラの光=Aura light;ハイパー/ハイパー化=hyper / go hyper;フレイ・ボム=Flei Bomb;機械の館=Machine Hall;機体=machine, unit;開発=develop;フェラリオ=Ferario;エ・フェラリオ=E Ferario;ミ・フェラリオ=Mi Ferario;チ・フェラリオ=Chi Ferario;ガロウ・ラン=Garou Ran;強獣=Fierce Beast;飛竜/パンツァー・ドラグーン=wyvern / Panzer Dragoon;ガッター=Gatter;ギャラウー=Gyarawoo;ルグウ=Rugwu;グリムリー=Grimmrie;キマイラグ=Kimairag;ドラウゲン=Drowgen;アマゴローン=Amagoroon;ルーバック=Rubac;メット=Met (distance/length unit);リル=Lil (distance unit);ツォー=Zwo;語り部=storyteller;ギブン家=House Givun;ゼラーナ隊=the Zelana crew;黒金の刃騎士団=Order of the Black Blade;赤い三騎士=Red Three Knights;水牢=water prison;嵐の玉=Storm Orb;ＩＢＮ=IBN;家老=chief retainer;殿=Lord/Lady/Sir by rank (or drop);様=Lord/Lady/my lord;姫=Princess;カーロ・ギブン=Carlo Givun
#places
アの国/ア=Land of A (never a bare "A" in a sentence);リの国/リ=Land of Ri / Ri;ミの国/ミ=Mi;クの国/ク=Ku;ナの国/ナ=Na;ラウの国/ラウ=Rau;ケムの国/ケム=Kem;ラース・ワウ=Raas Wau;ドレイク城=Castle Drake;トルール城=Castle Trurl;エルフ城=Castle Elf;キロン城=Castle Kiron;タータラ城=Castle Tartara;ウロポロス城/ウロボロス城=Castle Ouroboros;ケミ城=Castle Kemi;アゲの町=town of Age;ギナの町=town of Gina;ビアンの町=town of Bian;アッサーブの森=Assarb Forest;ザラルの森=Zaral Forest;クリスタルの森=Crystal Forest;アカシャの森=Akasha Forest;ファンロンの森=Fanlon Forest;ロアドの森=Roado Forest;レッド・バーの砦=Fort Red Bar;ナブロの砦=Fort Nabro;クスタンガの丘=Kustanga Hill;ゲシュタルの谷=Geshtal Valley;カラカラの山岳地帯/カラカラ=Karakara Mountains / Karakara;リュカー山脈=Lycaw Mountains;ボンヤー山=Mt. Bonyar;ミラブロ山=Mt. Mirabro;イヌチャンマウンテン=Mt. Inuchan;マウンテンキャスウェル=Mt. Caswell;マウンテンボンレス=Mt. Bonless;マウンテンファラン=Mt. Faran;多島海=Sea of Isles;レンの海=Sea of Ren;ミヤランの海=Sea of Miyaran;オレグーの海=Sea of Oregu
#script terms
嵐の壁=Wall of Storms;月の森=Moon Forest;ナブロの砦=Fort Nabro;カラカラ山脈=Karakara Mountains;タール砂漠=Thar Desert;霧の谷=Valley of Mist;メニ・アイランド海=Many Island Sea;リアンの海岸=Rian coast;インテラン=Interan;オージ=Oji;スィー・ウィード=Sea Weed;防衛隊=Defense Force;海上防衛隊=Maritime Defense Force;皆川=Minagawa;エイブ艦長=Captain Eib;ハリコフ=Kharkov;モンロー=Monroe;カールビンソン=Carl Vinson;トリプラー=Tripler;カチューシャ=Katyusha;オーラ・クルーザー=Aura Cruiser;軽量オーラマルス=Light Aura Muscle;オーラ・ノズル=Aura Nozzle;オーラ・ノヴァ砲=Aura Nova Cannon;オーラ・ラム・ジェット=Aura Ram Jet;ルフトン=Lufton (weight unit);聖戦士伝説=Legend of the Holy Warriors
#machines
ダンバイン=Dunbine;ビルバイン=Billbine;サーバイン=Sirbine;ゼルバイン=Zerbine;ズワァース=Zwauth;ズワウス=Zwaus;ダーナ・オシー=Dana O'Shee;ボゾン=Bozon;ボチューン=Bochune;ボテューン=Botune;ゲド=Gedo;ドラムロ=Drumlo;ビランビー=Virunvee;レプラカーン=Leprechaun;ビアレス=Vierres;ライネック=Wryneck;バストール=Bastole;アルダム=Aldam;ギトール=Gitorl;ガドラム=Gadrum;ドロ=Dolo;グナン=Gnan;タンギー=Tangie;ガラバ=Gallaba;ブブリィ=Bubury;シュット=Schut;ミュー=Mue;バラウ=Barraw;フォウ=Fou;ズロン=Zlon;ジームルグ=Simurgh;ナムワン=Numwon;ゼラーナ=Zelana;ブル・ベガー=Bull-Beggar;グリムリー=Grimmrie;スプリガン=Spriggan;ウィル・ウィプス=Will-Wips;ゲア・ガリング=Gyre-Garing;グラン・ガラン=Gran-Garan;ゴラオン=Graon;ヨルムーンガント=Jormungand;コブラ=Cobra;ファントム=Phantom;イーグル=Eagle;パンツァー=Panzer'''
S={'W':'https://en.wikipedia.org/wiki/Aura_Battler_Dunbine','J':'https://ja.wikipedia.org/wiki/聖戦士ダンバイン','G':'game text','S':'series knowledge, no page checked','R':'own romanisation'}
chars=[]
for l in C.split('\n'):
    i,j,f,s,g,r,src=l.split('|'); chars.append(dict(id=int(i,16),jp=j,en=f,short=s,gender={'m':'male','f':'female','?':'unknown'}[g],notes=r,source=[S[x] for x in src.split()]))
terms=[]; cat='term'
for l in T.split('\n'):
    if l[0]=='#': cat=l[1:]; continue
    for x in l.split(';'): j,e=x.split('=',1); terms.append(dict(jp=j.split('/'),en=e,category=cat))
json.dump(dict(characters=chars,terms=terms,name_sources={'machines':'https://ja.wikipedia.org/wiki/オーラマシン for spellings printed there; others by own romanisation'}),open('work/glossary/glossary.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
o='CHARACTERS (id JP = English [short] gender; notes). Speaker ids 100+n are character n.\n'+'\n'.join(f"{c['id']} {c['jp']} = {c['en']} [{c['short']}] {c['gender'][0] if c['gender']!='unknown' else '?'}; {c['notes']}" for c in chars)+'\n\nTERMS\n'+'\n'.join('/'.join(t['jp'])+' = '+t['en'] for t in terms)
open('work/glossary/glossary.txt','w',encoding='utf-8').write(o); print(len(chars),len(terms),len(o))
