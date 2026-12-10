"""The ending's staff roll: the Japanese roll removed (it scrolls over pictures that hold still) and an English one
scrolled in its place, 2 px a frame.

Positions are rows of the roll: row R is at screen height R + 134 - 2 * frame.
"""

from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import clean

FONT = str(Path(__file__).resolve().parents[2] / 'src/font/CrimsonPro-Bold.ttf')
SPEED, MIDDLE = 2, 134


def centred(row: int, *lines: str, step: int = 22) -> list:
    return [(row + step * i, 240, 'mm', s) for i, s in enumerate(lines)]


def pairs(row: int, names: str, step: int = 22) -> list:
    """Two columns; names is 'left, right; left, right; ...'."""
    out = []
    for i, line in enumerate(names.split(';')):
        left, right = (s.strip() for s in line.split(','))
        out += [(row + step * i, 150, 'mm', left), (row + step * i, 330, 'mm', right)]
    return out


def cast(row: int, role: str, actor: str) -> list:
    return [(row, 58, 'lm', role), (row, 278, 'lm', actor)]


ROLL = [
    *centred(350, 'Cast'), *centred(396, 'Daughter', 'Nana Mizuki'),
    *cast(463, 'Cube', 'Tomo Saeki'), (482, 278, 'lm', 'Chifuyu Yonemura'),
    *cast(508, 'Charles, the Prince', 'Takahiro Sakurai'),
    *cast(553, 'Valois, Demon Prince', 'Hiroki Takahashi'), *cast(598, 'Lee, Dragon Youth', 'Yumiko Kobayashi'),
    *cast(643, 'Lise', 'Ayako Kawasumi'), *cast(688, 'Christina', 'Rie Kugimiya'),
    *cast(733, 'Marie', 'Maria Yamamoto'), *cast(778, 'Karen', 'Mari Todo'),
    *cast(823, 'Kreis, the Magnate', 'Naoshi Izumi'), *cast(868, 'Isabelle', 'Risa Mizuno'),
    *cast(913, 'Daikun, the Demon King', 'Norio Wakamoto'),
    *pairs(981, 'Shinichi Kishino, Satoshi Koyama; Emiko Suzuki, Hirotaka Kitayama; Misa Nishikawa, Mitsuhiro Sakamaki;'
                'Kana Uetake, Masayuki Suzuki; Daisuke Yasuda, Kazuto Wakasa; Shoto Kashii, Hiroyuki Nakajima;'
                'Risa Mizuno, Hitoshi Kamibeppu; Misaki Yoneda, Ayumi Maki; Yayoi Kawashima, Yoshiko Taniguchi'),
    *centred(1206, 'Executive Producer', 'Seiji Murai'), *centred(1272, 'General Producer', 'Shigeyuki Teruyama'),
    *centred(1341, 'Producer', 'Shinjiro Kimura'), *centred(1408, 'Character Design', 'Naoto Tenhiro'),
    *centred(1475, 'Planning and Game Design'),
    *pairs(1497, 'Shinjiro Kimura, Masaru Yoshida; Hiromitsu Fukushima, Tsutomu Uchiyama'),
    *pairs(1565, 'Takahiko Yanagisawa, Yuya Kikuchi'),
    *centred(1610, 'Planning Cooperation', 'Koshi Hamada'),
    *centred(1678, 'Game System Cooperation', 'Takeshi Kano', 'Tomohiro Mizukami', 'Takashi Miyashita'),
    *centred(1790, 'Scenario', 'Gen Higashiyama (Genus)'), *pairs(1858, 'Yusuke Ebihara, Takayuki Nanai'),
    *centred(1902, 'Scenario Assistant', 'Yoshiaki Goto'), *centred(1969, 'Programming', 'Takanori Kurihara'),
    *pairs(2038, 'Takeyuki Ozo, Hideaki Yamana'), *centred(2082, 'Script', 'Hiromitsu Fukushima'),
    *centred(2149, 'Script Assistants'), *pairs(2172, 'Hiroshi Ito, Masaki Suzuki; Takahiko Yanagisawa, Takashi Kato'),
    *centred(2239, 'Public Relations', 'Takayuki Kiyomichi'), *centred(2307, 'Package Design', 'Hideyuki Oikake'),
    *centred(2375, 'Music', 'Tsuyoshi Kaneko'), *centred(2465, 'Theme Song: "Dream in the Glass Mirror"'),
    *centred(2509, 'Vocals', 'Haruka Shimotsuki'),
    *pairs(2577, 'Music and Lyrics, Arrangement; Haruka Shimotsuki, Kota Kato'),
    *centred(2645, 'Theme Song Production', 'Lantis'), *centred(2734, 'Art Director', 'Takeshi Goya'),
    *centred(2801, 'Event Graphics', 'Character Graphics', 'Logistics Co., Ltd., Suginami Division', 'TeamTillDawn'),
    *centred(2914, 'Key Art', 'Takehiko Matsumoto'), *centred(2981, 'Art Cooperation', 'Masashi Kojima'),
    *centred(3050, 'mirofu'), *pairs(3072, 'Makoto Tochiya, TAKAYUKI'), *centred(3094, '(Zodiac)'),
    *centred(3161, 'Coloring'), *pairs(3185, 'Atsushi Okiyama, Yuko Wakaki'),
    *pairs(3229, 'KTO, Sahori Hashidate; R-type, Lemon Furukawa; Ayako, Yoshikazu Tajima; TAKAYUKI, Akiko Uesaka;'
                 'Kaori, Tomohiro Mizukami'),
    *centred(3364, 'Backgrounds'), *pairs(3387, 'Shinji Katahira, Ayumu Miyakoshi'),
    *centred(3431, 'Line Tracing', 'Yukie Koyamatsu'), *centred(3499, 'Color Tracing'),
    *pairs(3522, 'Seiji Kishi, Yuri Sanami'), *centred(3567, 'Moving Backgrounds', 'Mitsuteru Tai (Vortex)'),
    *centred(3634, 'Face Graphics', 'Original Art', 'Tomoyuki Yamazaki (Nenriki)'),
    *centred(3724, 'Coloring', 'Kazuya Kawamura (Nenriki)'),
    *centred(3792, 'Character Animation', 'Maki Ozora'), *centred(3860, 'Interface Design', 'Kensaku Ozawa'),
    *centred(3928, 'Mina Morioka'), *centred(3972, 'Design Mate (Cooperation)'),
    *pairs(4017, 'Bunsuke Kajino, Yuya Kikuchi'), *centred(4062, 'Sound Direction', 'Yu Takadera'),
    *centred(4129, 'Recording Assistant', 'Ako Tosa'), *centred(4197, 'Recording Studio', 'Aoi Studio'),
    *centred(4264, 'Sound Production'), *pairs(4287, 'HALF H.P STUDIO, Shinichi Sakamoto'),
    *centred(4332, 'Testing'), *pairs(4354, 'Akihiko Morihiro, Shuichiro Kubo; Teruaki Matsunaga, Naoki Katayanagi'),
    *centred(4421, 'Sales Staff', 'Masanobu Tsurusaki'), *centred(4489, 'Supervision', 'Takami Akai/GAINAX'),
    *centred(4556, 'Production Cooperation', 'Keiko Mizumori', 'Noriko Kamimura'),
    *centred(4646, 'Sales', 'CYBERFRONT'), *centred(4713, 'Planning', 'GAINAX/GeneX'),
    *centred(4780, 'Production', 'GeneX'),
]


def english() -> Image.Image:
    layer = Image.new('RGBA', (480, 5400))
    draw = ImageDraw.Draw(layer)
    for row, x, anchor, text in ROLL:
        size = 18
        room = 186 if anchor == 'lm' and x > 240 else 214 if anchor == 'lm' else 176 if x != 240 else 440
        while ImageFont.truetype(FONT, size).getlength(text) > room:
            size -= 1
        draw.text((x, row), text, font=ImageFont.truetype(FONT, size), anchor=anchor, fill=(250, 248, 244),
                  stroke_width=2, stroke_fill=(52, 34, 30))
    return layer


def frames(video, only=None):
    layer = english()
    backgrounds = {}

    def background(n):
        key = n // 4 * 4
        if key not in backgrounds:
            sample = [video[min(len(video) - 1, max(0, key + k))] for k in range(-60, 61, 4)]
            backgrounds.clear()
            backgrounds[key] = np.median(np.stack(sample), axis=0).astype(np.uint8)
        return backgrounds[key]

    for n in range(len(video)) if only is None else only:
        image = video[n]
        back = background(n)
        moved = (cv2.absdiff(image, back).max(axis=2) > 18).astype(np.uint8) * 255  # what scrolls differs from the median
        letters = cv2.dilate(moved, clean.K3) & cv2.dilate(clean.white_letters([image]), clean.K9)
        done = clean.blend(image.copy(), back, letters) if letters.any() else image.copy()
        top = SPEED * n - MIDDLE
        window = layer.crop((0, top, 480, top + 272))
        out = Image.fromarray(cv2.cvtColor(done, cv2.COLOR_BGR2RGB))
        out.paste(window, (0, 0), window)
        yield cv2.cvtColor(np.asarray(out), cv2.COLOR_RGB2BGR)


def preview(video, times):
    return list(frames(video, [round(t * 30000 / 1001) for t in times]))
