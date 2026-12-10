"""English for the item tables, system messages, menus and printed strings; merged into src/text/script-en.json.

    python3 -I tools/text/system_en.py     # reads reference/text/*.json (dump_script.py)

Dialogue and story choices are not here. Developer menus (debug, command test) stay Japanese.
"""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# line number: (name, effect lines). Effects: stat abbreviations are the status screen's names.
ITEMS = [
    ('Practice Sword', 'Attack Lv 1'), ('Iron Longsword', 'Attack Lv 2'), ('Mithril Sword', 'Attack Lv 3'),
    ('Eastern Blade', 'Attack Lv 4'), ("Novice's Staff", 'Magic Attack Lv 1'), ('Crystal Staff', 'Magic Attack Lv 2'),
    ('Mithril Staff', 'Magic Attack Lv 4'), ('Leather Armor', 'Defense Lv 1, Magic Defense Lv 1'),
    ('Iron Armor', 'Defense Lv 2, Magic Defense Lv 2'), ('Mithril Armor', 'Defense Lv 3, Magic Defense Lv 3'),
    ('Silk Armor', 'Defense Lv 4, Magic Defense Lv 4'), ('Warding Vestment', 'Defense Lv 5, Magic Defense Lv 5'),
    ('Oil Paint Set', 'An oil paint set that helps\nher painting improve'),
    ('Dance Shoes', 'Dance shoes for practice'), ('Doll', 'Sensitivity +5, Fatigue -5'),
    ('Poetry Book', 'Sensitivity +5'), ('Tome', 'Intellect +8'), ('Teacup', 'Grace +10'),
    ('Makeup Kit', 'Charm +5'), ('High Heels', 'Grace +5'), ('Sewing Kit', 'Kindness +5'), ('Law Book', 'Morals +5'),
    ('Polished Mirror', 'Pride +5'), ('Power Wristband', 'Stamina +5'), ('Handkerchief', 'Kindness +1 to 5'),
    ('Socks', 'Sensitivity +1 to 5'), ('Teacup', 'Grace +1 to 5'), ('Fountain Pen', 'Intellect +3, Grace +3'),
    ('Sword Tassel', 'Stamina +3, Grace +2'), ('Cloak', 'Grace +1 to 8'), ('Dagger', 'Combat +5 to 10'),
    ('Bouquet', 'Charm +10'), ('Music Box', 'Sensitivity +15'), ('Massage Coupon', 'Trust +10'),
    ('Helper Coupon', 'Trust +5, Kindness +5'), ('Smile', 'Morals +5, Trust +1'), ('Faery Nectar', 'Stamina +5'),
    ('Fruit of Wisdom', 'Intellect +5'), ('Fruit of Glory', 'Pride +5'), ('Seed of Order', 'Morals +5'),
    ('Noble Spring', 'Grace +5'), ('Kindness Tea', 'Kindness +5'), ('Art Syrup', 'Sensitivity +5'),
    ('Charm Perfume', 'Charm +5'), ('Pure Leaf', 'Sin -5'), ('War God Incense', 'Combat +5'),
    ('Sky Lord Incense', 'Sorcery +5'), ('Faery Dewdrop', 'Said to ward off demon powers\nFatigue -25'),
    ('Divine Super Water', 'All stats -5'), ('Demon Spring', 'Fatigue -15'), ('Forbidden Fruit', 'All stats +5'),
    ("Cat's-Eye Stone", "A stone as lovely as a cat's eye"), ('Old Censer', 'Fatigue -5 every month'),
    ('Holy Statue', 'Fatigue -5 and Sin +1\nevery month'), ('Spirit Ring', 'Grace +10'),
    ('Devil Necklace', 'Grace -10, Charm +30\nSorcery +10'), ('Siren Robe', 'Charm +160'),
    ('Everyday Clothes', 'Her favorite everyday clothes'),
    ('Summer Clothes', 'Cool in the heat\nA must in a heat wave'),
    ('Winter Clothes', 'Proof against the cold,\neven in a cold snap'), ('Dress', 'Grace +15'),
    ('Silk Dress', 'Grace +40'), ('Gorgeous Dress', 'Grace +30, Charm +30'), ('Fighting Outfit', 'Charm -5, Combat +10'),
    ("Mage's Regalia", 'Charm -5, Sorcery +10'), ('Maid Uniform', 'Grace +30, Charm +20'),
    ('Leather Suit', 'Grace -20, Charm +50'), ("Sister's Habit", 'Morals +20'), ('Punk Outfit', '"Punk Outfit"'),
    ('Pajamas', '"Pajamas"'), ('Wedding Dress', '"Wedding Dress"'), ('Sleeveless Top', 'Charm +10, Grace +10'),
    ('One-Piece Dress', 'Grace +25, Sensitivity +10'), ('Work Clothes', 'Grace -20, Charm +50'),
    ("Valkyrie's Sword", 'Attack Lv 6, Defense Lv +2'), ("Fiend God's Axe", 'Attack Lv 5, Defense Lv +1'),
    ('Legendary Tools', 'Costly craft tools\nArt training goes better'),
    ('Glass Slippers', 'Dance shoes that draw every eye\nDance training goes better'),
    ("Saint's Necklace", 'A holy necklace, Grace +20'),
    ('Legendary Whip', 'Attack Lv 4, Magic Attack Lv 3\nDefense Lv +1, Magic Defense Lv +1'),
    ('Faery Ring', 'Said to ward off demon powers\nSensitivity +10'), ('Dragon Dress', 'Charm +28'),
    ('Demon Princess Gown', 'Charm +45, Morals -100'), ('Holy Water', 'Said to ward off demon powers\nMorals +5'),
    ('Cake', 'Fatigue -50'), ('Sweets', 'Fatigue -10'), ('Full Course', 'Fatigue -100'),
    ('Prayer', 'Offer a prayer to God'), ('Donation', 'Sin -10'),
]

# Japanese string: English, for every menu entry, printed string and format that has this text
STRINGS = {
    # no honorifics: 姫様 is said alone as her address, ちゃん is appended to her name
    '姫様': 'Princess', 'ちゃん': '', 'パトリシア': 'Patricia', 'ヘイス': 'Hywell',
    '買う': 'Buy', '買わない': "Don't Buy", '売る': 'Sell', '売らない': "Don't Sell", 'はい': 'Yes', 'いいえ': 'No',
    '道具屋': 'Item Shop', '洋品店': 'Boutique', 'レストラン': 'Restaurant', '教会': 'Church', '病院': 'Hospital',
    '魔界の道具屋': 'Infernal Shop', 'セーブ': 'Save', 'ロード': 'Load', 'オプション': 'Options', '操作説明': 'Controls',
    'タイトルへ': 'Back to Title', '挨拶': 'Greet', 'やさしく話す': 'Speak Gently', '厳しく話す': 'Speak Sternly',
    'おこづかいをあげる': 'Give Allowance', 'あげない': 'Give Nothing', '入院させる': 'Hospitalize',
    '自宅で療養する': 'Rest at Home', '無理はさせない': 'Balanced', '活発に育てる': 'Hearty', 'おしとやかに育てる': 'Graceful',
    'ダイエットさせる': 'Diet', '買いたい': 'Buy', '売りたい': 'Sell', '店を出る': 'Leave', 'やめる': 'Cancel',
    '買っていく': "I'll Take It", 'やめておく': 'Not Today', '商品を見る': 'See the Goods', '商品を見ない': 'No Thanks',
    '行ってみる': 'Go and See', '無視する': 'Ignore It', '魔界に行く': 'To the Netherworld',
    'ダークタウンをぶらつく': 'Stroll Dark Town', '門番': 'Gatekeeper', '執政官': 'Magistrate', '伯爵': 'Count',
    '司教': 'Bishop', '大臣': 'Minister', '王妃': 'Queen Consort', '国王': 'King', 'ドリアドル': 'Dryador', 'ヴィーナ': 'Vina', 'ガーランド': 'Garland',
    'グレイトン': 'Grayton', 'リーゼ': 'Lise', 'クリスチーナ': 'Christina', 'マリー': 'Marie', 'カレン': 'Karen',
    'クレア': 'Claire', 'ランジェ': 'Lange', 'シェリナ': 'Sherina', 'ミーナ': 'Mina', '魔王': 'Demon King',
    '行く': 'Go', '行かない': "Don't Go", '追いかける': 'Chase After', '帰る': 'Go Home', '武闘大会': 'Tournament',
    'ダンスコンテスト': 'Dance Contest', '芸術祭': 'Art Festival', '参加しない': 'Sit Out', '攻撃': 'Attack', '魔法': 'Magic',
    'ふむ、治療費は%dＧだ。': 'Hmm. The treatment is %dG.', '賞金%dＧを賜りました。': 'Awarded %dG in prize money.',
    '%dのダメージをあたえた！': 'Dealt %d damage!', '%dのダメージを受けた！': 'Took %d damage!', '成功率：%d％': 'Success: %d%%',
    '着々と成果が上がっています。': 'She is making steady progress.',
    '授業に身が入らなかったようです。': "She couldn't focus on the lesson.", 'サボっています……': 'She is slacking off...',
    '今日は日曜日です。': 'Today is Sunday.', 'お金が足りません。': 'Not enough money.',
    '上手く教えられたようだ。': 'The lesson went well.', '今日は何か失敗したようだ……': 'Something went wrong today...',
    '今日はちゃんと仕事をこなした。': 'She did her work properly today.',
}

# Messages printed with no speaker (or by the narrator slot). Where a name or value is printed in front, the piece
# starts with what follows it.
MESSAGES = {
    'タイトルへ戻ります。\nよろしいですか？': 'Return to the title screen?',
    'これでよろしいですか？': 'Go with this schedule?', 'おこづかいをあげる\n余裕はないようだ……': 'There is no money to spare\nfor an allowance...',
    'おこづかいを５０Ｇあげた。': 'Gave a 50G allowance.', 'おこづかいを８０Ｇあげた。': 'Gave an 80G allowance.',
    'おこづかいを１００Ｇあげた。': 'Gave a 100G allowance.', 'おこづかいを１２０Ｇあげた。': 'Gave a 120G allowance.',
    'おこづかいをあげなかった。': 'No allowance given.', 'お金が足りないようだ……': 'Not enough money...',
    'おこづかいをあげますか？\n': 'Give an allowance?\n',
    '生活費が３０Ｇかかります。': 'Living expenses: 30G.', '生活費が８０Ｇかかります。': 'Living expenses: 80G.',
    '生活費が１０Ｇかかります。': 'Living expenses: 10G.', '生活費が５Ｇかかります。': 'Living expenses: 5G.',
    '食費が３０Ｇかかります。': 'Food expenses: 30G.', '食費が８０Ｇかかります。': 'Food expenses: 80G.',
    '食費が１０Ｇかかります。': 'Food expenses: 10G.', '食費が５Ｇかかります。': 'Food expenses: 5G.',
    '娘が病気になった。': 'Your daughter has fallen ill.',
    '娘が不良になった。\nいくつかのバイトができなくなった。': 'Your daughter has turned delinquent.\nSome jobs are now closed to her.',
    '娘と楽しいひと時を過ごした。': 'You spent a happy moment with your daughter.',
    'これ以上、家に荷物を置くことは\nできません。': 'There is no room at home\nfor anything else.',
    'このアイテムは既に持っています。': 'You already have this item.', 'この服は既に持っています。': 'She already has these clothes.',
    'この服は……確か持っていたな。': 'These clothes... She already has them.', 'ひとつあれば十分だな。': 'One is enough.',
    '路地裏で占い師が店を出している。': 'A fortune teller has set up shop in a back alley.',
    '因業が上がった。': 'Sin went up.', '魔界の道具屋で買い物が\nできるようになった。': 'The Infernal Shop\nis now open to you.',
    '装備する武器を選んでください。': 'Choose a weapon.', '装備する防具を選んでください。': 'Choose armor.',
    'システムデータをセーブしますか？': 'Save system data?',
    'システムデータをセーブしないと\nアルバム等のデータが残りません。\nセーブしますか？':
        'Without saving system data,\nalbum entries will be lost.\nSave?',
    'お金が足りなくなったので、\n帰宅しました……': 'Out of money.\nThe vacation was cut short...',
    '病院を追い出された……': 'Thrown out of the hospital...',
    'セーブデータのバージョンが\n異なるため、ロードできません。': 'This save is from another version\nand cannot be loaded.',
    'を\n使用しました。': '\nwas used.', 'から、': ' off,', 'に着替えました。': ' on.', 'の攻撃！\n': "'s attack!\n",
    'は\n': '\n', 'は遊びに行った。': ' went out to play.', 'は\n家でのんびりしている。': '\nis relaxing at home.',
    'は\n収穫祭を大いに楽しんだ。': '\nthoroughly enjoyed the Harvest Festival.',
    'は作品制作に\n取り組んだ……': '\nworked on her artwork...',
    'なんじゃ、どこも悪くないぞ。\n病気になってからまた来なさい。': "Why, there's nothing wrong with her.\nCome back once she's actually sick.",
    'こたびの活躍、見事であった。': 'You performed splendidly.',
    'その栄誉をたたえ、\nここに賞してつかわす。': 'In honor of that glory,\nWe hereby grant you this prize.',
}
GAINED = 'を手に入れた！'  # "<item> obtained!"

# BOOT.BIN save and load messages, by what they say; MS = Memory Stick
MS = 'Memory Stick'
FREE = 'Saving this game needs at least\n416KB of free space.'
PULLED, SLEPT = f'The {MS} was removed.', 'Sleep mode interrupted the operation.'
TITLE = 'Give up saving system data\nand return to the title screen?'
BROKEN = f'The save data on the {MS}\nmay be corrupted.'
GO_ON, NO_SAVE, NO_LOAD = 'Continue the game anyway?', 'Cancel saving?', 'Cancel loading?'
BUSY = f'Do not remove the {MS}\nor turn off the power.'
BOOT = {
    0x100f10: f'Checking the {MS}.', 0x100f3c: f'Delete unneeded data\nfrom the {MS}?',
    0x100f70: f'The {MS}\nis not formatted.\nFormat it?', 0x100fbc: f'Formatting.\n{BUSY}',
    0x10101c: f'Formatting failed.\n{NO_SAVE}', 0x101050: f'No {MS} found.\n{FREE}\n{GO_ON}',
    0x1010d8: f'Not enough space on the {MS}.\n{FREE}\n{GO_ON}', 0x101168: f'{BROKEN}\n{GO_ON}',
    0x1011cc: f'The save data is corrupted.\n{GO_ON}', 0x101208: f'{BROKEN}\n{NO_LOAD}',
    0x101264: 'Load this save data?', 0x101284: f'Loading.\n{BUSY}', 0x1012e0: f'{BROKEN}\nContinue saving?',
    0x10133c: f'Not enough space on the {MS}.\n{FREE}\n{NO_SAVE}', 0x1013c4: 'Save?',
    0x1013d8: 'Overwrite this save?', 0x1013f8: f'Saving.\n{BUSY}', 0x101454: f'Saving failed.\n{NO_SAVE}',
    0x101484: f'No {MS} found.\n{NO_SAVE}', 0x1014c4: f'No {MS} found.\n{NO_LOAD}',
    0x101504: f'There is no save data\non the {MS}.\n{NO_LOAD}', 0x101554: 'Give up saving\nsystem data?',
    0x10157c: f'Saving failed.\n{TITLE}', 0x1015cc: f'No {MS} found.\n{TITLE}',
    0x10162c: f'Not enough space on the {MS}.\n{FREE}\n{TITLE}', 0x1016d4: f'Formatting failed.\n{TITLE}',
    0x10172c: f'The {MS}\nis not formatted.\n{NO_LOAD}',
    0x10177c: 'Without saving system data,\nalbum entries will be lost.\nIs that all right?',
    0x1017d0: f'{BROKEN}\nDiscard the damaged data\nand save?', 0x10183c: f'{PULLED}\nLoading failed.\n{GO_ON}',
    0x101898: f'{SLEPT}\nLoading failed.\n{GO_ON}', 0x10190c: f'{PULLED}\nSaving failed.\n{TITLE}',
    0x101980: f'{SLEPT}\nSaving failed.\n{TITLE}', 0x101a10: f'{PULLED}\nSaving failed.\n{NO_SAVE}',
    0x101a64: f'{SLEPT}\nSaving failed.\n{NO_SAVE}', 0x101ad4: f'{PULLED}\nLoading failed.\n{NO_LOAD}',
    0x101b28: f'{SLEPT}\nLoading failed.\n{NO_LOAD}', 0x101b98: f'The {MS} is locked.\nSaving failed.\n{TITLE}',
    0x101c14: f'The {MS} is locked.\nSaving failed.\n{NO_SAVE}', 0x101c70: f'{PULLED}\n{GO_ON}',
    0x101cb4: f'{SLEPT}\n{GO_ON}', 0x101d14: f'{PULLED}\n{TITLE}', 0x101d74: f'{SLEPT}\n{TITLE}',
    0x101dec: f'{PULLED}\n{NO_SAVE}', 0x101e28: f'{SLEPT}\n{NO_SAVE}', 0x101e80: f'{PULLED}\n{NO_LOAD}',
    0x101ebc: f'{SLEPT}\n{NO_LOAD}',
    0x105e80: 'Princess Maker 4 Portable', 0x105ea0: 'Save Data',
    0x105eb0: 'Save data for Princess Maker 4 Portable.',
}

SKIP = ('room_debug', 'CommandTest', 'START')


def main():
    names = dict(zip(JP_ITEMS, (n for n, _ in ITEMS)))
    path = ROOT / 'src/text/script-en.json'
    en = json.loads(path.read_text('utf-8'))
    for name in ('ROOM.G2', 'PRIME4.G2'):
        rows = json.loads((ROOT / f'reference/text/{name}.json').read_text('utf-8'))
        for r in rows:
            if r['kind'] == 'text' and r.get('speaker') in (None, 'var0'):
                jp = r['jp']
                item = names.get(jp[:-len(GAINED)]) if jp.endswith(GAINED) else None
                text = f'Obtained the {item}!' if item else MESSAGES.get(jp)
                if text is not None:
                    en.setdefault(name, {})[r['id']] = text
            if r['kind'] in ('menu', 'string', 'format') and not r['label'].startswith(SKIP):
                text = STRINGS.get(r['jp'], names.get(r['jp'].strip()))
                if text is not None:
                    en.setdefault(name, {})[r['id']] = text
        # save slot and info box; this font's space is narrow, hence two after a comma
        en[name] |= {'1f5d': ' ', '1f89': ',  age %d', '2049': 'Year %d,  %d/%d'}
    with open(ROOT / 'reference/workflow/glossary.tsv', encoding='utf-8') as f:
        glossary = {r[0]: r[1] for r in csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE) if len(r) > 1}
    rows = json.loads((ROOT / 'reference/text/ROOM.G2.json').read_text('utf-8'))
    for r in rows:  # speaker name plates
        if r['kind'] == 'name' and r['jp'] in glossary:
            en['ROOM.G2'][r['id']] = glossary[r['jp']]
    left = sorted({r['jp'] for r in rows if r['kind'] == 'name' and r['id'] not in en['ROOM.G2']})
    print(len(left), 'name plates not in the glossary', left)
    en['ITEM_NAM.TXT'] = {str(i): n for i, (n, _) in enumerate(ITEMS, 1)}
    en['ITEM_MSG.TXT'] = {str(i): f'[{n}]\n{e}' for i, (n, e) in enumerate(ITEMS, 1)}
    en['BOOT.BIN'].update({f'{at:x}': text for at, text in BOOT.items()})
    path.write_text(json.dumps(en, ensure_ascii=False, indent=0) + '\n', 'utf-8')


JP_ITEMS = [s.strip() for s in json.loads((ROOT / 'reference/text/ITEM_NAM.TXT.json').read_text('utf-8'))[1:90]]

if __name__ == '__main__':
    main()
