# -*- coding: utf-8 -*-
"""04_map_coordinates.py -- fourth build step: world-map coordinates and a
canonical construction year for every building.

Adds three columns to the buildings table:
    lat  REAL   -- degrees north (AI-assigned, see note below)
    lng  REAL   -- degrees east
    year INTEGER -- primary construction year of the standing fabric,
                   negative = BCE (e.g. Parthenon -447). Rule: the start of
                   the building's main/present construction campaign as
                   documented in the entry's DATE field (for buildings
                   destroyed and replicated, the original campaign).

The coordinates were assigned by the AI assistant (GLM, via opencode) on
2026-10-07 from each site's documented location (Britannica / UNESCO /
official site pages, and general geographic knowledge of these famous
landmarks). They are NOT surveyed positions: expect them to be right to
within a few tens of metres for cathedrals, temples and shrines, and looser
for large complexes (Angkor, Lalibela, Karnak, Machu Picchu) and for
multi-site shrines (Ise, Meteora, Mount Athos, Wudang), where the pin marks
the principal structure. They are AI-assigned data, not an independent
source; the catalog provenance says so.

IDs are reconstructed from the data modules exactly as build step 2 assigned
them (modules a..e in order, from BLD-029). The original 20 entries
(BLD-009..028) are mapped by id directly.

Run AFTER 01, 02 and 03:

    python scripts/04_map_coordinates.py
"""

import importlib
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

DB = HERE.parent / "sacred-buildings.sqlite"
CATALOG = HERE.parent / "sacred-buildings-catalog.txt"
COMPILED = "2026-10-07"

MODULES = ["entries_02_a", "entries_02_b", "entries_02_c",
           "entries_02_d", "entries_02_e"]

# (lat, lng, year) by building id.
# year = primary construction year of the standing fabric (negative = BCE).
COORDS = {
    # --- original week-03 entries (BLD-009..028) ---
    "BLD-009": (41.0086, 28.9802, 537),      # Hagia Sophia, Istanbul
    "BLD-010": (41.9022, 12.4539, 1506),     # St Peter's, Vatican
    "BLD-011": (31.7784, 35.2297, 335),      # Holy Sepulchre, Jerusalem
    "BLD-012": (31.7780, 35.2354, 691),      # Dome of the Rock
    "BLD-013": (31.6200, 74.8765, 1588),     # Golden Temple, Amritsar
    "BLD-014": (13.4419, 103.8580, 1190),    # Bayon, Angkor Thom
    "BLD-015": (7.6079, 110.2038, 780),      # Borobudur
    "BLD-016": (55.7446, 37.6055, 1839),     # Christ the Saviour, Moscow
    "BLD-017": (31.7767, 35.2342, -20),      # Western Wall
    "BLD-018": (29.6550, 91.1170, 1645),     # Potala, Lhasa
    "BLD-019": (13.4125, 103.8670, 1113),    # Angkor Wat
    "BLD-020": (39.8822, 116.4066, 1406),    # Temple of Heaven, Beijing
    "BLD-021": (34.4576, 136.7255, -4),      # Ise Grand Shrine
    "BLD-022": (10.7705, 79.1313, 1003),     # Brihadisvara, Thanjavur
    "BLD-023": (48.4802, 1.5633, 1194),      # Chartres
    "BLD-024": (41.0054, 28.9768, 1609),     # Blue Mosque, Istanbul
    "BLD-025": (21.4225, 39.8262, 608),      # Masjid al-Haram, Mecca
    "BLD-026": (16.7987, 96.1494, 1455),     # Shwedagon, Yangon
    "BLD-027": (55.7525, 37.6231, 1555),     # St Basil's, Moscow
    "BLD-028": (41.4036, 2.1744, 1882),      # Sagrada Familia, Barcelona

    # --- module A: Western Christianity (BLD-029..076) ---
    "BLD-029": (48.8530, 2.3499, 1163),      # Notre-Dame de Paris
    "BLD-030": (49.2542, 4.0319, 1211),      # Reims
    "BLD-031": (48.9356, 2.3594, 1135),      # Saint-Denis
    "BLD-032": (48.8554, 2.3450, 1242),      # Sainte-Chapelle
    "BLD-033": (48.6361, -1.5115, 1020),     # Mont-Saint-Michel
    "BLD-034": (49.8941, 2.3020, 1220),      # Amiens
    "BLD-035": (50.9413, 6.9583, 1248),      # Cologne
    "BLD-036": (50.7746, 6.0842, 792),       # Aachen
    "BLD-037": (49.3175, 8.4417, 1030),      # Speyer
    "BLD-038": (49.7556, 6.6439, 1035),      # Trier
    "BLD-039": (48.3968, 9.9930, 1377),      # Ulm
    "BLD-040": (51.0519, 13.7434, 1726),     # Frauenkirche Dresden
    "BLD-041": (51.8672, 12.6486, 1490),     # Wittenberg Castle Church
    "BLD-042": (51.3378, 12.3731, 1482),     # St Thomas Leipzig
    "BLD-043": (45.4642, 9.1900, 1386),      # Milan Duomo
    "BLD-044": (43.7731, 11.2560, 1296),     # Florence Duomo
    "BLD-045": (43.3185, 11.2570, 1196),     # Siena
    "BLD-046": (42.7169, 12.1111, 1290),     # Orvieto
    "BLD-047": (43.7230, 10.3966, 1063),     # Pisa
    "BLD-048": (44.4809, 12.3389, 526),      # San Vitale, Ravenna
    "BLD-049": (45.4341, 12.3388, 1063),     # St Mark's Venice
    "BLD-050": (38.0906, 13.2904, 1172),     # Monreale
    "BLD-051": (41.8859, 12.5066, 324),      # Lateran, Rome
    "BLD-052": (43.0730, 12.6073, 1228),     # Assisi
    "BLD-053": (41.5941, 1.8377, 1025),      # Montserrat
    "BLD-054": (42.8805, -8.5457, 1075),     # Santiago de Compostela
    "BLD-055": (42.3412, -3.6997, 1221),     # Burgos
    "BLD-056": (37.3862, -5.9926, 1401),     # Seville
    "BLD-057": (41.3840, 2.1816, 1329),      # Santa Maria del Mar
    "BLD-058": (39.6572, -8.8014, 1386),     # Batalha
    "BLD-059": (38.6979, -9.2065, 1501),     # Jeronimos, Lisbon
    "BLD-060": (51.4993, -0.1273, 1245),     # Westminster Abbey
    "BLD-061": (51.2803, 1.0829, 1070),      # Canterbury
    "BLD-062": (51.5138, -0.0984, 1675),     # St Paul's London
    "BLD-063": (53.9611, -1.0819, 1220),     # York Minster
    "BLD-064": (51.0649, -1.7979, 1220),     # Salisbury
    "BLD-065": (53.3939, -2.9709, 1904),     # Liverpool
    "BLD-066": (52.4307, -1.5064, 1956),     # Coventry (new)
    "BLD-067": (48.2085, 16.3730, 1137),     # St Stephen's Vienna
    "BLD-068": (50.0911, 14.4019, 1344),     # St Vitus, Prague
    "BLD-069": (50.0619, 19.9397, 1355),     # St Mary's Krakow
    "BLD-070": (50.8117, 19.1206, 1382),     # Jasna Gora
    "BLD-071": (59.8586, 17.6339, 1272),     # Uppsala
    "BLD-072": (63.4267, 10.3951, 1070),     # Nidaros, Trondheim
    "BLD-073": (59.6078, 9.1667, 1200),      # Heddal stave church
    "BLD-074": (61.2983, 7.3250, 1130),      # Urnes stave church
    "BLD-075": (64.1417, -21.9266, 1937),    # Hallgrimskirkja
    "BLD-076": (60.1844, 24.9183, 1968),     # Temppeliaukio, Helsinki

    # --- module B: world Christianity + Judaism (BLD-077..111) ---
    "BLD-077": (31.7054, 35.2024, 339),      # Nativity, Bethlehem
    "BLD-078": (32.7022, 35.2980, 1960),     # Annunciation, Nazareth
    "BLD-079": (30.0061, 31.2306, 1000),     # Hanging Church, Cairo
    "BLD-080": (34.1556, 33.9700, 548),      # St Catherine's, Sinai
    "BLD-081": (12.0306, 39.0472, 1200),     # Lalibela
    "BLD-082": (47.3814, 25.9706, 1488),     # Voronet
    "BLD-083": (39.7214, 21.9584, 1356),     # Meteora (Great Meteoron)
    "BLD-084": (40.1578, 24.3578, 963),      # Mount Athos (Great Lavra)
    "BLD-085": (38.4392, 22.7008, 1011),     # Hosios Loukas
    "BLD-086": (41.0306, 28.9397, 1315),     # Chora Church, Istanbul
    "BLD-087": (62.0575, 38.9286, 1714),     # Kizhi
    "BLD-088": (59.9400, 30.3283, 1883),     # Savior on Spilled Blood
    "BLD-089": (55.7269, 37.5569, 1524),     # Novodevichy
    "BLD-090": (40.1617, 44.2919, 483),      # Etchmiadzin
    "BLD-091": (40.1367, 44.8150, 1215),     # Geghard
    "BLD-092": (41.8386, 44.7339, 1010),     # Svetitskhoveli
    "BLD-093": (40.7584, -73.9762, 1858),    # St Patrick's, NYC
    "BLD-094": (38.9300, -77.0669, 1907),    # Washington National Cathedral
    "BLD-095": (40.8039, -73.9589, 1892),    # St John the Divine, NYC
    "BLD-096": (40.7708, -111.8913, 1853),   # Salt Lake Temple
    "BLD-097": (-15.7984, -47.8755, 1958),   # Brasilia
    "BLD-098": (-22.8528, -45.2419, 1955),   # Aparecida
    "BLD-099": (19.4847, -99.1172, 1974),    # Guadalupe, Mexico City
    "BLD-100": (-0.2201, -78.5123, 1884),    # Quito Basilica
    "BLD-101": (-13.5170, -71.9786, 1559),   # Cusco
    "BLD-102": (14.5900, 120.9750, 1586),    # San Agustin, Manila
    "BLD-103": (47.7006, 6.6232, 1950),      # Ronchamp
    "BLD-104": (-43.5267, 172.6297, 2013),   # Cardboard Cathedral
    "BLD-105": (47.4987, 19.0600, 1854),     # Dohany Street Synagogue
    "BLD-106": (50.0894, 14.4236, 1270),     # Old New Synagogue, Prague
    "BLD-107": (39.8600, -4.0236, 1180),     # Santa Maria la Blanca, Toledo
    "BLD-108": (30.0044, 31.2289, 882),      # Ben Ezra, Cairo
    "BLD-109": (40.7187, -73.9919, 1887),    # Eldridge Street, NYC
    "BLD-110": (41.4906, -71.3106, 1759),    # Touro, Newport
    "BLD-111": (31.7767, 35.2311, 1864),     # Hurva, Jerusalem

    # --- module C: Islam (BLD-112..146) ---
    "BLD-112": (24.4672, 39.6111, 622),      # Masjid an-Nabawi, Medina
    "BLD-113": (31.7761, 35.2359, 705),      # Al-Aqsa
    "BLD-114": (24.4392, 39.6167, 622),      # Quba
    "BLD-115": (33.5117, 36.3067, 705),      # Umayyad Mosque, Damascus
    "BLD-116": (35.6811, 10.0983, 670),      # Kairouan
    "BLD-117": (37.8792, -4.7792, 785),      # Cordoba
    "BLD-118": (34.2206, 43.8792, 848),      # Samarra
    "BLD-119": (30.0459, 31.2628, 970),      # Al-Azhar
    "BLD-120": (30.0306, 31.2581, 1356),     # Sultan Hasan
    "BLD-121": (41.0166, 28.9499, 1550),     # Suleymaniye
    "BLD-122": (41.6806, 26.5553, 1568),     # Selimiye, Edirne
    "BLD-123": (40.1881, 29.0611, 1396),     # Bursa Ulu Cami
    "BLD-124": (32.6578, 51.6769, 1611),     # Shah Mosque, Isfahan
    "BLD-125": (32.6600, 51.6703, 771),      # Jameh Mosque, Isfahan
    "BLD-126": (29.7494, 52.5283, 1876),     # Nasir al-Mulk, Shiraz
    "BLD-127": (34.2617, 108.9336, 742),     # Great Mosque of Xi'an
    "BLD-128": (39.4700, 75.9869, 1442),     # Id Kah, Kashgar
    "BLD-129": (28.6507, 77.2334, 1650),     # Jama Masjid, Delhi
    "BLD-130": (31.5883, 74.3086, 1673),     # Badshahi, Lahore
    "BLD-131": (33.7492, 73.0419, 1976),     # Faisal Mosque
    "BLD-132": (27.0942, 77.6614, 1571),     # Fatehpur Sikri
    "BLD-133": (13.9061, -4.5533, 1907),     # Djenne
    "BLD-134": (16.7736, -3.0078, 1327),     # Djinguereber, Timbuktu
    "BLD-135": (36.7969, 10.1694, 704),      # Zaytuna, Tunis
    "BLD-136": (34.0667, -4.9758, 857),      # Al-Qarawiyyin, Fez
    "BLD-137": (31.6247, -7.9906, 1147),     # Koutoubia
    "BLD-138": (33.6083, -7.6325, 1986),     # Hassan II, Casablanca
    "BLD-139": (-6.1702, 106.8314, 1961),    # Istiqlal, Jakarta
    "BLD-140": (5.5511, 95.3200, 1879),      # Baiturrahman, Banda Aceh
    "BLD-141": (-6.8967, 110.6389, 1479),    # Demak
    "BLD-142": (2.9300, 101.6897, 1997),     # Putra Mosque
    "BLD-143": (36.1972, 37.1497, 715),      # Great Mosque of Aleppo
    "BLD-144": (36.3433, 43.1450, 1172),     # Al-Nuri, Mosul
    "BLD-145": (37.8700, 32.4867, 1274),     # Mevlana, Konya
    "BLD-146": (36.7092, 67.1106, 1450),     # Mazar-i-Sharif

    # --- module D: Buddhism + Hinduism (BLD-147..186) ---
    "BLD-147": (24.6961, 84.9911, 500),      # Mahabodhi
    "BLD-148": (23.4847, 77.7397, -250),     # Sanchi
    "BLD-149": (20.5539, 75.7033, -100),     # Ajanta
    "BLD-150": (40.0359, 94.8096, 366),      # Mogao
    "BLD-151": (34.5589, 112.4686, 493),     # Longmen
    "BLD-152": (40.1122, 113.1247, 460),     # Yungang
    "BLD-153": (34.6147, 135.7336, 680),     # Horyu-ji
    "BLD-154": (34.6873, 135.8397, 752),     # Todai-ji
    "BLD-155": (35.0394, 135.7292, 1397),    # Kinkaku-ji
    "BLD-156": (34.9949, 135.7850, 778),     # Kiyomizu-dera
    "BLD-157": (35.7148, 139.7967, 628),     # Senso-ji
    "BLD-158": (35.7981, 128.0953, 802),     # Haeinsa
    "BLD-159": (35.7906, 129.3325, 751),     # Bulguksa
    "BLD-160": (29.6500, 91.1331, 647),      # Jokhang
    "BLD-161": (39.9464, 116.4136, 1694),    # Yonghe
    "BLD-162": (34.7258, 112.5700, 68),      # White Horse Temple
    "BLD-163": (34.5072, 112.9289, 495),     # Shaolin
    "BLD-164": (27.7148, 85.2903, 500),      # Swayambhunath
    "BLD-165": (27.7215, 85.3619, 1350),     # Boudhanath
    "BLD-166": (7.2906, 80.6337, 1592),      # Tooth, Kandy
    "BLD-167": (21.1717, 94.8600, 1091),     # Ananda, Bagan
    "BLD-168": (13.7500, 100.4913, 1782),    # Wat Phra Kaew
    "BLD-169": (13.7437, 100.4889, 1809),    # Wat Arun
    "BLD-170": (27.4917, 89.3633, 1692),     # Taktsang
    "BLD-171": (18.8036, 98.9208, 1383),     # Doi Suthep
    "BLD-172": (8.3700, 80.3967, -140),      # Ruwanwelisaya
    "BLD-173": (7.8561, 80.6494, -100),      # Dambulla
    "BLD-174": (25.3109, 83.0107, 1780),     # Kashi Vishwanath
    "BLD-175": (9.9195, 78.1193, 1559),      # Meenakshi
    "BLD-176": (20.0258, 75.1733, 756),      # Kailasa, Ellora
    "BLD-177": (15.3353, 76.4600, 700),      # Virupaksha, Hampi
    "BLD-178": (24.8533, 79.9200, 1025),     # Kandariya, Khajuraho
    "BLD-179": (19.8876, 86.0945, 1250),     # Konark
    "BLD-180": (20.2383, 85.8339, 1090),     # Lingaraja
    "BLD-181": (19.8050, 85.8194, 1150),     # Jagannath, Puri
    "BLD-182": (20.8880, 70.4017, 1951),     # Somnath (present)
    "BLD-183": (13.6167, 80.2333, 700),      # Shore Temple
    "BLD-184": (10.8627, 78.6900, 900),      # Srirangam
    "BLD-185": (27.7100, 85.3483, 1692),     # Pashupatinath
    "BLD-186": (-7.7520, 110.4916, 850),     # Prambanan

    # --- module E: Jain, Sikh, Shinto, Chinese, Bahai, Zoroastrian,
    #     ancient, modern (BLD-187..225) ---
    "BLD-187": (24.5986, 72.7069, 1021),     # Dilwara
    "BLD-188": (25.1156, 73.7150, 1437),     # Ranakpur
    "BLD-189": (21.5167, 71.8167, 1550),     # Palitana
    "BLD-190": (12.8575, 76.3489, 978),      # Gommateshwara
    "BLD-191": (31.2300, 76.5050, 1665),     # Anandpur Sahib
    "BLD-192": (28.6267, 77.2092, 1664),     # Bangla Sahib, Delhi
    "BLD-193": (34.2969, 132.3197, 1168),    # Itsukushima
    "BLD-194": (34.9672, 135.7725, 711),     # Fushimi Inari
    "BLD-195": (35.6764, 139.6994, 1915),    # Meiji Jingu
    "BLD-196": (35.4022, 132.6886, 1744),    # Izumo Taisha
    "BLD-197": (36.7572, 139.6000, 1617),    # Nikko Toshogu
    "BLD-198": (35.6933, 139.7428, 1869),    # Yasukuni
    "BLD-199": (35.6056, 116.9942, 1730),    # Qufu Confucius temple
    "BLD-200": (39.9306, 116.3683, 1225),    # White Cloud Temple
    "BLD-201": (29.2564, 111.0000, 1416),    # Wudang (Golden Hall)
    "BLD-202": (25.0300, 119.1000, 987),     # Meizhou Mazu
    "BLD-203": (22.3450, 114.1922, 1921),    # Wong Tai Sin
    "BLD-204": (32.8250, 34.9872, 1908),     # Shrine of the Bab, Haifa
    "BLD-205": (28.5536, 77.2586, 1986),     # Lotus Temple
    "BLD-206": (42.0786, -87.6869, 1912),    # Wilmette
    "BLD-207": (31.8939, 54.3633, 1934),     # Atash Bahram, Yazd
    "BLD-208": (37.1792, 47.2389, 550),      # Takht-e Soleyman
    "BLD-209": (37.9715, 23.7267, -447),     # Parthenon
    "BLD-210": (41.8986, 12.4769, 118),      # Pantheon, Rome
    "BLD-211": (38.4822, 22.8947, -350),     # Delphi
    "BLD-212": (30.3269, 35.4444, 50),       # Petra (Al-Khazneh)
    "BLD-213": (34.0067, 36.2036, 150),      # Baalbek
    "BLD-214": (30.9626, 47.1378, -2100),    # Ziggurat of Ur
    "BLD-215": (25.7188, 32.6573, -1300),    # Karnak
    "BLD-216": (25.7000, 32.6394, -1400),    # Luxor Temple
    "BLD-217": (22.3372, 31.6258, -1264),    # Abu Simbel
    "BLD-218": (37.2233, 38.9222, -9500),    # Gobekli Tepe
    "BLD-219": (51.1789, -1.8262, -2500),    # Stonehenge
    "BLD-220": (53.6947, -6.4722, -3200),    # Newgrange
    "BLD-221": (20.6831, -88.5686, 900),     # El Castillo, Chichen Itza
    "BLD-222": (19.4344, -99.1313, 1325),    # Templo Mayor
    "BLD-223": (19.6925, -98.8438, 100),     # Pyramid of the Sun
    "BLD-224": (-13.1537, -72.5250, 1450),   # Machu Picchu
    "BLD-225": (-27.1258, -109.2775, 1300),  # Ahu Tongariki
}


def expected_ids():
    """Reconstruct the id sequence exactly as build step 2 assigned it."""
    ids = []
    n = 29
    for name in MODULES:
        m = importlib.import_module(name)
        for _ in m.ENTRIES:
            ids.append(f"BLD-{n:03d}")
            n += 1
    return ids


def main():
    ids = expected_ids()
    all_ids = [f"BLD-{i:03d}" for i in range(9, 29)] + ids
    print(f"expecting {len(all_ids)} buildings")

    missing = [i for i in all_ids if i not in COORDS]
    if missing:
        print("MISSING COORDINATES for:")
        for i in missing:
            print("  ", i)
        raise SystemExit("add them to the COORDS table first")
    print("mapping covers every id")

    con = sqlite3.connect(DB)
    cur = con.cursor()
    cur.execute("SELECT COUNT(*) FROM buildings")
    total = cur.fetchone()[0]
    if total != len(all_ids):
        raise SystemExit(f"database has {total} rows, expected {len(all_ids)}")

    for col in ("lat", "lng", "year"):
        cur.execute(
            "SELECT COUNT(*) FROM pragma_table_info('buildings') WHERE name=?",
            (col,))
        if cur.fetchone()[0] == 0:
            cur.execute(f"ALTER TABLE buildings ADD COLUMN {col}")
            print(f"column {col} added")

    for bid, (lat, lng, year) in COORDS.items():
        cur.execute("UPDATE buildings SET lat=?, lng=?, year=? WHERE id=?",
                    (lat, lng, year, bid))
        if cur.rowcount != 1:
            raise SystemExit(f"update failed for {bid}")
    con.commit()

    cur.execute("SELECT COUNT(*) FROM buildings WHERE lat IS NULL")
    nulls = cur.fetchone()[0]
    cur.execute("SELECT MIN(year), MAX(year) FROM buildings")
    y0, y1 = cur.fetchone()
    con.close()
    print(f"coordinates stored; rows without lat: {nulls}; "
          f"years {y0}..{y1}")
    print("regenerating catalog ...")
    import importlib.util

    def load(name, path):
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    two = load("expand_02", HERE / "02_expand_to_200.py")
    one = load("expand_01", HERE / "01_expand_database.py")
    two.write_catalog(one)
    print("done.")


if __name__ == "__main__":
    main()
