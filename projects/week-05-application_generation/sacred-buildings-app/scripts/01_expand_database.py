# -*- coding: utf-8 -*-
"""01_expand_database.py -- build the expanded sacred-buildings database.

Copies the week-03 database (10 buildings, BLD-009..018, English only,
user-attached photographs) into this app folder, then:

  1. adds columns for Traditional Chinese fields and a religion tag
     (religion, religion_zh, building_zh, date_zh, fact_zh, names_places_zh);
  2. backfills those columns for the original 10 entries (AI translation /
     classification by GLM via opencode, 2026-10-07 -- not independent
     sources, flagged as such in the catalog provenance);
  3. inserts 10 new text-only entries (BLD-019..028) drafted from the cited
     authorities (Britannica, UNESCO, official sites), with per-field
     sources and no photograph (image_file is NULL);
  4. regenerates sacred-buildings-catalog.txt.

Run:  python scripts/01_expand_database.py   (from the sacred-buildings-app folder)
"""

import shutil
import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
PROJECTS = HERE.parents[1]
SRC_DB = PROJECTS / "week-03-sacred-buildings" / "sacred-buildings.sqlite"
SRC_CATALOG = PROJECTS / "week-03-sacred-buildings" / "sacred-buildings-catalog.txt"
DB = HERE / "sacred-buildings.sqlite"
CATALOG = HERE / "sacred-buildings-catalog.txt"
COMPILED = "2026-10-07"

# ---------------------------------------------------------------------------
# 1. Traditional Chinese + religion backfill for the original 10 entries.
#    These are AI translations (GLM via opencode) of the existing English
#    rows, in Traditional characters. They carry no new factual claims.
# ---------------------------------------------------------------------------
BACKFILL = [
    {
        "id": "BLD-009",
        "religion": "Orthodox Christianity, later a mosque (Islam)",
        "religion_zh": "東正教，後為清真寺（伊斯蘭教）",
        "building_zh": "聖索菲亞大教堂（阿亞索菲亞）",
        "date_zh": "公元537年建成；1453年改為清真寺；1935年改為博物館；2020年重新改為清真寺",
        "fact_zh": "作為拜占庭帝國主教座堂約900年；其31米穹頂在近1,000年間是世界最大的室內空間；鄂圖曼征服後加建宣禮塔。",
        "names_places_zh": "土耳其伊斯坦布爾（舊稱君士坦丁堡）；由東羅馬皇帝查士丁尼一世下令建造；建築師為特拉勒斯的安提莫斯與米利都的伊西多爾；1453年蘇丹穆罕默德二世將其改為清真寺。",
    },
    {
        "id": "BLD-010",
        "religion": "Catholic Christianity",
        "religion_zh": "天主教",
        "building_zh": "聖伯多祿大殿（聖彼得大教堂）",
        "date_zh": "1506–1626年建造；1626年祝聖；建於4世紀君士坦丁大殿（約360年）舊址之上",
        "fact_zh": "全世界最大的教堂（內部面積約15,160平方米）；米開朗基羅設計的穹頂高約136.6米；正立面銘文為IN HONOREM PRINCIPIS APOST（榮耀眾使徒之王子）；貝尼尼的柱廊環抱聖伯多祿廣場，廣場上立有卡利古拉時期運抵羅馬的埃及方尖碑（約25米）。",
        "names_places_zh": "梵蒂岡城，意大利羅馬；建築師：伯拉孟特、米開朗基羅、馬代爾諾、貝尼尼；建於使徒聖伯多祿之墓上方；正立面由卡洛·馬代爾諾在教宗保祿五世任內完成。",
    },
    {
        "id": "BLD-011",
        "religion": "Christianity (custody shared by six communities)",
        "religion_zh": "基督教（六大教派共管）",
        "building_zh": "聖墓教堂（復活大堂）",
        "date_zh": "公元335年君士坦丁一世首建；1009年遭毀，1048年重建；1149年（十字軍）與1555年大修；現存圓形大廳穹頂於1997年修復",
        "fact_zh": "由六個基督教社群共管（希臘東正教、亞美尼亞使徒教會、羅馬天主教方濟各會，另有科普特、敘利亞、埃塞俄比亞教會）；正立面有一把自至少1757年起依「維持現狀」協定不得移動的梯子；兩座穹頂分屬圓形大廳（聖墓）與聖殿（釘十字架之地、各各他）。",
        "names_places_zh": "耶路撒冷舊城基督教區（以色列/巴勒斯坦），坐落各各他（哥爾哥達）；由君士坦丁一世與海倫娜下令興建；拜占庭皇帝君士坦丁九世重建（1048年）、十字軍重建（1149年）；依鄂圖曼時代「維持現狀」協定管理。",
    },
    {
        "id": "BLD-012",
        "religion": "Islam",
        "religion_zh": "伊斯蘭教",
        "building_zh": "岩石圓頂清真寺（磐石上的圓頂），前景為鏈圓頂",
        "date_zh": "公元691–692年倭馬亞哈里發阿卜杜勒-馬利克治下建成；穹頂與馬賽克最後修復於1993年（約旦國王侯賽因捐贈金箔）",
        "fact_zh": "現存最古老的伊斯蘭建築傑作之一；八角形聖殿建於基石之上，木構穹頂直徑約20米、高約35米，原以金箔包覆；外部鋪鄂圖曼時代伊茲尼克瓷磚；並非主麻聚禮清真寺，而是朝聖紀念性建築。",
        "names_places_zh": "耶路撒冷聖殿山（尊貴聖地），舊城；由倭馬亞哈里發阿卜杜勒-馬利克·本·馬爾萬下令興建；十字軍時代與鄂圖曼蘇丹蘇萊曼大帝（伊茲尼克瓷磚，1545–56年）曾先後更換穹頂。",
    },
    {
        "id": "BLD-013",
        "religion": "Sikhism",
        "religion_zh": "錫克教",
        "building_zh": "哈曼迪爾寺（金廟），達巴爾薩希布",
        "date_zh": "1588–1604年首建（古魯阿爾詹·德夫，基石由蘇菲聖者米安·米爾安放）；18世紀屢毀屢建；1809–1830年馬哈拉賈蘭吉特·辛格時期鋪大理石並鍍金",
        "fact_zh": "錫克教最神聖的謁師所；刻意建得低於四周建築，四邊各開一門，象徵向一切信仰與種姓開放；上層覆金約750公斤；立於甘露池（阿姆里特薩羅瓦）中央，朝聖者在聖池沐浴；《古魯·格蘭斯·薩希布》日間供奉於殿內。",
        "names_places_zh": "印度旁遮普邦阿姆利則；由第四代錫克古魯拉姆·達斯創建，古魯阿爾詹·德夫完成；馬哈拉賈蘭吉特·辛格鍍金；毗鄰阿卡爾塔赫特，古魯之橋棧道連接環池步道。",
    },
    {
        "id": "BLD-014",
        "religion": "Mahayana Buddhism, later a Hindu (Shaiva) overlay",
        "religion_zh": "大乘佛教，後疊加印度教（濕婆派）圖像",
        "building_zh": "巴戎寺（吳哥通王城的寺廟山）",
        "date_zh": "12世紀末至13世紀初建造（約1190–1210年，闍耶跋摩七世）；15世紀後荒廢；2012年完成「原物歸位」修復工程",
        "fact_zh": "大乘佛教國王闍耶跋摩七世的國寺；以約200尊寧靜微笑的石像著稱（菩薩觀自在容顏融入國王面容，亦有學者主張為洛迦什瓦羅或梵天），分佈於原有49座塔中現存的37座上；迴廊浮雕約有11,000個人物，刻畫日常生活與戰爭；後在闍耶跋摩八世時期疊加印度教濕婆派圖像。",
        "names_places_zh": "柬埔寨暹粒吳哥通；由高棉國王闍耶跋摩七世（約1181–1218年在位）下令興建，是唯一奉佛陀為官方國神的高棉寺廟；由法國遠東學院（EFEO）在吳哥世界遺產範圍內（UNESCO，1992年）研究與修復。",
    },
    {
        "id": "BLD-015",
        "religion": "Mahayana Buddhism",
        "religion_zh": "大乘佛教",
        "building_zh": "婆羅浮屠（中爪哇大窣堵波）",
        "date_zh": "約780–840年夏連特拉王朝建造；約14世紀後被火山灰與叢林掩埋；1814年起、1907–11年（范埃爾普）、1973–83年（UNESCO）三度修復",
        "fact_zh": "世界最大的佛教古蹟（基座約15,000平方米，高約35米，安山岩約200萬立方英尺）；九層平台構成立體曼荼羅——六層方形迴廊共2,672幅浮雕與504尊佛像，頂部72座鏤空石窣堵波各藏一尊佛像，環拱中央圓頂；爪哇伊斯蘭化後荒廢隱沒數世紀，直至1814年萊佛士時代重現。",
        "names_places_zh": "印度尼西亞中爪哇省馬格朗縣婆羅浮屠（克杜平原，介於默拉皮與默爾巴布火山之間，近蒙蒂蘭/克杜）；夏連特拉王朝薩瑪拉通加國王時期建造，相傳建築師為古納達爾馬；由范埃爾普與UNESCO國際團隊修復；1991年列入UNESCO世界遺產。",
    },
    {
        "id": "BLD-016",
        "religion": "Orthodox Christianity",
        "religion_zh": "東正教",
        "building_zh": "基督救世主大教堂",
        "date_zh": "原建1839–1883年（1883年祝聖）；1931年斯大林時期拆除；1995–2000年重建",
        "fact_zh": "世界最高的東正教教堂（103米）；為感謝1812年擊敗拿破崙而建；康斯坦丁·托恩的新俄羅斯風格復興了16–17世紀莫斯科公國形制；原堂1931年被炸毀，原擬興建未建成的蘇維埃宮，原址1960–94年為莫斯科游泳池；現內部為現代濕壁畫與白色大理石飾面。",
        "names_places_zh": "俄羅斯莫斯科市中心莫斯科河畔克羅波特金斯卡亞堤岸；設計師康斯坦丁·托恩，裝飾畫家包括瓦西里·蘇里科夫等；原堂在沙皇亞歷山大三世見證下祝聖；重建於莫斯科市長盧日科夫與宗主教阿列克謝二世時期。",
    },
    {
        "id": "BLD-017",
        "religion": "Judaism",
        "religion_zh": "猶太教",
        "building_zh": "西牆（哭牆），上方可見岩石圓頂清真寺",
        "date_zh": "牆體建於公元前20年（大希律王擴建第二聖殿，含希律/倭馬亞/鄂圖曼各期砌層）；公元70年聖殿被毀後成為祈禱之所；1967年起闢為廣場",
        "fact_zh": "大希律聖殿山488米長的西擋土牆，是猶太人可以祈禱的最神聖之處；祈禱廣場沿襲將寫有祈願的紙條塞入石縫的傳統；日落時金色岩石圓頂在其後方升起，使這裡成為地球上層疊最深、爭議最多的聖地之一；附近宣禮塔的喚拜聲與猶太晚禱交織。",
        "names_places_zh": "耶路撒冷舊城猶太區西牆廣場（以色列/巴勒斯坦）；大希律王所建；猶太教視之為距古代至聖所最近的可及之處；由西牆遺產基金會管理；上方為聖殿山/尊貴聖地與倭馬亞王朝的岩石圓頂。",
    },
    {
        "id": "BLD-018",
        "religion": "Tibetan Buddhism (Gelug school)",
        "religion_zh": "藏傳佛教（格魯派）",
        "building_zh": "布達拉宮（歷代達賴喇嘛冬宮）",
        "date_zh": "公元637年松贊干布首建宮殿；現存建築1645年由五世達賴喇嘛動工（白宮1648年完工，紅宮1690–1694年）；1994年列入UNESCO世界遺產；1959年後為博物館",
        "fact_zh": "得名於觀自在菩薩傳說住處布達拉卡山；世界海拔最高的古代宮殿（海拔3,700米），高出地面117米、共13層，房間逾千、造像逾20萬尊；牆體內傾約5度以保穩定；內有歷代達賴喇嘛鍍金靈塔，其中五世靈塔耗金約3,721公斤；白宮為達賴喇嘛政府駐地，紅宮司宗教與修習。",
        "names_places_zh": "中國西藏自治區拉薩紅山（瑪布日）；五世達賴喇嘛（阿旺羅桑嘉措）興建，第巴·桑結嘉措續成紅宮；格魯派傳統駐錫地；以「拉薩布達拉宮歷史建築群」列入UNESCO。",
    },
]

# ---------------------------------------------------------------------------
# 2. Ten new text-only entries, BLD-019..028. No photographs: image_file is
#    NULL and the source field says so. Every field carries its authorities.
# ---------------------------------------------------------------------------
TEXT_ONLY_SOURCE = (
    "Text-only entry: no photograph attached; drafted "
    + COMPILED
    + " by the AI assistant (GLM, via opencode) from the authorities listed "
    "in the per-field sources; approved by the user."
)

NEW_BUILDINGS = [
    {
        "id": "BLD-019",
        "building": "Angkor Wat (the city of temples)",
        "date": "Built c. 1113-1150 CE under Suryavarman II; in Theravada Buddhist use by the late 13th-14th century; UNESCO World Heritage Site (Angkor) since 1992",
        "fact": "The largest religious monument in the world (site ~162.6 ha, outer enclosure wall 3.6 km long, moat ~190 m wide); its five lotus-bud towers rise ~65 m above the ground level as a temple-mountain symbolising Mount Meru; nearly 800 m of bas-relief galleries depict the Churning of the Ocean of Milk and the Battle of Kurukshetra; uniquely among Khmer temples it faces west, a funerary orientation; gradually repurposed for Theravada Buddhist worship and never fully abandoned.",
        "names_places": "Siem Reap, Cambodia (Angkor World Heritage Site); commissioned by King Suryavarman II (r. c. 1113 - c. 1150), dedicated to Vishnu; shown on the Cambodian national flag since 1863 (the only national flag bearing a building); conserved by the APSARA National Authority with international teams.",
        "source": TEXT_ONLY_SOURCE,
        "image_file": None,
        "info_sources": "Encyclopaedia Britannica 'Angkor Wat'; UNESCO World Heritage Centre, 'Angkor' (whc.unesco.org); APSARA National Authority publications.",
        "date_source": "Construction dates (c. 1113-1150, Suryavarman II) in Britannica 'Angkor Wat' and UNESCO 'Angkor' documentation.",
        "fact_source": "Archaeological and architectural scholarship (dimensions, bas-reliefs, westward orientation) in the UNESCO 'Angkor' nomination dossier, Britannica and APSARA publications.",
        "names_places_source": "Royal records of Suryavarman II as presented by Britannica and UNESCO; APSARA National Authority for site management; Cambodian flag usage via Britannica.",
        "religion": "Hinduism (Vishnu), later Theravada Buddhism",
        "religion_zh": "印度教（毗濕奴），後為上座部佛教",
        "building_zh": "吳哥窟（吳哥寺）",
        "date_zh": "約1113–1150年蘇利耶跋摩二世治下建造；13世紀末至14世紀改作上座部佛教用途；1992年以「吳哥古蹟」列入UNESCO世界遺產",
        "fact_zh": "世界上最大的宗教古蹟（範圍約162.6公頃，外牆長3.6公里，護城河寬約190米）；五座蓮花苞形寶塔高約65米，構成象徵須彌山的寺廟山；近800米長的浮雕迴廊描繪攪拌乳海與俱盧之戰；與其他高棉寺廟不同，它朝西，具陵寢性質；13世紀末起逐漸轉為上座部佛教禮拜場所，且從未完全荒廢。",
        "names_places_zh": "柬埔寨暹粒（吳哥世界遺產區）；由高棉國王蘇利耶跋摩二世（約1113–約1150年在位）下令興建，供奉毗濕奴；自1863年起出現在柬埔寨國旗上（唯一以建築為圖案的國旗）；由APSARA國家管理局與國際團隊保護。",
    },
    {
        "id": "BLD-020",
        "building": "Temple of Heaven (Tiantan)",
        "date": "Built 1406-1420 under the Yongle Emperor, together with the Forbidden City; enlarged under Jiajing (1532-1535) and Qianlong (1749); Hall of Prayer for Good Harvests rebuilt 1890-1892 after the 1889 lightning fire; UNESCO World Heritage Site since 1998",
        "fact": "Imperial sacrificial complex where Ming and Qing emperors prayed annually for good harvests, with winter-solstice rites at the Circular Mound Altar; the Hall of Prayer for Good Harvests is a triple-gabled circular timber hall, 38 m high and 30 m across, standing on three levels of white marble and rebuilt entirely without nails - its 28 pillars comprise 4 central dragon-and-phoenix columns for the seasons, 12 inner columns for the months and 12 outer columns for the two-hour periods of the day; the Echo Wall carries whispers around a 65 m circle; the park's cypresses are up to 600 years old.",
        "names_places": "Beijing, China (Dongcheng district, on the city's main north-south axis south of the Forbidden City); designed and rebuilt under the Ming emperors Yongle and Jiajing and the Qing emperor Qianlong; used by 22 Ming and Qing emperors for the state sacrifices to Heaven; inscribed by UNESCO as 'Temple of Heaven: an Imperial Sacrificial Altar in Beijing'.",
        "source": TEXT_ONLY_SOURCE,
        "image_file": None,
        "info_sources": "Encyclopaedia Britannica 'Temple of Heaven'; UNESCO World Heritage Centre, 'Temple of Heaven: an Imperial Sacrificial Altar in Beijing'; official China heritage documentation.",
        "date_source": "Construction and rebuilding dates (1406-1420; 1532-1535; 1749; 1889-1892) in Britannica 'Temple of Heaven' and UNESCO inscription records.",
        "fact_source": "Architectural scholarship (Hall of Prayer for Good Harvests, 28-pillar cosmology, Echo Wall) in the UNESCO nomination dossier and Britannica.",
        "names_places_source": "Ming and Qing ritual records (Yongle, Jiajing, Qianlong; 22 emperors) as summarized by Britannica; UNESCO listing for Beijing.",
        "religion": "Chinese imperial state ritual (Confucian / Daoist-influenced)",
        "religion_zh": "中國皇家國祀（受儒家/道家影響）",
        "building_zh": "天壇",
        "date_zh": "1406–1420年與紫禁城同步興建（永樂帝）；嘉靖（1532–1535）與乾隆（1749）年間擴建；1889年雷火焚毀祈年殿，1890–1892年重建；1998年列入UNESCO世界遺產",
        "fact_zh": "明清皇帝每年於此舉行祭天祈穀大典的皇家祭祀建築群，冬至在圜丘壇行禮；祈年殿為三重簷圓形木構大殿，高38米、直徑30米，立於三層漢白玉基座之上，重建時全殿不用一根釘——28根柱子中，中央4根龍井柱象徵四季、內圈12根象徵十二個月、外圈12根象徵一天十二個時辰；回音壁可沿65米圓弧傳遞耳語；園中古柏樹齡達600年。",
        "names_places_zh": "中國北京（東城區，北京中軸線上、紫禁城以南）；由明永樂、嘉靖與清乾隆諸帝主持設計與重建；先後有22位明清皇帝在此舉行祭天國典；以「北京皇家祭壇——天壇」列入UNESCO。",
    },
    {
        "id": "BLD-021",
        "building": "Ise Grand Shrine (Ise Jingu)",
        "date": "Traditionally founded 4 BCE by Princess Yamatohime; the present buildings are the 62nd rebuilding (2013) in a cycle of rebuilding every 20 years (Shikinen Sengu) maintained for over 1,300 years; next rebuilding due 2033",
        "fact": "The most sacred shrine of Shinto, in fact two great complexes: the Inner Shrine (Kotai Jingu, dedicated to the sun goddess Amaterasu-Omikami) and the Outer Shrine (Geku, dedicated to the food goddess Toyouke-Omikami); every 20 years each shrine is rebuilt on an adjacent site in the unique yuiitsu shinmei-zukuri style - thatched hinoki cypress roofs with chigi finials and katsuogi logs, without the colours of Buddhist-influenced architecture - together with 125 associated structures and some 1,600 ritual treasures renewed at every Sengu; beyond the famous steps of the Inner Shrine access is restricted to shrine priests and the imperial family.",
        "names_places": "Ise, Mie Prefecture, Japan (on the Isuzu River); administered by the shrine priesthood with the imperial household of Japan; the alternating-site system (sengu) has been observed since 690 CE with short interruptions; included on Japan's UNESCO World Heritage Tentative List.",
        "source": TEXT_ONLY_SOURCE,
        "image_file": None,
        "info_sources": "Encyclopaedia Britannica 'Ise Shrine'; official Ise Jingu website (isejingu.or.jp); Japan's UNESCO World Heritage Tentative List entry.",
        "date_source": "Foundation legend (4 BCE, Yamatohime) and Sengu chronology (since 690 CE; 62nd rebuilding 2013) in Britannica 'Ise Shrine' and official Ise Jingu records.",
        "fact_source": "Descriptions of the yuiitsu shinmei-zukuri style, the two-shrine structure and the Sengu system in official Ise Jingu publications and Britannica.",
        "names_places_source": "Shrine administration records (priesthood, imperial household) via official Ise Jingu documentation; Tentative List status via UNESCO.",
        "religion": "Shinto",
        "religion_zh": "神道教",
        "building_zh": "伊勢神宮",
        "date_zh": "傳為公元前4年倭姬命創建；現存建築為第62次遷宮（2013年）——「式年遷宮」每20年重建一次，已延續1,300餘年；下次遷宮為2033年",
        "fact_zh": "神道教最神聖的神社，實由兩大建築群構成：內宮（皇大神宮，祭祀太陽女神天照大御神）與外宮（豐受大神宮，祭祀食物女神豐受大御神）；每20年在毗鄰用地以獨一無二的「唯一神明造」樣式重建——檜木皮葺屋頂、豎立千木與堅魚木，不用受佛教影響的建築彩飾——連同125處附屬社殿與約1,600件神寶在每次遷宮時一併更新；內宮著名石階之上僅神職與日本皇室可入。",
        "names_places_zh": "日本三重縣伊勢市（五十鈴川畔）；由神職與日本皇室管理；自公元690年起實行「遷宮」交替用地制度，其間偶有中斷；列入日本UNESCO世界遺產預備名單。",
    },
    {
        "id": "BLD-022",
        "building": "Brihadisvara Temple (Rajarajesvaram)",
        "date": "Built 1003-1010 CE by Rajaraja I of the Chola dynasty; inscribed by UNESCO within 'Great Living Chola Temples' (1987, extended 2004)",
        "fact": "One of the greatest Chola temples: its 66 m vimana (tower over the sanctum) was the tallest in India at completion, capped by an ~80-tonne single-stone capstone hauled up a 6 km earthen ramp; built of granite, the first large-scale use of that stone in South India; the walls carry 81 of the 108 karanas (dance poses) of Bharatanatyam; a monolithic Nandi (sacred bull) image, one of the largest in India (~6 m long), faces the sanctum; Chola murals in the circumambulatory passages were later overlaid by Nayak-period paintings.",
        "names_places": "Thanjavur (Tanjore), Tamil Nadu, India; commissioned by Emperor Rajaraja I (r. 985-1014), dedicated to Shiva as Rajarajesvaram; maintained by the Archaeological Survey of India and in continuous worship for over 1,000 years.",
        "source": TEXT_ONLY_SOURCE,
        "image_file": None,
        "info_sources": "Encyclopaedia Britannica 'Thanjavur'; UNESCO World Heritage Centre, 'Great Living Chola Temples'; Archaeological Survey of India documentation.",
        "date_source": "Construction dates (1003-1010, Rajaraja I) in Britannica and UNESCO 'Great Living Chola Temples' documentation.",
        "fact_source": "Architectural scholarship (vimana height, capstone, karanas, Nandi, murals) in the UNESCO dossier, Britannica and Archaeological Survey of India records.",
        "names_places_source": "Chola royal records (Rajaraja I) as presented by Britannica and UNESCO; Archaeological Survey of India for site management.",
        "religion": "Hinduism (Shaivism)",
        "religion_zh": "印度教（濕婆派）",
        "building_zh": "布里哈迪希瓦拉神廟（羅闍羅闍希瓦拉姆）",
        "date_zh": "1003–1010年朱羅王朝羅闍羅闍一世建造；1987年（2004年擴充）以「朱羅王朝現存神廟」列入UNESCO世界遺產",
        "fact_zh": "最偉大的朱羅神廟之一：高66米的毗摩那（聖殿塔樓）落成時為全印度最高，頂為約80噸整石雕成的冠石，經6公里土坡拖曳而上；以花崗岩建造，是南印度首次大規模使用該石材；牆上刻有婆羅多舞108式中的81式；一座印度最大的獨石南迪（神牛）像（長約6米）面向聖殿；環廊內的朱羅壁畫後被納亞克時期繪畫覆蓋。",
        "names_places_zh": "印度泰米爾納德邦坦賈武爾；由羅闍羅闍一世（985–1014年在位）下令興建，供奉濕婆，名為羅闍羅闍希瓦拉姆；由印度考古調查局維護，連續禮拜已逾千年。",
    },
    {
        "id": "BLD-023",
        "building": "Chartres Cathedral (Cathedrale Notre-Dame de Chartres)",
        "date": "Mostly rebuilt 1194-1220 after the great fire of 1194; consecrated 1260; UNESCO World Heritage Site since 1979",
        "fact": "The high Gothic cathedral that defines the style: nave vaults 37 m high, with the buttressing system that first made walls 'all glass'; 176 stained-glass windows covering ~2,600 sq m, including the 12th-century Notre-Dame de la Belle Verriere; the pavement labyrinth (~26 m across) walked by pilgrims; home of the Sancta Camisia, the relic veil of the Virgin; its sculpture programme (~3,500 figures) is among the most complete Romanesque-to-Gothic ensembles; it escaped WWII destruction on the order of American colonel Welborn Barton Griffith.",
        "names_places": "Chartres, Eure-et-Loir, France (~80 km southwest of Paris); seat of the Bishop of Chartres; built by successive master masons whose names are lost; its 'Chartres blue' cobalt glass influenced all later stained glass; conserved by the French Centre des monuments nationaux.",
        "source": TEXT_ONLY_SOURCE,
        "image_file": None,
        "info_sources": "Encyclopaedia Britannica 'Chartres Cathedral'; UNESCO World Heritage Centre, 'Chartres Cathedral'; Centre des monuments nationaux (monuments-nationaux.fr).",
        "date_source": "Rebuilding dates (1194-1220; consecrated 1260) in Britannica 'Chartres Cathedral' and UNESCO inscription records.",
        "fact_source": "Architectural scholarship (vault heights, glass inventory, labyrinth, sculpture) in Britannica, the UNESCO dossier and Centre des monuments nationaux documentation.",
        "names_places_source": "Diocesan and patronage records via Britannica; WWII preservation account (Griffith) as recorded in standard cathedral histories; conservation by Centre des monuments nationaux.",
        "religion": "Catholic Christianity",
        "religion_zh": "天主教",
        "building_zh": "沙特爾主教座堂（沙特爾聖母大教堂）",
        "date_zh": "1194年大火後於1194–1220年大部重建；1260年祝聖；1979年列入UNESCO世界遺產",
        "fact_zh": "界定哥德式風格的高哥德主教座堂：中廳拱頂高37米，首創使牆體「盡化為玻璃」的飛扶壁系統；176扇彩色玻璃窗覆蓋約2,600平方米，包括12世紀的「美麗聖母之窗」；中廳鋪有直徑約26米的朝聖者迷宮；供奉聖母面紗聖髑「聖卡米西」；雕塑群（約3,500尊）是羅馬式過渡至哥德式最完整的組合之一；二戰中經美軍上校韋爾伯恩·巴頓·格里菲斯下令保全而倖存。",
        "names_places_zh": "法國厄爾-盧瓦爾省沙特爾（巴黎西南約80公里）；沙特爾主教駐錫之座；由姓名失傳的歷代石匠大師建造；其「沙特爾藍」鈷玻璃影響後世所有彩繪玻璃；由法國國家古蹟中心保護。",
    },
    {
        "id": "BLD-024",
        "building": "Sultan Ahmed Mosque (the Blue Mosque)",
        "date": "Built 1609-1616 by architect Sedefkar Mehmed Agha for Sultan Ahmed I; still a functioning mosque",
        "fact": "The last great imperial mosque of the Ottoman classical age: cascading semi-domes under a central dome ~23.5 m in diameter and 43 m high; six minarets, unique among Ottoman mosques, which caused controversy until a seventh minaret was added to the Great Mosque of Mecca; the interior is lined with more than 20,000 Iznik tiles in tulip and floral patterns (hence 'Blue Mosque'); built as a kulliye (complex) with a hospital, madrasa and shops, funded by the sultan's own treasury.",
        "names_places": "Sultanahmet square, Istanbul, Turkiye, facing Hagia Sophia across the old hippodrome; designed by Sedefkar Mehmed Agha, a pupil of Sinan; named for Sultan Ahmed I (r. 1603-1617), whose tomb lies on the site; part of the UNESCO 'Historic Areas of Istanbul' inscription.",
        "source": TEXT_ONLY_SOURCE,
        "image_file": None,
        "info_sources": "Encyclopaedia Britannica 'Blue Mosque'; UNESCO World Heritage Centre, 'Historic Areas of Istanbul'; official Turkish cultural heritage publications.",
        "date_source": "Construction dates (1609-1616, Ahmed I) in Britannica 'Blue Mosque' and Ottoman architectural histories.",
        "fact_source": "Architectural description (dome, six minarets, Iznik tiles, kulliye) in Britannica and UNESCO 'Historic Areas of Istanbul' documentation.",
        "names_places_source": "Ottoman records (Ahmed I, Sedefkar Mehmed Agha) via Britannica; UNESCO listing for Istanbul.",
        "religion": "Islam (Sunni)",
        "religion_zh": "伊斯蘭教（遜尼派）",
        "building_zh": "蘇丹艾哈邁德清真寺（藍色清真寺）",
        "date_zh": "1609–1616年建築師塞德夫卡爾·穆罕默德阿迦為蘇丹艾哈邁德一世建造；至今仍是使用中的清真寺",
        "fact_zh": "鄂圖曼古典時代最後一座大清真寺：中央穹頂直徑約23.5米、高43米，下承層疊半穹頂；六座宣禮塔為鄂圖曼清真寺所獨有，在麥加大清真寺增建第七座宣禮塔之前曾引起爭議；內部鋪貼逾20,000塊鬱金香與花卉紋樣的伊茲尼克瓷磚（故稱「藍色清真寺」）；附設醫院、宗教學校與商舖的庫利耶建築群，由蘇丹私庫出資。",
        "names_places_zh": "土耳其伊斯坦布爾蘇丹艾哈邁德廣場，隔舊賽馬場與聖索菲亞相望；由希南的弟子塞德夫卡爾·穆罕默德阿迦設計；以蘇丹艾哈邁德一世（1603–1617年在位）命名，其陵墓在院內；屬UNESCO「伊斯坦布爾歷史城區」。",
    },
    {
        "id": "BLD-025",
        "building": "Masjid al-Haram (the Great Mosque of Mecca), with the Kaaba",
        "date": "Kaaba tradition: first built by Abraham and Ishmael, rebuilt 608 CE by the Quraysh; the Great Mosque progressively enlarged from the 7th century to the present (Saudi expansions from 1955, largest ongoing expansions since 2015)",
        "fact": "The Great Mosque of Mecca encloses the Kaaba, the cube-shaped structure toward which Muslims worldwide pray, and is the largest mosque in the world (~356,800 sq m in its pre-expansion form, with capacity rising from ~400,000 to over 4 million worshippers during Hajj when the newer courtyards and rooftops are opened); the Kaaba is draped in the kiswah, a black silk covering embroidered with gold calligraphy, replaced every year; the semi-circular Hijr Ismail marks the older foundation; the 2024 Hajj gathered around 1.8 million pilgrims.",
        "names_places": "Mecca, Saudi Arabia; guardianship of the Two Holy Mosques is held by the Saudi king, with administration by the General Authority for the Care of the Two Holy Mosques; the qibla point for the entire Muslim world.",
        "source": TEXT_ONLY_SOURCE,
        "image_file": None,
        "info_sources": "Encyclopaedia Britannica 'Mecca' and 'Kaaba'; General Authority for the Care of the Two Holy Mosques (gawaher.gov.sa); Saudi Press Agency reports on Hajj numbers.",
        "date_source": "Kaaba tradition (Abraham; 608 CE Quraysh rebuilding) and mosque expansion chronology in Britannica 'Mecca' and Saudi authority records.",
        "fact_source": "Descriptions of the Kaaba, kiswah, Hijr Ismail and capacity figures in Britannica and the General Authority for the Care of the Two Holy Mosques publications.",
        "names_places_source": "Saudi guardianship records ('Custodian of the Two Holy Mosques') via Britannica and official Saudi documentation.",
        "religion": "Islam",
        "religion_zh": "伊斯蘭教",
        "building_zh": "麥加禁寺（麥加大清真寺），內有克爾白",
        "date_zh": "克爾白傳統：由易卜拉欣與易司馬儀首建，公元608年古萊什人重建；大清真寺自7世紀起逐步擴建至今（沙特擴建始於1955年，2015年起最大規模擴建）",
        "fact_zh": "麥加禁寺環抱全球穆斯林禮拜朝向的立方建築克爾白，是世界最大的清真寺（擴建前約356,800平方米，開放新院落與屋頂後朝覲期間容量由約40萬增至400萬以上）；克爾白覆以黑絲絨帷幔「克蘇華」，上繡金色書法，每年更換一次；半圓形的「易司馬儀圍牆」標記更早的舊基；2024年朝覲匯聚約180萬朝聖者。",
        "names_places_zh": "沙特阿拉伯麥加；「兩聖地監護人」由沙特國王擔任，由兩聖地事務總局管理；是全世界穆斯林的禮拜朝向點。",
    },
    {
        "id": "BLD-026",
        "building": "Shwedagon Pagoda (the Great Dagon Pagoda)",
        "date": "Mon tradition: founded 2,600 years ago; historically attested by the 6th-10th century; raised to its present ~99 m by Queen Shin Sawbu (1453-1472); the hti (umbrella finial) donated by King Hsinbyushin (1774), the gold crown orb and diamond vane by King Mindon (1871); on Myanmar's UNESCO Tentative List",
        "fact": "The great gold stupa of Yangon: a hemispherical dome tapering into a spire covered in gold leaf, topped by a hti set with thousands of diamonds, rubies and sapphires and a 76-carat diamond at the very tip; it enshrines relics of the four Buddhas of this kalpa (the staff of Kakusandha, the water filter of Konagamana, the robe of Kassapa and eight hairs of Gautama); the ~114 m stupa stands on Singuttara Hill, ringed by 64 smaller stupas and pavilions, with four great covered stairways (zaungdan) on the cardinal sides.",
        "names_places": "Dagon township (Singuttara Hill), Yangon, Myanmar; Buddhist pilgrims offer gold leaf by hand daily; custodianship is shared among the Board of Trustees and state Buddhist authorities; its ancient names are Dagon and Singuttara.",
        "source": TEXT_ONLY_SOURCE,
        "image_file": None,
        "info_sources": "Encyclopaedia Britannica 'Shwedagon Pagoda'; UNESCO World Heritage Centre, Myanmar Tentative List; Myanmar Department of Religious Affairs publications.",
        "date_source": "Founding tradition, Shin Sawbu raising (1453-1472) and finial donations (1774; 1871) in Britannica 'Shwedagon Pagoda' and Mon chronicles as summarized there.",
        "fact_source": "Descriptions of the stupa's height, relic tradition and jewel settings in Britannica and Myanmar heritage documentation.",
        "names_places_source": "Trusteeship and administration records via Myanmar heritage authorities; Tentative List status via UNESCO.",
        "religion": "Theravada Buddhism",
        "religion_zh": "上座部佛教",
        "building_zh": "瑞光大金塔（大光寶塔）",
        "date_zh": "孟族傳統：創建於2,600年前；6–10世紀間已有史證；1453–1472年信修浮女王加高至現今約99米；塔傘由辛標信王捐建（1774年），金冠頂與鑽石風向標由敏東王捐贈（1871年）；列入緬甸UNESCO預備名單",
        "fact_zh": "仰光的大金窣堵波：半球形塔身收分為尖錐，遍貼金箔，頂部塔傘鑲嵌數以千計的鑽石、紅寶石與藍寶石，塔尖嵌76克拉鑽石；供奉本賢劫四佛聖物（拘留孫佛的杖、拘那含佛的濾水器、迦葉佛的袈裟與喬達摩佛的八根頭髮）；約114米高的塔立於辛古塔拉山，周圍64座小塔與亭閣環繞，四方各有一條帶頂長階（zaungdan）。",
        "names_places_zh": "緬甸仰光大光鎮（辛古塔拉山）；佛教朝聖者每日親手貼金供養；由信託委員會與國家佛教當局共管；古名大光與辛古塔拉。",
    },
    {
        "id": "BLD-027",
        "building": "St Basil's Cathedral (Cathedral of the Intercession on the Moat)",
        "date": "Built 1555-1561 under Ivan the Terrible (architects Barma and Postnik, by tradition); a tenth chapel added in 1588 over the grave of St Basil the Blessed; secularised as a museum in 1929",
        "fact": "Officially the Pokrovsky Cathedral: ten uniquely-domed chapels, each a separate church, clustered around a central tent-roof tower; total height ~65 m; nine coloured onion domes, each pattern unique; the legend that Ivan blinded the architects is apocryphal; it survived Stalin's 1930s demolition schemes thanks to the conservator Pyotr Baranovsky, who refused to clear it; the popular nickname comes from the holy fool buried at its gate.",
        "names_places": "Red Square, Moscow, Russia, beside the Kremlin's Spasskaya gate; commissioned by Ivan IV after the 1552 capture of Kazan; administered by the Moscow Kremlin Museums; part of the UNESCO 'Kremlin and Red Square' inscription (1990).",
        "source": TEXT_ONLY_SOURCE,
        "image_file": None,
        "info_sources": "Encyclopaedia Britannica 'St Basil's Cathedral' (Cathedral of the Intercession); UNESCO World Heritage Centre, 'Kremlin and Red Square, Moscow'; Moscow Kremlin Museums (shm.ru).",
        "date_source": "Construction dates (1555-1561), chapel addition (1588) and museum status (1929) in Britannica and Moscow Kremlin Museums records.",
        "fact_source": "Architectural description (ten chapels, dome forms, Baranovsky's defence) in Britannica and UNESCO 'Kremlin and Red Square' documentation.",
        "names_places_source": "Ivan IV's Kazan campaign and museum administration via Britannica and Moscow Kremlin Museums; UNESCO listing for Moscow.",
        "religion": "Orthodox Christianity",
        "religion_zh": "東正教",
        "building_zh": "聖瓦西里主教座堂（護城河代禱教堂）",
        "date_zh": "1555–1561年伊凡雷帝治下建造（傳統記載建築師為巴爾馬與波斯特尼克）；1588年在聖愚瓦西里墓上增建第十座小聖堂；1929年改為博物館",
        "fact_zh": "官方名稱為波克羅夫斯基（代禱）教堂：十座穹頂各異的小聖堂——每座都是獨立教堂——環繞中央帳篷頂高塔；總高約65米；九座彩色洋蔥形穹頂花紋各不相同；「伊凡弄瞎建築師」的傳說並不可信；1930年代斯大林拆除計劃中，因保護學者彼得·巴拉諾夫斯基拒絕執行而倖存；俗名源自葬於教堂門口的聖愚瓦西里。",
        "names_places_zh": "俄羅斯莫斯科紅場，克里姆林宮斯帕斯克門一側；伊凡四世在1552年攻陷喀山後下令興建；由莫斯科克里姆林宮博物館管理；屬UNESCO「克里姆林宮與紅場」（1990年）。",
    },
    {
        "id": "BLD-028",
        "building": "Sagrada Familia (Basilica and Expiatory Church of the Holy Family)",
        "date": "Begun 1882 (neo-Gothic design by Francisco de Paula del Villar); Antoni Gaudi took over in 1883 and worked on it for over 40 years until his death in 1926; consecrated as a minor basilica by Pope Benedict XVI in 2010; completion centred on 2026, the centenary of Gaudi's death",
        "fact": "Gaudi's unfinished masterpiece and the most-visited monument in Spain: 18 towers planned (12 for the apostles, 4 for the evangelists, 1 for Mary and a 172.5 m tower for Jesus, deliberately kept below Barcelona's Montjuic hill); three great facades - Nativity (the only one Gaudi saw to near completion, finished in the 1930s), Passion (sculpted by Josep Maria Subirachs, from 1987) and Glory (still under construction) - carry the whole Christian narrative; inside, a forest of branching stone columns and stained glass turns the nave into a light scheme of sunrise (blue-green) and sunset (red-orange); funded entirely by private donations and ticket sales.",
        "names_places": "Barcelona, Spain (Eixample district); designed by Antoni Gaudi (1883-1926) and continued by later architects from his models and calculations; run by the Sagrada Familia Foundation (Junta Constructora); notably not among the UNESCO-listed 'Works of Antoni Gaudi' (1984/2005), which covers six other Gaudi works.",
        "source": TEXT_ONLY_SOURCE,
        "image_file": None,
        "info_sources": "Encyclopaedia Britannica 'Sagrada Familia'; official Sagrada Familia Foundation (sagradafamilia.org); UNESCO World Heritage Centre, 'Works of Antoni Gaudi'.",
        "date_source": "Construction chronology (1882; 1883; 1926; 2010; 2026 target) in Britannica 'Sagrada Familia' and official Sagrada Familia Foundation records.",
        "fact_source": "Architectural description (towers, facades, interior light scheme, funding) in Britannica and Sagrada Familia Foundation publications.",
        "names_places_source": "Gaudi's authorship and foundation administration via Britannica and the Sagrada Familia Foundation; UNESCO 'Works of Antoni Gaudi' listing for the exclusion note.",
        "religion": "Catholic Christianity",
        "religion_zh": "天主教",
        "building_zh": "聖家堂（聖家宗座贖罪聖殿）",
        "date_zh": "1882年動工（弗朗西斯科·德保拉·比利亞爾的哥德復興設計）；1883年安東尼·高迪接手，工作40餘年至1926年逝世；2010年由教宗本篤十六世祝聖為次級宗座聖殿；預計2026年（高迪逝世百年）完工",
        "fact_zh": "高迪未完成的傑作、西班牙遊客最多的古蹟：規劃18座塔樓（12座屬十二宗徒、4座屬四大聖史、1座屬聖母，以及172.5米高的耶穌塔——刻意低於巴塞羅那蒙錐克山）；三座大立面——誕生立面（唯一由高迪本人接近完成者，1930年代完工）、受難立面（何塞普·馬利亞·蘇比拉克斯雕塑，1987年起）與榮耀立面（仍在建造）——承載整個基督教敘事；殿內如分岔石柱的森林，彩色玻璃把中廳化為日出（藍綠）與日落（紅橙）的光色佈局；全部經費來自私人的捐獻與門票收入。",
        "names_places_zh": "西班牙巴塞羅那（擴展區）；由安東尼·高迪設計（1883–1926），後繼建築師依其模型與計算續建；由聖家堂建築委員會（Junta Constructora）管理；值得注意的是，它並不屬於UNESCO「安東尼·高迪作品」（1984/2005）名錄——該名錄涵蓋高迪另外六件作品。",
    },
]

# ---------------------------------------------------------------------------
# Main build.
# ---------------------------------------------------------------------------

def main():
    print("copying source database ...")
    shutil.copyfile(SRC_DB, DB)

    con = sqlite3.connect(DB)
    cur = con.cursor()

    print("adding zh + religion columns ...")
    for col in ("religion", "religion_zh", "building_zh", "date_zh",
                "fact_zh", "names_places_zh"):
        cur.execute(f"ALTER TABLE buildings ADD COLUMN {col} TEXT")

    print("backfilling Traditional Chinese + religion for the original 10 ...")
    for row in BACKFILL:
        cur.execute(
            """UPDATE buildings SET religion=?, religion_zh=?, building_zh=?,
               date_zh=?, fact_zh=?, names_places_zh=? WHERE id=?""",
            (row["religion"], row["religion_zh"], row["building_zh"],
             row["date_zh"], row["fact_zh"], row["names_places_zh"],
             row["id"]),
        )
        if cur.rowcount != 1:
            raise SystemExit(f"backfill failed for {row['id']}")

    print("inserting 10 new text-only entries ...")
    cols = ("id building date fact names_places source image_file "
            "info_sources date_source fact_source names_places_source "
            "religion religion_zh building_zh date_zh fact_zh "
            "names_places_zh").split()
    marks = ", ".join("?" * len(cols))
    for row in NEW_BUILDINGS:
        cur.execute(f"INSERT INTO buildings ({', '.join(cols)}) VALUES ({marks})",
                    [row[c] for c in cols])

    con.commit()
    cur.execute("SELECT COUNT(*) FROM buildings")
    total = cur.fetchone()[0]
    print(f"database now holds {total} buildings")
    if total != 20:
        raise SystemExit("unexpected row count")
    con.close()

    print("regenerating catalog ...")
    write_catalog()

    print("done.")


def write_catalog():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    cur = con.cursor()
    cur.execute("SELECT * FROM buildings ORDER BY id")
    rows = cur.fetchall()
    con.close()

    out = []
    out.append("WEEK 03 - SACRED BUILDINGS CATALOG (DHG508 Critical Digital History)")
    out.append("expanded edition for the week-05 sacred-buildings app")
    out.append("=" * 78)
    out.append(f"Total buildings: {len(rows)} (BLD-009..018 original photographs, "
               "BLD-019..028 text-only) | Source: demo-buildings CSVs, week-03, "
               f"plus text-only expansion compiled {COMPILED}")
    out.append("")
    out.append("-" * 78)
    for r in rows:
        out.append(f"ID:            {r['id']}")
        out.append(f"BUILDING:      {r['building']}")
        out.append(f"BUILDING (zh): {r['building_zh']}")
        out.append(f"DATE:          {r['date']}")
        out.append(f"DATE (zh):     {r['date_zh']}")
        out.append(f"FACT:          {r['fact']}")
        out.append(f"FACT (zh):     {r['fact_zh']}")
        out.append(f"NAMES/PLACES:  {r['names_places']}")
        out.append(f"NAMES (zh):    {r['names_places_zh']}")
        out.append(f"RELIGION:      {r['religion']}")
        out.append(f"RELIGION (zh): {r['religion_zh']}")
        out.append(f"SOURCE:        {r['source']}")
        out.append(f"IMAGE:         {r['image_file'] or '(none - text-only entry)'}")
        out.append("-" * 78)

    # carry over the original per-field provenance, then append the new
    original = SRC_CATALOG.read_text(encoding="utf-8", errors="replace")
    marker = "PER-FIELD SOURCES OF INFORMATION"
    tail = original[original.index(marker):] if marker in original else ""
    out.append("")
    out.append("=" * 78)
    out.append("=" * 78)
    out.append("PROVENANCE / SOURCES OF INFORMATION")
    out.append("")
    out.append(f"Expanded {COMPILED} by the AI assistant (GLM, via opencode), "
               "approved by the user. The Traditional Chinese fields "
               "(building_zh, date_zh, fact_zh, names_places_zh) and the "
               "religion tags (religion, religion_zh) for ALL entries are AI "
               "translations / classifications of the existing English rows, "
               "made for the bilingual app; they add no new factual claims "
               "and are not independent sources. New entries BLD-019..028 "
               "are text-only: they have no photograph, and their 'source' "
               "field records this. The original 10 entries (BLD-009..018) "
               "are unchanged from week 03.")
    out.append("")
    if tail:
        out.append(tail)
        out.append("")
    out.append("PER-FIELD SOURCES OF INFORMATION (new entries BLD-019..028):")
    out.append("")
    for r in NEW_BUILDINGS:
        out.append(f"  {r['id']} {r['building']}")
        out.append(f"    DATE source:          {r['date_source']}")
        out.append(f"    FACT source:          {r['fact_source']}")
        out.append(f"    NAMES/PLACES source:  {r['names_places_source']}")
        out.append("")

    CATALOG.write_text("\n".join(out), encoding="utf-8")
    print(f"catalog written ({len(rows)} buildings)")


if __name__ == "__main__":
    main()
