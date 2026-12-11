"""Rule-based translation of material table strings (87ED5268) -> sysmsg5.json"""
import json, os, re
SP = os.path.dirname(os.path.abspath(__file__))
J = json.load(open(os.path.join(SP, 'mat_jp.json'), encoding='utf8'))
N = {
 'ペイルライダー': 'Pale Rider', 'ガンダムMk-Ⅱ': 'Gundam Mk-II', 'ガンダムMk-Ⅱエゥーゴ仕様': 'Gundam Mk-II (AEUG)',
 'ウイングガンダムゼロ': 'Wing Gundam Zero', '∀ガンダム': 'Turn A Gundam', 'パーフェクトストライクガンダム': 'Perfect Strike Gundam',
 'ストライクフリーダムガンダム': 'Strike Freedom Gundam', 'アカツキ': 'Akatsuki',
 'アストレイゴールドフレーム天ミナ': 'Astray Gold Frame Amatsu Mina', 'ダブルオークアンタ': '00 Qan[T]',
 'ガンダムAGE-2': 'Gundam AGE-2', 'パーフェクトガンダム': 'Perfect Gundam', 'Sガンダム': 'S Gundam',
 'ビルドストライクガンダム': 'Build Strike Gundam', 'ベアッガイⅢ': 'Beargguy III', 'ライトニングガンダム': 'Lightning Gundam',
 'パワードジムカーディガン': 'Powered GM Cardigan', 'ビルドバーニングガンダム': 'Build Burning Gundam',
 'ザンバスター': 'Zanbuster', 'ピーコック・スマッシャー': 'Peacock Smasher', 'ビーム・マグナム': 'Beam Magnum',
 '専用ショットガン': 'Custom Shotgun', 'バスターライフル': 'Buster Rifle', '180mmキャノン': '180mm Cannon',
 'メガライフル': 'Mega Rifle', 'GNバズーカ': 'GN Bazooka', 'GNハンドミサイル': 'GN Hand Missile',
 'GNスナイパーライフル': 'GN Sniper Rifle', 'ビーム・スマートガン': 'Beam Smart Gun', 'アトミック・バズーカ': 'Atomic Bazooka',
 'ゲイボルグ': 'Gae Bolg', 'ビーム・ランチャー': 'Beam Launcher', 'ヒート・サーベル': 'Heat Saber', 'GNソード': 'GN Sword',
 'GNソードⅡ': 'GN Sword II', 'GNソードⅢ': 'GN Sword III', 'GNソードⅤ': 'GN Sword V', 'GNブレイド': 'GN Blade',
 'グランドスラム': 'Grand Slam', '対艦刀': 'Anti-Ship Sword', 'カレトヴルッフ': 'Caletvwlch',
 'ガーベラ・ストレート': 'Gerbera Straight', 'ヒートショーテル': 'Heat Shotel', 'タイガーピアス': 'Tiger Pierce',
 'シラヌイ/ウンリュウ': 'Shiranui/Unryu', 'デッドエンドG': 'Dead End G', 'ドッズランサー': 'Dods Lancer',
 'フェイロンフラッグ': 'Feilong Flag', 'チェーン・マイン': 'Chain Mine', 'バクゥヘッド': 'BuCUE Head', 'G-ハンマー': 'G-Hammer',
 '高エネルギービームライフル': 'High-Energy Beam Rifle', 'ハイパー・バズーカ': 'Hyper Bazooka',
 'ハイパー・ビーム・ジャベリン': 'Hyper Beam Javelin', 'ヒートロッド': 'Heat Rod', 'ビーム・アックス': 'Beam Axe',
 'ビーム・ガトリングガン': 'Beam Gatling Gun', 'ビーム・サーベル（∀）': 'Beam Saber (Turn A)',
 'ビーム・サーベル（Hi-ν）': 'Beam Saber (Hi-ν)', 'ビーム・サーベル（ユニコーン）': 'Beam Saber (Unicorn)',
 'ビーム・トマホーク': 'Beam Tomahawk', 'ビーム・ナギナタ': 'Beam Naginata', 'ビーム・ライフル（∀）': 'Beam Rifle (Turn A)',
 'ビームシザース': 'Beam Scissors', 'ビームマシンガン': 'Beam Machine Gun',
 '∀ガンダムシールド': 'Turn A Gundam Shield', 'マント': 'Mantle', 'チョバム・シールド': 'Chobham Shield', 'チョバムシールド': 'Chobham Shield',
 'ラジエーター・シールド': 'Radiator Shield', 'メガ・ビーム・シールド': 'Mega Beam Shield', 'メガ・ビームシールド': 'Mega Beam Shield',
 'ビームキャリーシールド': 'Beam Carry Shield', 'ローゼン・ズール・シールド': 'Rozen Zulu Shield', 'シナンジュシールド': 'Sinanju Shield',
 'エピオンシールド': 'Epyon Shield', 'アームド・アーマーDE': 'Armed Armor DE', 'アームド・アーマーDE ': 'Armed Armor DE', 'ディバイダー': 'Divider',
 'ガンダム試作3号機ステイメン': 'Gundam GP03S Stamen', 'ガンダムダブルエックス': 'Gundam Double X',
 'インフィニットジャスティスガンダム': 'Infinite Justice Gundam', 'ガンダムF91': 'Gundam F91', 'ストライクノワール': 'Strike Noir',
 'ケルディムガンダム': 'Cherudim Gundam', 'トールギスⅢ（EW）': 'Tallgeese III (EW)', 'ガンダムナタク（EW）': 'Gundam Nataku (EW)',
 'トールギスⅢ Endless Waltz版': 'Tallgeese III (Endless Waltz)', 'ガンダムナタク Endless Waltz版': 'Gundam Nataku (Endless Waltz)',
}
W = {'ライフル': 'Rifle', 'ロングライフル': 'Long Rifle', 'バズーカ': 'Bazooka', 'マシンガン': 'Machine Gun', 'ガトリングガン': 'Gatling Gun',
     'サーベル': 'Saber', 'アックス': 'Axe', '大剣': 'Greatsword', 'ランス': 'Lance', 'ツインブレード': 'Twin Blade', 'ムチ': 'Whip',
     'マーシャル': 'Martial', 'シールド': 'Shield'}
B = {'ガンダリウム': ('Gundarium', 'Gundarium alloy'), 'サイコフレーム': ('Psycho-Frame', 'a Psycho-Frame'), 'Eカーボン': ('E-Carbon', 'E-Carbon'),
     'ガンダニュウム': ('Gundanium', 'Gundanium alloy'), 'フェイズシフト装甲': ('Phase Shift Armor', 'Phase Shift armor'), 'VPS装甲': ('VPS Armor', 'VPS armor')}
FIX = {
 '汎用マテリアル<br>プラモデル用に使用されている<br>一般的なプラスチック': 'General material<br>The common plastic<br>used in plastic models',
 '希少マテリアル<br>プラモデルを強化するカーボン素材': 'Rare material<br>Carbon material that strengthens plastic models',
 '低質強化プラスチック': 'Low-Grade Reinforced Plastic', '高質強化プラスチック': 'High-Grade Reinforced Plastic', '希少強化プラスチック': 'Rare Reinforced Plastic',
 '低質高剛性プラスチック': 'Low-Grade Rigid Plastic', '高質高剛性プラスチック': 'High-Grade Rigid Plastic', '希少高剛性プラスチック': 'Rare Rigid Plastic',
 '最低質カーボン': 'Lowest-Grade Carbon', '低質カーボン': 'Low-Grade Carbon', '高質カーボン': 'High-Grade Carbon', '希少カーボン': 'Rare Carbon', '最希少カーボン': 'Rarest Carbon',
 '各マスタリの<br>レベルアップ時に使用': 'Used to level up<br>each Mastery',
 'アビリティの<br>レベルアップ時に使用': 'Used to level up<br>abilities',
}
R = lambda s: s.replace('Ⅰ', 'I').replace('Ⅱ', 'II').replace('Ⅲ', 'III')
out, miss = {}, []
def name(x):
    x = x.strip()
    return N.get(x)
for j in J:
    e = FIX.get(j)
    m = None
    if e is None and (m := re.fullmatch(r'(.+?) ?([HM])-CADチップ', j)) and name(m[1]):
        e = f'{name(m[1])} {m[2]}-CAD Chip'
    elif e is None and (m := re.fullmatch(r'(.+)ベース([HM])', j)) and m[1] in B:
        e = f'{B[m[1]][0]} Base {m[2]}'
    elif e is None and (m := re.fullmatch(r'(.+)ベース([HM])-(Ⅰ|Ⅱ)', j)) and m[1] in W:
        e = f'{W[m[1]]} Base {m[2]}-{R(m[3])}'
    elif e is None and (m := re.fullmatch(r'(.+)ウェポンベース-([HM])', j)) and name(m[1]):
        e = f'{name(m[1])} Weapon Base-{m[2]}'
    elif e is None and (m := re.fullmatch(r'(.+)マスタリコンバーター', j)) and m[1] in W:
        e = f'{W[m[1]]} Mastery Converter'
    elif e is None and (m := re.fullmatch(r'(マスタリ|アビリティ)パッチ(Ⅰ|Ⅱ|Ⅲ)', j)):
        e = f"{'Mastery' if m[1] == 'マスタリ' else 'Ability'} Patch {R(m[2])}"
    elif e is None and (m := re.fullmatch(r'(HG|MG)プラモデル用ベースマテリアル<br>(.+)を使用した機体<br>のプラモデル汎用ベースマテリアル', j)):
        k = next((k for k, v in B.items() if m[2].startswith(k)), None)
        if k: e = f'{m[1]} model base material<br>General base material for models<br>of units built with {B[k][1]}'
    elif e is None and (m := re.fullmatch(r'(HG|MG)プラモデル用希少ベースマテリアル<br>(.+)<br>(HG|MG)パーツを作成時に使用', j)) and name(m[2]):
        e = f'{m[1]} model rare base material<br>{name(m[2])}<br>Used to make {m[3]} parts'
    elif e is None and (m := re.fullmatch(r'(HG|MG)ウェポン用ベースマテリアル<br>(.+)系統の<br>ウェポンを作成時に使用', j)) and m[2] in W:
        e = f'{m[1]} weapon base material<br>Used to make<br>{W[m[2]]}-type weapons'
    elif e is None and (m := re.fullmatch(r'(HG|MG)(ウェポン|シールド)用希少ベースマテリアル<br>(.+)<br>(?:HG|MG|ＨＧ)(ウェポン|シールド)を作成時に使用', j)) and name(m[3]):
        kind = 'weapon' if m[2] == 'ウェポン' else 'shield'
        e = f'{m[1]} {kind} rare base material<br>{name(m[3])}<br>Used to make {m[1]} {kind}s'
    elif e is None and (m := re.fullmatch(r'(HG|MG)(ウェポン|シールド)用希少ベースマテリアル<br>(.+?) ?の<br>(HG|MG)パーツ作成用CADチップ', j)) and name(m[3]):
        kind = 'weapon' if m[2] == 'ウェポン' else 'shield'
        e = f'{m[1]} {kind} rare base material<br>CAD chip for making<br>{name(m[3])} {m[4]} parts'
    elif e is None and (m := re.fullmatch(r'(HG|MG)シールド用ベースマテリアル<br>(HG|MG)シールドを作成時に使用', j)):
        e = f'{m[1]} shield base material<br>Used to make {m[1]} shields'
    elif e is None and (m := re.fullmatch(r'シールドベース([HM])-(Ⅰ|Ⅱ)', j)):
        e = f'Shield Base {m[1]}-{R(m[2])}'
    elif e is None and (m := re.fullmatch(r'マスタリコンバーター<br>パーツ付属のマスタリを<br>(.+)に変換する際に使用', j)) and m[1] in W:
        e = f"Mastery converter<br>Used to convert a part's Mastery<br>to {W[m[1]]}"
    elif e is None and (m := re.fullmatch(r'(.+)<br>の(HG|MG)武装作成用ベース素材', j)) and name(m[1]):
        e = f'{name(m[1])}<br>Base material for making {m[2]} weapons'
    if e is None: miss.append(j)
    else: out[j] = e
print('translated', len(out), 'missing', len(miss))
for m in miss: print(repr(m))
json.dump(out, open(os.path.join(SP, 'sysmsg5.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0)
