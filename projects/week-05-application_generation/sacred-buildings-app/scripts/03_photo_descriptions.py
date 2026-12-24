# -*- coding: utf-8 -*-
"""03_photo_descriptions.py -- third build step for the sacred-buildings app.

For the ten week-03 entries that carry user-attached photographs, this
script stores a detailed visual description of what the photograph itself
shows (viewpoint, lighting, key features in frame), in English and
Traditional Chinese, into new columns photo_desc / photo_desc_zh.

The descriptions were written by the AI assistant (GLM, via opencode) after
reading the actual image files on 2026-10-07 -- they describe the
photographs, not the buildings at large, and are flagged as AI visual
descriptions in the catalog provenance.

Run AFTER 01 and 02:

    python scripts/03_photo_descriptions.py

Run:  python scripts/03_photo_descriptions.py   (from the sacred-buildings-app folder)
"""

import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB = HERE.parent / "sacred-buildings.sqlite"
CATALOG = HERE.parent / "sacred-buildings-catalog.txt"
WEEK03_CATALOG = HERE.parents[2] / "week-03-sacred-buildings" / \
    "sacred-buildings-catalog.txt"

COMPILED = "2026-10-07"

# id -> (photo_desc EN, photo_desc_zh). Written from the actual image files.
PHOTO_DESCRIPTIONS = {
    "BLD-009": (
        "The photograph shows Hagia Sophia from ground level across a leafy park: the huge pale-grey lead dome with its gold finial cascades into half-domes; four minarets rise from the corners (two of brick, two of stone with pointed caps); scaffolding clings to the red-pink facade beneath a dramatic blue-grey cloudscape; visitors gather under the trees in the foreground.",
        "照片自地面隔着綠樹公園拍攝聖索菲亞大教堂：巨大的淡灰色鉛皮穹頂帶金色頂飾，層層瀉入半穹頂；四角聳立四座宣禮塔（兩座磚砌、兩座石造尖頂）；紅粉色正立面上還留着腳手架，背景是藍灰色的戲劇性雲天；前景樹下聚集着遊客。"
    ),
    "BLD-010": (
        "The photograph faces St. Peter's Basilica dead-on from St. Peter's Square: Maderno's long stone facade with its giant columns runs across the frame, the Latin inscription band (IN HONOREM PRINCIPIS APOST...) visible under the balustrade; two clock crowns flank the roofline of apostle statues; Michelangelo's ribbed grey dome and lantern rise exactly on the axis; the square's visitors are reduced to tiny figures against the deep blue sky.",
        "照片從聖伯多祿廣場正面直攝聖伯多祿大殿：馬代爾諾的長形石造正立面橫貫畫面，欄杆下方可見拉丁銘文帶（IN HONOREM PRINCIPIS APOST...）；屋頂兩側各有一座大鐘冠，中間是一排宗徒像；米開朗基羅的肋狀灰色穹頂與燈籠塔恰在中軸上升起；深藍天空下，廣場上的訪客小如蟻點。"
    ),
    "BLD-011": (
        "The photograph looks down on the Church of the Holy Sepulchre from a rooftop to the south-east: the two great ribbed silver-grey domes — the larger Rotunda dome and the Katholikon dome, each crowned by a gold cross — dominate the frame; the Crusader bell tower with twin arched windows stands at left; pale limestone Old City roofs, cypress trees, an on-site wooden ladder and a distant minaret complete the view.",
        "照片從東南方的屋頂高處俯瞰聖墓教堂：兩座巨大的肋狀銀灰穹頂——較大的圓形大廳穹頂與聖殿穹頂，各頂金色十字架——佔據畫面中央；左側是帶雙拱窗的十字軍鐘樓；四周是淡石灰色的舊城屋頂、柏樹，屋面上可見一架木梯，遠處還有一座宣禮塔。"
    ),
    "BLD-012": (
        "The photograph shows the Dome of the Rock face-on across its platform: the brilliant gold dome with a crescent finial sits on the octagonal drum; bands of blue-and-green Iznik tiles and a calligraphy frieze wrap the walls above a white marble base; the wooden central door and its porch columns face the camera; the paved plaza around is empty under a clear blue sky.",
        "照片正面拍攝岩石圓頂清真寺：燦爛的金色穹頂帶新月頂飾，坐在八角形鼓座之上；藍綠相間的伊茲尼克瓷磚帶與書法飾帶環繞白色大理石基座之上的牆面；木製中央大門與門廊柱面向鏡頭；晴空之下，四周石板廣場空無一人。"
    ),
    "BLD-013": (
        "The photograph is taken across the Amrit Sarovar (the Pool of Nectar): the Harmandir Sahib stands on its island with the lower two floors in white marble inlay and the upper floors covered in gold relief; a row of small gilded domes runs along the roofline, the great golden dome above them; pilgrims crowd the marble walkway and causeway; the shrine shimmers in reflection on the green-tinged water under an overcast sky.",
        "照片隔着甘露池（阿姆里特薩羅瓦）拍攝：哈曼迪爾寺立於池心島上，下兩層為白色大理石鑲嵌，上層覆以金色浮雕；屋簷線上一排小金圓頂，其上是巨大的金色主穹頂；朝聖者擠滿大理石步道與棧橋；陰天的水面上，聖殿倒影粼粼。"
    ),
    "BLD-014": (
        "The photograph shows the Bayon from the east across a pale-green algae pond: the temple-mountain rises in three crumbling stone terraces, its towers crowned by the giant serene faces (visible as stacks of carved heads); fallen blocks lie in the grass; dark forest frames the ruin under a light blue sky with thin clouds; a lone visitor walks on the terrace.",
        "照片從東面隔着淡綠色藻類水塘拍攝巴戎寺：寺廟山以三層殘破石台升起，塔頂是巨大的寧靜微笑石面（可見一排排疊起的雕像頭部）；草地上散落着倒塌的石塊；淡藍天空中薄雲飄過，深色森林環抱廢墟；平台上有一名獨行的訪客。"
    ),
    "BLD-015": (
        "The photograph shows Borobudur from a ground-level corner of its terrace: the stepped stone pyramid climbs in galleries of arched niches each holding a Buddha statue, with rows of perforated stupas on the upper levels; two lines of monks walk the paved forecourt — saffron-robed on the left, white-robed and masked on the right — under dramatic morning clouds.",
        "照片從婆羅浮屠平台一角的地面拍攝：層層疊起的石造金字塔沿著拱形壁龕廊道攀升，每龕內有一尊佛像，上層平台上是成排的鏤空石窣堵波；鋪石前院中，兩列僧侶行走——左為橙黃袈裟，右為白衣戴口罩——晨空雲層翻湧。"
    ),
    "BLD-016": (
        "The photograph faces the Cathedral of Christ the Saviour across the bridge: the white walls carry grey-gold bronze reliefs above the arched entries; the great golden onion dome with its lantern cross rises over the drum of arched windows; four corner towers carry smaller golden onion domes; an ornate black iron railing, lamp posts and strolling visitors fill the embankment under a deep blue sky.",
        "照片從橋上正面拍攝基督救世主大教堂：白色牆面上，拱門上方飾有灰金色青銅浮雕；巨大的金色洋蔥穹頂帶燈籠式十字架，在拱窗鼓座上升起；四角塔樓各頂較小的金色洋蔥頂；黑色鐵藝欄杆、華麗路燈與漫步的遊客鋪滿堤岸，天空深藍。"
    ),
    "BLD-017": (
        "The photograph is a high-angle panorama over the Western Wall plaza: the vast Herodian ashlars of the wall cross the middle of the frame with worshippers and prayer tables below; the golden Dome of the Rock rises behind at left with a minaret; the Mount of Olives hillside and its cemetery stretch across the background; the wooden Morocco-ramp walkway curves in from the right under bright sun.",
        "照片從高處全景俯瞰西牆廣場：巨大的希律時代粗面石牆橫貫畫面中部，牆下是祈禱的人群與經桌；左後方升起金色岩石圓頂清真寺與一座宣禮塔；背景是橄欖山坡與墓地；烈日下，右側木製摩洛哥橋斜道蜿蜒而入。"
    ),
    "BLD-018": (
        "The photograph is a wide panorama of Lhasa in autumn: the Potala Palace climbs Red Hill in stacked white and red blocks — the White Palace below, the Red Palace above, golden roof ornaments glinting — with zigzag staircases cutting the slopes; cloud-wrapped blue mountains fill the background; the city's rooftops and autumn trees spread in the foreground.",
        "照片是秋天拉薩的全景：布達拉宮沿紅山層疊而上，白色宮牆與紅色紅宮上下分明，金色屋頂飾件閃爍，之字形石階斜切山坡；背景是雲霧繚繞的藍色山脈；前景是城市屋頂與秋色樹木。"
    ),
}


def main():
    con = sqlite3.connect(DB)
    cur = con.cursor()
    cur.execute("SELECT COUNT(*) FROM buildings WHERE image_file IS NOT NULL")
    with_photos = cur.fetchone()[0]
    print(f"buildings with photographs: {with_photos}")

    for col in ("photo_desc", "photo_desc_zh"):
        cur.execute(
            "SELECT COUNT(*) FROM pragma_table_info('buildings') WHERE name=?",
            (col,))
        if cur.fetchone()[0] == 0:
            cur.execute(f"ALTER TABLE buildings ADD COLUMN {col} TEXT")
            print(f"column {col} added")

    for bid, (en, zh) in PHOTO_DESCRIPTIONS.items():
        cur.execute(
            "UPDATE buildings SET photo_desc=?, photo_desc_zh=? WHERE id=?",
            (en, zh, bid))
        if cur.rowcount != 1:
            raise SystemExit(f"update failed for {bid}")
    con.commit()

    cur.execute("SELECT COUNT(*) FROM buildings WHERE photo_desc IS NOT NULL")
    filled = cur.fetchone()[0]
    con.close()
    print(f"photo descriptions stored for {filled} buildings")
    if filled != with_photos:
        raise SystemExit("mismatch between photos and descriptions")

    print("regenerating catalog ...")
    regenerate_catalog()


def regenerate_catalog():
    import importlib.util

    def load(name, path):
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    two = load("expand_02", HERE / "02_expand_to_200.py")
    one = load("expand_01", HERE / "01_expand_database.py")
    two.write_catalog(one)
    print("catalog rebuilt")


if __name__ == "__main__":
    main()
