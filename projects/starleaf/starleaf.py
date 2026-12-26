#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Starleaf · 星笺 — a zero-dependency, printable one-page night-sky leaflet.

Give it a date, a time, and a place; it writes an A4 SVG with a circular
all-sky chart and a short "Tonight" guide.

    python starleaf.py --date 2026-12-19 --time 21:00 --out starleaf.svg

Pure Python 3 standard library. No network, no third-party packages.

Star positions come from a curated set of bright stars with approximate
J2000 coordinates (good to roughly 1°). This is a friendly guide for
beginner stargazers and teaching — not a navigation or ephemeris tool.
"""
from __future__ import annotations

import argparse
import calendar
import math
import random
from datetime import date, datetime, time, timedelta, timezone
from xml.sax.saxutils import escape

__version__ = "0.8.0"

# ---------------------------------------------------------------------------
# Star catalog
# (key, 中文名, English name, RA hours, Dec deg, V magnitude, colour)
# ---------------------------------------------------------------------------
STARS = [
    # Ursa Minor
    ("Polaris", "勾陈一", "Polaris", 2.530, 89.264, 1.98, "#fff4dd"),
    ("Kochab", "北极二", "Kochab", 14.845, 74.155, 2.08, "#ffd6a0"),
    ("Pherkad", "北极一", "Pherkad", 15.345, 71.834, 3.00, "#e8f0ff"),
    ("Yildun", "", "Yildun", 17.537, 86.586, 4.36, "#dfe8ff"),
    ("EpsUMi", "", "ε UMi", 16.766, 82.037, 4.20, "#dfe8ff"),
    ("ZetaUMi", "", "ζ UMi", 15.734, 77.794, 4.30, "#dfe8ff"),
    ("EtaUMi", "", "η UMi", 16.291, 75.755, 4.95, "#dfe8ff"),
    # Cassiopeia
    ("Schedar", "王良四", "Schedar", 0.675, 56.537, 2.24, "#ffd7a8"),
    ("Caph", "王良一", "Caph", 0.153, 59.150, 2.28, "#fff3dc"),
    ("GammaCas", "策", "γ Cas", 0.945, 60.717, 2.15, "#cfe0ff"),
    ("Ruchbah", "阁道三", "Ruchbah", 1.430, 60.235, 2.68, "#fff5e4"),
    ("Segin", "阁道二", "Segin", 1.906, 63.670, 3.35, "#cfe0ff"),
    # Andromeda / Pegasus
    ("Mirach", "奎宿九", "Mirach", 1.162, 35.620, 2.05, "#ffd7b2"),
    ("Almach", "天大将军一", "Almach", 2.065, 42.330, 2.10, "#ffdca8"),
    ("Alpheratz", "壁宿二", "Alpheratz", 0.140, 29.090, 2.06, "#dfe8ff"),
    ("Scheat", "室宿二", "Scheat", 23.063, 28.083, 2.44, "#ffb98c"),
    ("Markab", "室宿一", "Markab", 23.079, 15.205, 2.49, "#e6efff"),
    ("Algenib", "壁宿一", "Algenib", 0.221, 15.184, 2.83, "#e6efff"),
    ("Enif", "危宿三", "Enif", 21.736, 9.875, 2.38, "#ffd2a0"),
    # CETUS / PISCIS AUSTRINUS
    ("Diphda", "土司空", "Diphda", 0.726, -17.987, 2.04, "#fff1ce"),
    ("Fomalhaut", "北落师门", "Fomalhaut", 22.961, -29.622, 1.16, "#ffffff"),
    ("Menkar", "天囷一", "Menkar", 3.038, 4.090, 2.54, "#ffcfa8"),
    # ARIES / PERSEUS
    ("Hamal", "娄宿三", "Hamal", 2.119, 23.462, 2.00, "#ffdca8"),
    ("Mirfak", "天船三", "Mirfak", 3.405, 49.861, 1.79, "#fff3d6"),
    ("Algol", "大陵五", "Algol", 3.136, 40.956, 2.12, "#cfdfff"),
    # AURIGA / TAURUS / ORION
    ("Capella", "五车二", "Capella", 5.278, 45.998, 0.08, "#fff0c2"),
    ("Menkalinan", "五车三", "Menkalinan", 5.992, 44.947, 1.90, "#e8f0ff"),
    ("Elnath", "五车五", "Elnath", 5.438, 28.606, 1.65, "#dbe7ff"),
    ("Aldebaran", "毕宿五", "Aldebaran", 4.599, 16.509, 0.85, "#ffb680"),
    ("ZetaTau", "", "ζ Tau", 5.627, 21.143, 3.00, "#dbe7ff"),
    ("Rigel", "参宿七", "Rigel", 5.242, -8.202, 0.13, "#bcd2ff"),
    ("Betelgeuse", "参宿四", "Betelgeuse", 5.919, 7.407, 0.42, "#ff9f6b"),
    ("Bellatrix", "参宿五", "Bellatrix", 5.419, 6.350, 1.64, "#cfdcff"),
    ("Alnitak", "参宿一", "Alnitak", 5.679, -1.943, 1.77, "#c7d8ff"),
    ("Alnilam", "参宿二", "Alnilam", 5.603, -1.202, 1.69, "#c7d8ff"),
    ("Mintaka", "参宿三", "Mintaka", 5.533, -0.299, 2.25, "#c7d8ff"),
    ("Saiph", "参宿六", "Saiph", 5.796, -9.670, 2.07, "#c7d8ff"),
    # CANIS MAJOR / MINOR
    ("Sirius", "天狼星", "Sirius", 6.752, -16.716, -1.46, "#e3edff"),
    ("Mirzam", "军市一", "Mirzam", 6.378, -17.956, 1.98, "#d0e0ff"),
    ("Wezen", "弧矢一", "Wezen", 7.140, -26.393, 1.83, "#fff0cc"),
    ("Adhara", "弧矢七", "Adhara", 6.977, -28.972, 1.50, "#c7d9ff"),
    ("Aludra", "弧矢二", "Aludra", 7.402, -29.303, 2.45, "#c7d9ff"),
    ("Procyon", "南河三", "Procyon", 7.655, 5.225, 0.34, "#fff3d9"),
    ("Gomeisa", "", "Gomeisa", 7.452, 8.289, 3.00, "#e6eeff"),
    # GEMINI
    ("Pollux", "北河三", "Pollux", 7.755, 28.026, 1.14, "#ffd49a"),
    ("Castor", "北河二", "Castor", 7.577, 31.888, 1.58, "#e3ecff"),
    ("Alhena", "井宿三", "Alhena", 6.629, 16.399, 1.93, "#dfe9ff"),
    # CYGNUS / LYRA / AQUILA
    ("Deneb", "天津四", "Deneb", 20.690, 45.280, 1.25, "#e9f2ff"),
    ("Sadr", "天津一", "Sadr", 20.370, 40.257, 2.23, "#fff5dd"),
    ("Gienah", "天津九", "Gienah", 20.770, 33.970, 2.46, "#ffd9a8"),
    ("DeltaCyg", "", "δ Cyg", 19.750, 45.130, 2.87, "#e6eeff"),
    ("Albireo", "", "Albireo", 19.512, 27.960, 3.05, "#ffd9a8"),
    ("Rasalhague", "候", "Rasalhague", 17.582, 12.560, 2.08, "#e8f0ff"),
    ("Vega", "织女一", "Vega", 18.616, 38.784, 0.03, "#e6efff"),
    ("Sheliak", "渐台二", "Sheliak", 18.834, 33.363, 3.52, "#e8f0ff"),
    ("Sulafat", "渐台三", "Sulafat", 18.982, 32.689, 3.25, "#fff3dc"),
    ("Altair", "河鼓二", "Altair", 19.846, 8.868, 0.77, "#eef4ff"),
    ("Tarazed", "河鼓三", "Tarazed", 19.771, 10.613, 2.72, "#ffd6a0"),
    ("Alshain", "河鼓一", "Alshain", 19.922, 6.407, 3.71, "#ffd9a8"),
    # URSA MAJOR
    ("Dubhe", "天枢", "Dubhe", 11.062, 61.751, 1.79, "#fff3dc"),
    ("Merak", "天璇", "Merak", 11.031, 56.382, 2.37, "#dfe8ff"),
    ("Phecda", "天玑", "Phecda", 11.897, 53.695, 2.44, "#e6efff"),
    ("Megrez", "天权", "Megrez", 12.257, 57.033, 3.31, "#e8f0ff"),
    ("Alioth", "玉衡", "Alioth", 12.900, 55.960, 1.77, "#eef4ff"),
    ("Mizar", "开阳", "Mizar", 13.399, 54.925, 2.23, "#e8f0ff"),
    ("Alkaid", "摇光", "Alkaid", 13.792, 49.313, 1.86, "#cfe0ff"),
    # LEO
    ("Regulus", "轩辕十四", "Regulus", 10.139, 11.967, 1.35, "#cfe0ff"),
    ("Denebola", "五帝座一", "Denebola", 11.818, 14.572, 2.14, "#e6efff"),
    ("Algieba", "轩辕十二", "Algieba", 10.333, 19.841, 2.08, "#ffd9a8"),
    ("Zosma", "西上相", "Zosma", 11.235, 20.524, 2.56, "#e8f0ff"),
    ("Chertan", "西次相", "Chertan", 11.237, 15.430, 3.33, "#dfe9ff"),
    ("Adhafera", "轩辕十一", "Adhafera", 10.278, 23.417, 3.44, "#fff3dc"),
    ("RasElased", "轩辕九", "ε Leo", 9.764, 23.774, 2.98, "#ffd6a0"),
    # BOOTES / VIRGO
    ("Arcturus", "大角", "Arcturus", 14.261, 19.182, -0.05, "#ffd2a0"),
    ("Muphrid", "右摄提一", "Muphrid", 13.912, 18.398, 2.68, "#fff0cc"),
    ("Izar", "梗河一", "Izar", 14.750, 27.074, 2.37, "#ffd7a8"),
    ("Seginus", "招摇", "Seginus", 14.535, 38.308, 3.03, "#e8f0ff"),
    ("Nekkar", "七公七", "Nekkar", 15.032, 40.390, 3.49, "#ffd9a8"),
    ("Spica", "角宿一", "Spica", 13.420, -11.161, 0.98, "#cfe0ff"),
    ("Porrima", "东上相", "Porrima", 12.694, -1.449, 2.74, "#e8f0ff"),
    ("Vindemiatrix", "东次将", "Vindemiatrix", 13.036, 10.959, 2.83, "#ffd9a8"),
    ("Heze", "角宿二", "Heze", 13.578, -0.596, 3.38, "#e6efff"),
    # SCORPIUS / SAGITTARIUS
    ("Antares", "心宿二", "Antares", 16.490, -26.432, 1.06, "#ff9f6b"),
    ("Shaula", "尾宿八", "Shaula", 17.560, -37.104, 1.63, "#cfe0ff"),
    ("Sargas", "尾宿五", "Sargas", 17.622, -42.997, 1.86, "#e8f0ff"),
    ("Dschubba", "房宿三", "Dschubba", 16.005, -22.622, 2.32, "#dfe9ff"),
    ("Acrab", "房宿四", "Acrab", 16.090, -19.805, 2.62, "#dfe9ff"),
    ("PiSco", "房宿一", "π Sco", 15.998, -26.114, 2.89, "#e8f0ff"),
    ("EpsSco", "尾宿二", "ε Sco", 16.836, -34.293, 2.29, "#ffd6a0"),
    ("KausAustralis", "箕宿三", "Kaus Australis", 18.403, -34.385, 1.79, "#e8f0ff"),
    ("Nunki", "斗宿四", "Nunki", 18.921, -26.297, 2.05, "#dfe9ff"),
    ("Ascella", "斗宿六", "Ascella", 19.044, -29.880, 2.60, "#fff0cc"),
    ("KausMedia", "箕宿二", "Kaus Media", 18.350, -29.828, 2.72, "#ffd9a8"),
    ("KausBorealis", "箕宿一", "Kaus Borealis", 18.466, -25.421, 2.82, "#ffd6a0"),
    # HERCULES
    ("Kornephoros", "河中", "Kornephoros", 16.504, 21.490, 2.78, "#fff0cc"),
    ("ZetaHer", "天纪二", "ζ Her", 16.688, 31.603, 2.81, "#e8f0ff"),
    ("PiHer", "天纪四", "π Her", 17.251, 36.809, 3.16, "#e6efff"),
    ("EtaHer", "天纪三", "η Her", 16.715, 38.922, 3.48, "#fff3dc"),
    # CEPHEUS / DRACO
    ("Alderamin", "天钩五", "Alderamin", 21.310, 62.586, 2.45, "#eef4ff"),
    ("Alfirk", "天钩七", "Alfirk", 21.477, 70.561, 3.23, "#e6efff"),
    ("Errai", "少卫增八", "Errai", 23.656, 77.632, 3.21, "#ffd9a8"),
    ("ZetaCep", "天钩九", "ζ Cep", 22.181, 58.201, 3.35, "#e8f0ff"),
    ("Eltanin", "天棓四", "Eltanin", 17.943, 51.489, 2.23, "#ffd6a0"),
    ("Rastaban", "天棓三", "Rastaban", 17.507, 52.301, 2.79, "#ffd9a8"),
    ("Aldhibah", "天棓二", "Aldhibah", 17.146, 65.714, 3.17, "#e6efff"),
    ("Thuban", "右枢", "Thuban", 14.073, 64.376, 3.65, "#e8f0ff"),
    ("Edasich", "左枢", "Edasich", 15.415, 58.966, 3.29, "#ffd9a8"),
    # SOUTHERN SKY — Crux, Centaurus, Carina, Vela, Pavo, Grus, Phoenix,
    # Triangulum Australe, Eridanus (J2000; approx. 3 decimal places)
    # Crux
    ("Acrux", "十字架二", "Acrux", 12.443, -63.099, 0.77, "#cfe0ff"),
    ("Mimosa", "十字架三", "Mimosa", 12.795, -59.689, 1.25, "#cfe0ff"),
    ("Gacrux", "十字架一", "Gacrux", 12.519, -57.113, 1.63, "#ffb680"),
    ("Imai", "十字架四", "Imai", 12.252, -58.749, 2.79, "#cfe0ff"),
    # Centaurus
    ("RigilKentaurus", "南门二", "Rigil Kentaurus", 14.661, -60.835, -0.01, "#fff3d6"),
    ("Hadar", "马腹一", "Hadar", 14.064, -60.373, 0.61, "#cfe0ff"),
    ("Menkent", "库楼三", "Menkent", 14.111, -36.370, 2.06, "#ffd49a"),
    ("Muhlifain", "库楼七", "Muhlifain", 12.692, -48.960, 2.20, "#e6efff"),
    ("EpsCen", "南门一", "ε Cen", 13.665, -53.466, 2.29, "#cfe0ff"),
    ("EtaCen", "库楼二", "η Cen", 14.592, -42.158, 2.33, "#cfe0ff"),
    ("ZetaCen", "库楼一", "ζ Cen", 13.926, -47.288, 2.55, "#cfe0ff"),
    # Carina
    ("Canopus", "老人", "Canopus", 6.399, -52.696, -0.72, "#fff3dc"),
    ("Miaplacidus", "南船五", "Miaplacidus", 9.220, -69.717, 1.67, "#e6efff"),
    ("Avior", "海石一", "Avior", 8.375, -59.510, 1.86, "#ffd6a0"),
    ("Aspidiske", "海石二", "Aspidiske", 9.285, -59.275, 2.23, "#fff3dc"),
    ("ThetaCar", "南船三", "θ Car", 10.716, -64.394, 2.74, "#cfe0ff"),
    # Vela
    ("Regor", "天社一", "Regor", 8.159, -47.336, 1.83, "#cfe0ff"),
    ("DeltaVel", "天社三", "δ Vel", 8.745, -54.709, 1.96, "#e6efff"),
    ("KappaVel", "天社五", "κ Vel", 9.368, -55.011, 2.47, "#cfe0ff"),
    ("LambdaVel", "", "λ Vel", 9.133, -43.433, 2.21, "#ffd49a"),
    ("MuVel", "", "μ Vel", 10.780, -49.420, 2.69, "#ffd6a0"),
    # Pavo
    ("Peacock", "孔雀十一", "Peacock", 20.427, -56.735, 1.94, "#cfe0ff"),
    ("EtaPav", "孔雀一", "η Pav", 17.762, -64.724, 3.61, "#ffd49a"),
    ("DeltaPav", "孔雀六", "δ Pav", 20.145, -66.179, 3.55, "#fff3d6"),
    ("BetaPav", "", "β Pav", 20.749, -66.203, 3.42, "#e8f0ff"),
    # Grus
    ("Alnair", "鹤一", "Alnair", 22.137, -46.961, 1.73, "#cfe0ff"),
    ("BetaGru", "鹤二", "Tiaki", 22.710, -46.885, 2.07, "#ff9f6b"),
    ("GammaGru", "败臼一", "Al Dhanab", 21.899, -37.365, 3.00, "#e6efff"),
    ("DeltaGru", "", "δ Gru", 22.488, -43.496, 3.97, "#ffd49a"),
    # Phoenix
    ("Ankaa", "火鸟六", "Ankaa", 0.438, -42.305, 2.40, "#ffd49a"),
    ("BetaPhe", "火鸟九", "β Phe", 1.101, -46.719, 3.32, "#ffd6a0"),
    ("GammaPhe", "火鸟十", "γ Phe", 1.473, -43.318, 3.41, "#ffd49a"),
    ("EpsPhe", "火鸟四", "ε Phe", 0.157, -45.747, 3.88, "#ffd49a"),
    # Triangulum Australe
    ("Atria", "三角形三", "Atria", 16.811, -69.028, 1.91, "#ffd49a"),
    ("BetaTrA", "三角形二", "β TrA", 15.919, -63.430, 2.83, "#fff3d6"),
    ("GammaTrA", "三角形一", "γ TrA", 15.315, -68.679, 2.87, "#e6efff"),
    # Eridanus
    ("Achernar", "水委一", "Achernar", 1.629, -57.237, 0.45, "#bcd2ff"),
    ("Cursa", "玉井三", "Cursa", 5.131, -5.086, 2.79, "#e6efff"),
    ("Acamar", "天园六", "Acamar", 2.971, -40.305, 2.88, "#e8f0ff"),
    ("Zaurak", "天苑一", "Zaurak", 3.967, -13.508, 2.97, "#ffb680"),
    ("Rana", "天苑三", "Rana", 3.721, -9.765, 3.52, "#ffd6a0"),
]

STAR_BY_KEY = {s[0]: s for s in STARS}

# Constellations: (中文名, English name, [chain, chain, ...])
CONSTELLATIONS = [
    ("猎户座", "Orion", [["Betelgeuse", "Bellatrix", "Mintaka", "Alnilam", "Alnitak", "Saiph", "Rigel", "Mintaka", "Betelgeuse"]]),
    ("大犬座", "Canis Major", [["Mirzam", "Sirius", "Wezen", "Adhara", "Aludra"]]),
    ("小犬座", "Canis Minor", [["Procyon", "Gomeisa"]]),
    ("金牛座", "Taurus", [["Elnath", "Aldebaran", "ZetaTau"]]),
    ("御夫座", "Auriga", [["Capella", "Menkalinan", "Elnath"]]),
    ("双子座", "Gemini", [["Castor", "Pollux", "Alhena"]]),
    ("仙女座", "Andromeda", [["Alpheratz", "Mirach", "Almach"]]),
    ("飞马座", "Pegasus", [["Alpheratz", "Scheat", "Markab", "Algenib", "Alpheratz"]]),
    ("仙后座", "Cassiopeia", [["Caph", "Schedar", "GammaCas", "Ruchbah", "Segin"]]),
    ("小熊座", "Ursa Minor", [["Polaris", "Yildun", "EpsUMi", "ZetaUMi", "Kochab", "Pherkad", "EtaUMi", "ZetaUMi"]]),
    ("天鹅座", "Cygnus", [["Deneb", "Sadr", "Albireo"], ["DeltaCyg", "Sadr", "Gienah"]]),
    ("大熊座", "Ursa Major", [["Alkaid", "Mizar", "Alioth", "Megrez", "Phecda", "Merak", "Dubhe", "Megrez"]]),
    ("狮子座", "Leo", [["Regulus", "Algieba", "Zosma", "Denebola"], ["Algieba", "Adhafera", "RasElased"], ["Denebola", "Chertan", "Regulus"]]),
    ("牧夫座", "Boötes", [["Muphrid", "Arcturus", "Izar", "Seginus", "Nekkar"]]),
    ("室女座", "Virgo", [["Porrima", "Spica"], ["Porrima", "Vindemiatrix"], ["Porrima", "Heze"]]),
    ("天蝎座", "Scorpius", [["Acrab", "Dschubba", "PiSco", "Antares", "EpsSco", "Shaula", "Sargas"]]),
    ("人马座", "Sagittarius", [["KausBorealis", "KausMedia", "KausAustralis", "Ascella", "Nunki", "KausBorealis"], ["KausMedia", "Ascella"]]),
    ("天琴座", "Lyra", [["Vega", "Sheliak", "Sulafat", "Vega"]]),
    ("天鹰座", "Aquila", [["Tarazed", "Altair", "Alshain"]]),
    ("武仙座", "Hercules", [["ZetaHer", "PiHer", "EtaHer"], ["ZetaHer", "Kornephoros"]]),
    ("仙王座", "Cepheus", [["Alderamin", "Alfirk", "Errai"], ["Alderamin", "ZetaCep"]]),
    ("天龙座", "Draco", [["Thuban", "Edasich", "Aldhibah", "Rastaban", "Eltanin"]]),
    # Southern-sky expansion
    ("南十字座", "Crux", [["Gacrux", "Acrux"], ["Imai", "Mimosa"]]),
    ("半人马座", "Centaurus", [["Muhlifain", "EpsCen", "ZetaCen", "EtaCen", "Menkent"], ["RigilKentaurus", "Hadar", "EpsCen"]]),
    ("船底座", "Carina", [["Canopus", "Avior", "Aspidiske"], ["Avior", "Miaplacidus", "ThetaCar", "Aspidiske"]]),
    ("船帆座", "Vela", [["Regor", "DeltaVel", "KappaVel"], ["DeltaVel", "LambdaVel"], ["KappaVel", "MuVel"]]),
    ("孔雀座", "Pavo", [["EtaPav", "DeltaPav", "Peacock"], ["DeltaPav", "BetaPav"]]),
    ("天鹤座", "Grus", [["GammaGru", "DeltaGru", "Alnair", "BetaGru"]]),
    ("凤凰座", "Phoenix", [["EpsPhe", "Ankaa", "BetaPhe", "GammaPhe"]]),
    ("南三角座", "Triangulum Australe", [["Atria", "BetaTrA", "GammaTrA", "Atria"]]),
    ("波江座", "Eridanus", [["Achernar", "Acamar", "Zaurak", "Rana", "Cursa"]]),
]

# Curated deep-sky landmarks: (code, 中文名, English name, kind, RA hours, Dec deg, mag)
# Approximate J2000 positions; a small set of famous eyeball/binocular targets.
DEEP_SKY = [
    ("M31", "仙女座大星系", "Andromeda Galaxy", "galaxy", 0.712, 41.269, 3.4),
    ("M33", "三角座星系", "Triangulum Galaxy", "galaxy", 1.564, 30.660, 5.7),
    ("双星团", "英仙座双星团", "Double Cluster", "cluster", 2.330, 57.140, 3.8),
    ("M45", "昴星团", "Pleiades", "cluster", 3.791, 24.117, 1.6),
    ("M42", "猎户座大星云", "Orion Nebula", "nebula", 5.588, -5.391, 4.0),
    ("M44", "鬼星团", "Beehive Cluster", "cluster", 8.670, 19.670, 3.1),
    ("M81", "波德星系", "Bode's Galaxy", "galaxy", 9.926, 69.065, 6.9),
    ("M83", "南风车星系", "Southern Pinwheel", "galaxy", 13.617, -29.865, 7.5),
    ("M13", "武仙座球状星团", "Hercules Cluster", "cluster", 16.695, 36.460, 5.8),
    ("M7", "托勒密星团", "Ptolemy Cluster", "cluster", 17.897, -34.820, 3.3),
    ("M8", "礁湖星云", "Lagoon Nebula", "nebula", 18.060, -24.383, 6.0),
    ("M57", "环状星云", "Ring Nebula", "nebula", 18.893, 33.030, 8.8),
    ("47Tuc", "杜鹃座47", "47 Tucanae", "cluster", 0.402, -72.081, 4.0),
    ("LMC", "大麦哲伦云", "Large Magellanic Cloud", "galaxy", 5.392, -69.756, 0.9),
]
DEEP_SKY_KINDS = {"galaxy", "nebula", "cluster"}

# Five naked-eye planets shown on the chart when above the horizon.
PLANETS = [
    ("mercury", "水星", "Mercury"),
    ("venus", "金星", "Venus"),
    ("mars", "火星", "Mars"),
    ("jupiter", "木星", "Jupiter"),
    ("saturn", "土星", "Saturn"),
]

# Keplerian elements at d = days since 2000 Jan 0.0 (JD 2451543.5), after
# Paul Schlyter's public "Computing planetary positions" notes.
# (N0, Nd, i0, id, w0, wd, a, e0, ed, M0, Md)
_PLANET_ELEMENTS = {
    "mercury": (48.3313, 3.24587e-5, 7.0047, 5.00e-8, 29.1241, 1.01444e-5,
                0.387098, 0.205635, 5.59e-10, 168.6562, 4.0923344368),
    "venus": (76.6799, 2.46590e-5, 3.3946, 2.75e-8, 54.8910, 1.38374e-5,
              0.723330, 0.006773, -1.302e-9, 48.0052, 1.6021302244),
    "mars": (49.5574, 2.11081e-5, 1.8497, -1.78e-8, 286.5016, 2.92961e-5,
             1.523688, 0.093405, 2.516e-9, 18.6021, 0.5240207766),
    "jupiter": (100.4542, 2.76854e-5, 1.3030, -1.557e-7, 273.8777, 1.64505e-5,
                5.20256, 0.048498, 4.469e-9, 19.8950, 0.0830853001),
    "saturn": (113.6634, 2.38980e-5, 2.4886, -1.081e-7, 339.3939, 2.97661e-5,
               9.55475, 0.055546, -9.499e-9, 316.9670, 0.0334442282),
}

THEMES = {
    "dark": {
        "bg_top": "#050817", "bg_mid": "#0b1230", "bg_bottom": "#17224a",
        "sky_center": "#182452", "sky_mid": "#101a3e", "sky_edge": "#1d2c5c",
        "text": "#f7ecd2", "muted": "#aebbe6", "accent": "#c8a96b",
        "line": "#e8c98a", "grid": "#7f95d6", "constellation": "#9db4f2",
        "label": "#f6ebd1", "constellation_label": "#d8c394",
        "card": "#101a3e", "card_stroke": "#c8a96b", "star_print": None,
        "deep_sky": "#e3a8c5", "glow": True,
        "moon": "#f7e4a6", "moon_dark": "#0d1738",
        "planet": "#8fd8c8",
    },
    "print": {
        "bg_top": "#fbf7ee", "bg_mid": "#fbf7ee", "bg_bottom": "#f7f0e2",
        "sky_center": "#f2f6fd", "sky_mid": "#e7eefb", "sky_edge": "#dce6f7",
        "text": "#1f2a44", "muted": "#5a6785", "accent": "#8a5a2b",
        "line": "#263855", "grid": "#95a7ca", "constellation": "#6f86b3",
        "label": "#17223c", "constellation_label": "#6b5b3e",
        "card": "#ffffff", "card_stroke": "#d8c7a8", "star_print": "#1e2b4a",
        "deep_sky": "#7a3f62", "glow": False,
        "moon": "#9a6428", "moon_dark": "#ffffff",
        "planet": "#1f6b5c",
    },
}

SYNODIC_MONTH = 29.530588853
NEW_MOON_EPOCH = datetime(2000, 1, 6, 18, 14)

DEFAULT_CITY = "shanghai"

# Public city-centre coordinates (rounded to ~0.01°) and standard UTC offsets.
# DST rules are handled separately below, using only the standard library.
CITY_PRESETS = {
    "shanghai": {"lat": 31.23, "lon": 121.47, "tz": 8.0, "place": "上海 Shanghai"},
    "beijing": {"lat": 39.90, "lon": 116.41, "tz": 8.0, "place": "北京 Beijing"},
    "tokyo": {"lat": 35.68, "lon": 139.69, "tz": 9.0, "place": "东京 Tokyo"},
    "singapore": {"lat": 1.35, "lon": 103.82, "tz": 8.0, "place": "新加坡 Singapore"},
    "sydney": {"lat": -33.87, "lon": 151.21, "tz": 10.0, "place": "悉尼 Sydney"},
    "auckland": {"lat": -36.85, "lon": 174.76, "tz": 12.0, "place": "奥克兰 Auckland"},
    "london": {"lat": 51.51, "lon": -0.13, "tz": 0.0, "place": "伦敦 London"},
    "paris": {"lat": 48.86, "lon": 2.35, "tz": 1.0, "place": "巴黎 Paris"},
    "reykjavik": {"lat": 64.15, "lon": -21.94, "tz": 0.0, "place": "雷克雅未克 Reykjavík"},
    "new-york": {"lat": 40.71, "lon": -74.01, "tz": -5.0, "place": "纽约 New York"},
    "los-angeles": {"lat": 34.05, "lon": -118.24, "tz": -8.0, "place": "洛杉矶 Los Angeles"},
    "delhi": {"lat": 28.61, "lon": 77.21, "tz": 5.5, "place": "新德里 New Delhi"},
}

# Wall-clock boundaries for the few presets that observe daylight saving time.
# Specs are ("last", month, hour, minute) or ("nth", month, n, hour, minute),
# always referring to a Sunday.
CITY_DST = {
    "london": {"start": ("last", 3, 1, 0), "end": ("last", 10, 2, 0)},
    "paris": {"start": ("last", 3, 2, 0), "end": ("last", 10, 3, 0)},
    "new-york": {"start": ("nth", 3, 2, 2, 0), "end": ("nth", 11, 1, 2, 0)},
    "los-angeles": {"start": ("nth", 3, 2, 2, 0), "end": ("nth", 11, 1, 2, 0)},
    "sydney": {"south": True, "start": ("nth", 10, 1, 2, 0), "end": ("nth", 4, 1, 3, 0)},
    "auckland": {"south": True, "start": ("last", 9, 2, 0), "end": ("nth", 4, 1, 3, 0)},
}


# ---------------------------------------------------------------------------
# Astronomy helpers
# ---------------------------------------------------------------------------
def julian_day_utc(dt_utc: datetime) -> float:
    y, m = dt_utc.year, dt_utc.month
    d = (dt_utc.day + dt_utc.hour / 24 + dt_utc.minute / 1440
         + dt_utc.second / 86400)
    if m <= 2:
        y -= 1
        m += 12
    a = y // 100
    b = 2 - a + a // 4
    return int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + d + b - 1524.5


def lst_hours(dt_local: datetime, lon_deg: float, tz_hours: float):
    utc = dt_local - timedelta(hours=tz_hours)
    jd = julian_day_utc(utc)
    t = (jd - 2451545.0) / 36525.0
    gmst = (280.46061837 + 360.98564736629 * (jd - 2451545.0)
            + 0.000387933 * t * t - t ** 3 / 38710000.0)
    lst = (gmst + lon_deg) % 360.0
    return lst / 15.0, utc


def alt_az(ra_h: float, dec_deg: float, lat_deg: float, lst_h: float):
    """Altitude and azimuth in degrees; azimuth is measured from North, eastward."""
    ha = math.radians((lst_h - ra_h) * 15.0)
    dec = math.radians(dec_deg)
    lat = math.radians(lat_deg)
    sin_alt = (math.sin(dec) * math.sin(lat)
               + math.cos(dec) * math.cos(lat) * math.cos(ha))
    alt = math.asin(max(-1.0, min(1.0, sin_alt)))
    y = math.sin(ha)
    x = math.cos(ha) * math.sin(lat) - math.tan(dec) * math.cos(lat)
    az = (math.atan2(y, x) + math.pi) % (2 * math.pi)
    return math.degrees(alt), math.degrees(az)


def project(alt: float, az: float, cx: float, cy: float, r: float):
    rr = r * (90.0 - alt) / 90.0
    a = math.radians(az)
    return cx - rr * math.sin(a), cy - rr * math.cos(a)


def galactic_to_radec(l_deg: float, b_deg: float):
    l, b = math.radians(l_deg), math.radians(b_deg)
    ra_n, dec_n = math.radians(192.85948), math.radians(27.12825)
    ra_g, dec_g = math.radians(266.40510), math.radians(-28.936175)
    n = (math.cos(dec_n) * math.cos(ra_n), math.cos(dec_n) * math.sin(ra_n), math.sin(dec_n))
    g = (math.cos(dec_g) * math.cos(ra_g), math.cos(dec_g) * math.sin(ra_g), math.sin(dec_g))
    l90 = (n[1] * g[2] - n[2] * g[1],
           n[2] * g[0] - n[0] * g[2],
           n[0] * g[1] - n[1] * g[0])
    x = math.cos(b) * math.cos(l) * g[0] + math.cos(b) * math.sin(l) * l90[0] + math.sin(b) * n[0]
    y = math.cos(b) * math.cos(l) * g[1] + math.cos(b) * math.sin(l) * l90[1] + math.sin(b) * n[1]
    z = math.cos(b) * math.cos(l) * g[2] + math.cos(b) * math.sin(l) * l90[2] + math.sin(b) * n[2]
    ra = math.degrees(math.atan2(y, x)) % 360.0 / 15.0
    dec = math.degrees(math.asin(z))
    return ra, dec


def moon_phase(dt_local: datetime, tz_hours: float):
    """Return (cycle fraction 0..1, illumination 0..1, 中文名, English name)."""
    utc = dt_local - timedelta(hours=tz_hours)
    days = (utc - NEW_MOON_EPOCH).total_seconds() / 86400.0
    frac = (days % SYNODIC_MONTH) / SYNODIC_MONTH
    illum = (1.0 - math.cos(2 * math.pi * frac)) / 2.0
    if frac < 0.03 or frac >= 0.97:
        cn, en = "新月", "New Moon"
    elif frac < 0.22:
        cn, en = "蛾眉月", "Waxing Crescent"
    elif frac < 0.28:
        cn, en = "上弦月", "First Quarter"
    elif frac < 0.47:
        cn, en = "盈凸月", "Waxing Gibbous"
    elif frac < 0.53:
        cn, en = "满月", "Full Moon"
    elif frac < 0.72:
        cn, en = "亏凸月", "Waning Gibbous"
    elif frac < 0.78:
        cn, en = "下弦月", "Last Quarter"
    else:
        cn, en = "残月", "Waning Crescent"
    return frac, illum, cn, en


def _ecliptic_to_equatorial(x: float, y: float, z: float, ecl_rad: float):
    """Rotate ecliptic rectangular coordinates into (RA hours, Dec degrees)."""
    xe = x
    ye = y * math.cos(ecl_rad) - z * math.sin(ecl_rad)
    ze = y * math.sin(ecl_rad) + z * math.cos(ecl_rad)
    ra = math.degrees(math.atan2(ye, xe)) % 360.0 / 15.0
    dec = math.degrees(math.atan2(ze, math.hypot(xe, ye)))
    return ra, dec


def _sun_helio_ecl(d: float):
    """Sun's geocentric ecliptic rectangular coordinates in AU.

    Earth's heliocentric position is the negative of this vector.
    """
    w = math.radians(282.9404 + 4.70935e-5 * d)
    e = 0.016709 - 1.151e-9 * d
    mean_anom = math.radians((356.0470 + 0.9856002585 * d) % 360.0)
    ecc_anom = mean_anom + e * math.sin(mean_anom) * (1.0 + e * math.cos(mean_anom))
    xv = math.cos(ecc_anom) - e
    yv = math.sqrt(1.0 - e * e) * math.sin(ecc_anom)
    lon = math.atan2(yv, xv) + w
    r = math.hypot(xv, yv)
    return r * math.cos(lon), r * math.sin(lon)


def sun_equatorial(dt_utc: datetime):
    """Low-precision Sun position (RA hours, Dec degrees); good to ~0.01°."""
    d = julian_day_utc(dt_utc) - 2451543.5
    xs, ys = _sun_helio_ecl(d)
    ecl = math.radians(23.4393 - 3.563e-7 * d)
    return _ecliptic_to_equatorial(xs, ys, 0.0, ecl)


def _planet_helio_ecl(key: str, d: float):
    """Heliocentric ecliptic rectangular coordinates (AU) for a planet."""
    n0, nd, i0, idot, w0, wd, a, e0, ed, m0, md = _PLANET_ELEMENTS[key]
    n_node = math.radians((n0 + nd * d) % 360.0)
    inc = math.radians(i0 + idot * d)
    w = math.radians((w0 + wd * d) % 360.0)
    e = e0 + ed * d
    mean_anom = math.radians((m0 + md * d) % 360.0)
    ecc_anom = mean_anom + e * math.sin(mean_anom) * (1.0 + e * math.cos(mean_anom))
    for _ in range(3):
        ecc_anom -= ((ecc_anom - e * math.sin(ecc_anom) - mean_anom)
                     / (1.0 - e * math.cos(ecc_anom)))
    xv = a * (math.cos(ecc_anom) - e)
    yv = a * math.sqrt(1.0 - e * e) * math.sin(ecc_anom)
    true_anom = math.atan2(yv, xv)
    r = math.hypot(xv, yv)
    xh = r * (math.cos(n_node) * math.cos(true_anom + w)
              - math.sin(n_node) * math.sin(true_anom + w) * math.cos(inc))
    yh = r * (math.sin(n_node) * math.cos(true_anom + w)
              + math.cos(n_node) * math.sin(true_anom + w) * math.cos(inc))
    zh = r * math.sin(true_anom + w) * math.sin(inc)
    if key not in ("jupiter", "saturn"):
        return xh, yh, zh

    # Main Jupiter/Saturn mutual perturbations (degrees in Schlyter's notes).
    mj = math.radians((19.8950 + 0.0830853001 * d) % 360.0)
    ms = math.radians((316.9670 + 0.0334442282 * d) % 360.0)
    if key == "jupiter":
        lon_corr = (-0.332 * math.sin(2 * mj - 5 * ms - math.radians(67.6))
                    - 0.056 * math.sin(2 * mj - 2 * ms + math.radians(21.0))
                    + 0.042 * math.sin(3 * mj - 5 * ms + math.radians(21.0))
                    - 0.036 * math.sin(mj - 2 * ms)
                    + 0.022 * math.cos(mj - ms)
                    + 0.023 * math.sin(2 * mj - 3 * ms + math.radians(52.0))
                    - 0.016 * math.sin(mj - 5 * ms - math.radians(69.0)))
        lat_corr = 0.0
    else:
        lon_corr = (0.812 * math.sin(2 * mj - 5 * ms - math.radians(67.6))
                    - 0.229 * math.cos(2 * mj - 4 * ms - math.radians(2.0))
                    + 0.119 * math.sin(mj - 2 * ms - math.radians(3.0))
                    + 0.046 * math.sin(2 * mj - 6 * ms - math.radians(69.0))
                    + 0.014 * math.sin(mj - 3 * ms + math.radians(32.0)))
        lat_corr = (-0.020 * math.cos(2 * mj - 4 * ms - math.radians(2.0))
                    + 0.018 * math.sin(2 * mj - 6 * ms - math.radians(49.0)))
    lon = math.atan2(yh, xh) + math.radians(lon_corr)
    lat = math.atan2(zh, math.hypot(xh, yh)) + math.radians(lat_corr)
    rr = math.hypot(xh, yh, zh)
    return (rr * math.cos(lat) * math.cos(lon),
            rr * math.cos(lat) * math.sin(lon),
            rr * math.sin(lat))


def planet_equatorial(key: str, dt_utc: datetime):
    """Low-precision geocentric planet position (RA hours, Dec degrees).

    Uses Keplerian elements and the main Jupiter/Saturn perturbations, good to
    roughly a fraction of a degree — fine for a beginner handout, not an almanac.
    """
    d = julian_day_utc(dt_utc) - 2451543.5
    xs, ys = _sun_helio_ecl(d)
    xh, yh, zh = _planet_helio_ecl(key, d)
    xg, yg, zg = xh + xs, yh + ys, zh
    ecl = math.radians(23.4393 - 3.563e-7 * d)
    return _ecliptic_to_equatorial(xg, yg, zg, ecl)


def planet_positions(dt_utc: datetime):
    """Return [(key, 中文名, English, RA hours, Dec deg), ...] for the five planets."""
    out = []
    for key, cn, en in PLANETS:
        ra, dec = planet_equatorial(key, dt_utc)
        out.append((key, cn, en, ra, dec))
    return out


def visible_planets(dt_local: datetime, lat_deg: float, lon_deg: float,
                    tz_hours: float, min_alt: float = 0.0):
    """Planets above min_alt at dt_local, as (key, cn, en, ra, dec, alt, az)."""
    lst, utc = lst_hours(dt_local, lon_deg, tz_hours)
    out = []
    for key, cn, en, ra, dec in planet_positions(utc):
        alt, az = alt_az(ra, dec, lat_deg, lst)
        if alt >= min_alt:
            out.append((key, cn, en, ra, dec, alt, az))
    return out


def _planet_altitude(key: str, dt_local: datetime, lat_deg: float,
                     lon_deg: float, tz_hours: float):
    ra, dec = planet_equatorial(key, dt_local - timedelta(hours=tz_hours))
    lst, _ = lst_hours(dt_local, lon_deg, tz_hours)
    return alt_az(ra, dec, lat_deg, lst)[0]


def _bisect_planet_crossing(key, t_a, t_b, threshold, lat_deg, lon_deg, tz_hours):
    f_a = _planet_altitude(key, t_a, lat_deg, lon_deg, tz_hours) - threshold
    for _ in range(20):
        mid = t_a + (t_b - t_a) / 2
        f_mid = _planet_altitude(key, mid, lat_deg, lon_deg, tz_hours) - threshold
        if (f_a > 0) == (f_mid > 0):
            t_a, f_a = mid, f_mid
        else:
            t_b = mid
    return t_a + (t_b - t_a) / 2


def planet_dark_windows(dt_local: datetime, lat_deg: float, lon_deg: float,
                        tz_hours: float, win=None, threshold: float = 0.0):
    """When each naked-eye planet is above the horizon inside tonight's dark window.

    Requires an ordinary astronomical dark window (dark_window()["status"] == "dark").
    Each entry is a dict with key, cn, en, start, end, minutes, whole_night.
    The longest above-horizon run is kept; entries are ordered by start time.
    """
    if win is None:
        win = dark_window(dt_local, lat_deg, lon_deg, tz_hours)
    if win.get("status") != "dark" or not win.get("dusk") or not win.get("dawn"):
        return []
    dark_start, dark_end = win["dusk"], win["dawn"]
    step = timedelta(minutes=10)
    out = []
    for key, cn, en in PLANETS:
        samples = []
        t = dark_start
        while t <= dark_end:
            samples.append((t, _planet_altitude(key, t, lat_deg, lon_deg, tz_hours)))
            t += step
        runs = []
        i = 0
        while i < len(samples):
            if samples[i][1] <= threshold:
                i += 1
                continue
            j = i
            while j + 1 < len(samples) and samples[j + 1][1] > threshold:
                j += 1
            rise = (dark_start if i == 0 else
                    _bisect_planet_crossing(key, samples[i - 1][0], samples[i][0],
                                            threshold, lat_deg, lon_deg, tz_hours))
            set_ = (dark_end if j >= len(samples) - 1 else
                    _bisect_planet_crossing(key, samples[j][0], samples[j + 1][0],
                                            threshold, lat_deg, lon_deg, tz_hours))
            runs.append((rise, set_))
            i = j + 1
        if not runs:
            continue
        rise, set_ = max(runs, key=lambda r: r[1] - r[0])
        out.append({
            "key": key, "cn": cn, "en": en,
            "start": rise, "end": set_,
            "minutes": (set_ - rise).total_seconds() / 60.0,
            "whole_night": rise == dark_start and set_ == dark_end,
        })
    out.sort(key=lambda e: (e["start"], e["end"]))
    return out


def planet_dark_summary(windows, win) -> str:
    """One compact line of planet hours inside the dark window, or '' if no dark."""
    if not win or win.get("status") != "dark":
        return ""
    prefix = "行星时段 Planets · "
    if not windows:
        return prefix + "暗夜中无可见行星"
    parts = []
    for e in windows:
        if e["whole_night"]:
            parts.append(f"{e['cn']} 整夜")
        else:
            parts.append(f"{e['cn']} {e['start']:%H:%M}–{e['end']:%H:%M}")
    return prefix + " · ".join(parts)


def moon_equatorial(dt_utc: datetime):
    """Low-precision Moon position (RA hours, Dec degrees), roughly a few arcminutes.

    Approximate Keplerian orbit plus the main longitude/latitude perturbation
    terms (after Paul Schlyter's public "Computing planetary positions" notes).
    Good enough for a beginner handout; not an ephemeris.
    """
    d = julian_day_utc(dt_utc) - 2451543.5
    n_node = math.radians((125.1228 - 0.0529538083 * d) % 360.0)
    inc = math.radians(5.1454)
    arg_per = math.radians((318.0634 + 0.1643573223 * d) % 360.0)
    a = 60.2666  # Earth radii
    e = 0.054900
    mean_anom = math.radians((115.3654 + 13.0649929509 * d) % 360.0)
    ecc_anom = mean_anom + e * math.sin(mean_anom) * (1.0 + e * math.cos(mean_anom))
    for _ in range(5):
        ecc_anom -= (ecc_anom - e * math.sin(ecc_anom) - mean_anom) / (1.0 - e * math.cos(ecc_anom))
    xv = a * (math.cos(ecc_anom) - e)
    yv = a * math.sqrt(1.0 - e * e) * math.sin(ecc_anom)
    true_anom = math.atan2(yv, xv)
    r = math.hypot(xv, yv)
    xh = r * (math.cos(n_node) * math.cos(true_anom + arg_per)
              - math.sin(n_node) * math.sin(true_anom + arg_per) * math.cos(inc))
    yh = r * (math.sin(n_node) * math.cos(true_anom + arg_per)
              + math.cos(n_node) * math.sin(true_anom + arg_per) * math.cos(inc))
    zh = r * math.sin(true_anom + arg_per) * math.sin(inc)
    lon = math.atan2(yh, xh)
    lat = math.atan2(zh, math.hypot(xh, yh))

    # Main perturbing terms from the Sun and Earth's figure.
    ms = math.radians((356.0470 + 0.9856002585 * d) % 360.0)
    ws = math.radians((282.9404 + 4.70935e-5 * d) % 360.0)
    l_sun = ms + ws
    l_moon = n_node + arg_per + mean_anom
    elong = l_moon - l_sun
    arg_lat = l_moon - n_node
    lon_corr = (
        -1.274 * math.sin(mean_anom - 2 * elong)
        + 0.658 * math.sin(2 * elong)
        - 0.186 * math.sin(ms)
        - 0.059 * math.sin(2 * mean_anom - 2 * elong)
        - 0.057 * math.sin(mean_anom - 2 * elong + ms)
        + 0.053 * math.sin(mean_anom + 2 * elong)
        + 0.046 * math.sin(2 * elong - ms)
        + 0.041 * math.sin(mean_anom - ms)
        - 0.035 * math.sin(elong)
        - 0.031 * math.sin(mean_anom + ms)
        - 0.015 * math.sin(2 * arg_lat - 2 * elong)
        + 0.011 * math.sin(mean_anom - 4 * elong)
    )
    lat_corr = (
        -0.173 * math.sin(arg_lat - 2 * elong)
        - 0.055 * math.sin(mean_anom - arg_lat - 2 * elong)
        - 0.046 * math.sin(mean_anom + arg_lat - 2 * elong)
        + 0.033 * math.sin(arg_lat + 2 * elong)
        + 0.017 * math.sin(2 * mean_anom + arg_lat)
    )
    lon += math.radians(lon_corr)
    lat += math.radians(lat_corr)
    x = r * math.cos(lat) * math.cos(lon)
    y = r * math.cos(lat) * math.sin(lon)
    z = r * math.sin(lat)
    ecl = math.radians(23.4393 - 3.563e-7 * d)
    return _ecliptic_to_equatorial(x, y, z, ecl)


def _sun_altitude(dt_local: datetime, lat_deg: float, lon_deg: float, tz_hours: float):
    ra, dec = sun_equatorial(dt_local - timedelta(hours=tz_hours))
    lst, _ = lst_hours(dt_local, lon_deg, tz_hours)
    return alt_az(ra, dec, lat_deg, lst)[0]


def _bisect_sun_crossing(t_a, t_b, threshold, lat_deg, lon_deg, tz_hours):
    f_a = _sun_altitude(t_a, lat_deg, lon_deg, tz_hours) - threshold
    for _ in range(24):
        mid = t_a + (t_b - t_a) / 2
        f_mid = _sun_altitude(mid, lat_deg, lon_deg, tz_hours) - threshold
        if (f_a > 0) == (f_mid > 0):
            t_a, f_a = mid, f_mid
        else:
            t_b = mid
    return t_a + (t_b - t_a) / 2


def dark_window(dt_local: datetime, lat_deg: float, lon_deg: float, tz_hours: float,
                threshold: float = -18.0):
    """Astronomical dark window for the night beginning on dt_local's date.

    Scans local noon to next local noon on a 5-minute grid with bisection for
    the crossings. Returns a dict:
      status  : "dark" (Sun drops below threshold for a while), "twilight"
                (Sun sets but never reaches the threshold, e.g. white night),
                "polar-day" (Sun never sets), or "polar-night" (Sun never gets
                above the threshold all day)
      dusk    : naive local datetime of the evening crossing, or None
      dawn    : naive local datetime of the morning crossing, or None
      minutes : duration of the dark window
    Daylight-saving changes inside the night are ignored (fixed UTC offset).
    """
    start = datetime.combine(dt_local.date(), time(12, 0))
    end = start + timedelta(days=1)
    step = timedelta(minutes=5)
    samples = []
    t = start
    while t <= end:
        samples.append((t, _sun_altitude(t, lat_deg, lon_deg, tz_hours)))
        t += step
    below = [alt <= threshold for _, alt in samples]
    if all(below):
        return {"status": "polar-night", "dusk": None, "dawn": None, "minutes": 1440.0}
    best = None
    i = 0
    while i < len(samples):
        if not below[i]:
            i += 1
            continue
        j = i
        while j + 1 < len(samples) and below[j + 1]:
            j += 1
        if best is None or (j - i) > (best[1] - best[0]):
            best = (i, j)
        i = j + 1
    if best is None:
        min_alt = min(alt for _, alt in samples)
        status = "twilight" if min_alt <= -0.833 else "polar-day"
        return {"status": status, "dusk": None, "dawn": None, "minutes": 0.0}
    i, j = best
    if i == 0 or j == len(samples) - 1:
        return {"status": "polar-night", "dusk": None, "dawn": None, "minutes": 1440.0}
    dusk = _bisect_sun_crossing(samples[i - 1][0], samples[i][0], threshold,
                                lat_deg, lon_deg, tz_hours)
    dawn = _bisect_sun_crossing(samples[j][0], samples[j + 1][0], threshold,
                                lat_deg, lon_deg, tz_hours)
    return {"status": "dark", "dusk": dusk, "dawn": dawn,
            "minutes": (dawn - dusk).total_seconds() / 60.0}


def format_duration(minutes: float) -> str:
    total = int(round(minutes))
    return f"{total // 60}h {total % 60:02d}m"


def dark_window_summary(win) -> str:
    """One short bilingual line describing a dark_window() result."""
    if win["status"] == "dark" and win["dusk"] and win["dawn"]:
        return (f"天文暗夜 Dark window · {win['dusk']:%H:%M} → {win['dawn']:%H:%M}"
                f" · {format_duration(win['minutes'])}")
    if win["status"] == "twilight":
        return "天文暗夜 Dark window · 白夜 White night（无天文暗夜）"
    if win["status"] == "polar-day":
        return "天文暗夜 Dark window · 极昼 Midnight sun（无暗夜）"
    return "天文暗夜 Dark window · 极夜 Polar night（全天暗夜）"


def moon_lit_path(cx: float, cy: float, r: float, frac: float):
    """SVG path for the sunlit part of a Moon glyph.

    frac is the cycle fraction from moon_phase(). Returns None for a new moon,
    "" for a full moon (caller fills the whole disc), otherwise a path string.
    Waxing phases are lit on the right, waning on the left.
    """
    if frac < 0.02 or frac > 0.98:
        return None
    illum = (1.0 - math.cos(2 * math.pi * frac)) / 2.0
    if illum > 0.995:
        return ""
    semi = max(r * abs(math.cos(2 * math.pi * frac)), 0.01)
    sweep_back = 1 if illum >= 0.5 else 0
    if frac < 0.5:  # waxing: right limb
        return (f"M {cx:.1f} {cy - r:.1f} A {r:.1f} {r:.1f} 0 0 1 {cx:.1f} {cy + r:.1f} "
                f"A {semi:.1f} {r:.1f} 0 0 {sweep_back} {cx:.1f} {cy - r:.1f} Z")
    # waning: left limb
    return (f"M {cx:.1f} {cy + r:.1f} A {r:.1f} {r:.1f} 0 0 1 {cx:.1f} {cy - r:.1f} "
            f"A {semi:.1f} {r:.1f} 0 0 {sweep_back} {cx:.1f} {cy + r:.1f} Z")


def direction_name(az: float):
    names_cn = ["北", "东北", "东", "东南", "南", "西南", "西", "西北"]
    names_en = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    idx = int(((az % 360.0) + 22.5) // 45) % 8
    return names_cn[idx], names_en[idx]


def visible_deep_sky(lat_deg: float, lst_h: float, min_alt: float = 10.0):
    """Return visible deep-sky landmarks as (object tuple, alt, az), highest first."""
    found = []
    for obj in DEEP_SKY:
        alt, az = alt_az(obj[4], obj[5], lat_deg, lst_h)
        if alt >= min_alt:
            found.append((obj, alt, az))
    found.sort(key=lambda item: item[1], reverse=True)
    return found


def _legend_text_width(text: str, size: float) -> float:
    """Rough pixel width estimate for compact legend wrapping (no font metrics needed)."""
    width = 0.0
    for ch in text:
        if ch == " ":
            width += size * 0.35
        elif ord(ch) < 128:
            width += size * 0.62
        else:
            width += size
    return width


def deep_sky_legend_lines(visible, max_width: float = 860.0, font_size: float = 11.5):
    """Wrap every visible deep-sky code + Chinese name into compact legend lines."""
    if not visible:
        return []
    prefix = "深空彩蛋 Deep-sky · "
    sep = " · "
    lines = []
    current = prefix
    current_w = _legend_text_width(prefix, font_size)
    for entry in visible:
        obj = entry[0]
        item = f"{obj[0]} {obj[1]}"
        item_w = _legend_text_width(item, font_size)
        sep_w = _legend_text_width(sep, font_size) if current != prefix else 0.0
        if current != prefix and current_w + sep_w + item_w > max_width:
            lines.append(current)
            current = item
            current_w = item_w
        else:
            if current != prefix:
                current += sep
                current_w += sep_w
            current += item
            current_w += item_w
    lines.append(current)
    return lines


def format_latitude(lat: float) -> str:
    return f"{'北纬' if lat >= 0 else '南纬'} {abs(lat):.2f}°"


def format_longitude(lon: float) -> str:
    return f"{'东经' if lon >= 0 else '西经'} {abs(lon):.2f}°"


def format_utc_offset(hours: float) -> str:
    sign = "+" if hours >= 0 else "-"
    total_minutes = int(round(abs(hours) * 60))
    whole, minutes = divmod(total_minutes, 60)
    return f"UTC{sign}{whole}:{minutes:02d}" if minutes else f"UTC{sign}{whole}"


def _last_sunday(year: int, month: int) -> int:
    d = calendar.monthrange(year, month)[1]
    while date(year, month, d).weekday() != 6:  # Sunday
        d -= 1
    return d


def _nth_sunday(year: int, month: int, n: int) -> int:
    first = date(year, month, 1)
    first_sunday = 1 + (6 - first.weekday()) % 7
    return first_sunday + (n - 1) * 7


def _dst_boundary(year: int, spec) -> datetime:
    if spec[0] == "last":
        _, month, hour, minute = spec
        day = _last_sunday(year, month)
    else:
        _, month, n, hour, minute = spec
        day = _nth_sunday(year, month, n)
    return datetime(year, month, day, hour, minute)


def city_timezone_offset(city_key: str, dt: datetime) -> float:
    """Return the UTC offset (hours) for a naive local datetime and city preset."""
    city = CITY_PRESETS[city_key]
    rule = CITY_DST.get(city_key)
    if not rule:
        return city["tz"]
    start = _dst_boundary(dt.year, rule["start"])
    end = _dst_boundary(dt.year, rule["end"])
    if rule.get("south"):
        active = dt < end or dt >= start
    else:
        active = start <= dt < end
    return city["tz"] + (1.0 if active else 0.0)


def resolve_city_defaults(args):
    """Fill city-derived lat/lon/tz/place defaults when the caller left them unset."""
    city_key = getattr(args, "city", None) or DEFAULT_CITY
    if city_key not in CITY_PRESETS:
        raise ValueError(f"unknown city preset: {city_key}")
    city = CITY_PRESETS[city_key]
    dt = datetime.strptime(f"{args.date} {args.time}", "%Y-%m-%d %H:%M")
    if getattr(args, "lat", None) is None:
        args.lat = city["lat"]
    if getattr(args, "lon", None) is None:
        args.lon = city["lon"]
    if getattr(args, "place", None) is None:
        args.place = city["place"]
    if getattr(args, "tz", None) is None:
        args.tz = city_timezone_offset(city_key, dt)
    return args


# ---------------------------------------------------------------------------
# Label collision helper
# ---------------------------------------------------------------------------
class LabelPlacer:
    def __init__(self):
        self.boxes = []

    @staticmethod
    def _overlap(a, b, pad=5.0):
        return not (a[2] + pad < b[0] or b[2] + pad < a[0]
                    or a[3] + pad < b[1] or b[3] + pad < a[1])

    def place(self, box):
        for other in self.boxes:
            if self._overlap(box, other):
                return False
        self.boxes.append(box)
        return True


def _segments_cross(a, b, c, d):
    """Return True when open segments a-b and c-d intersect."""
    def orient(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    o1, o2 = orient(a, b, c), orient(a, b, d)
    o3, o4 = orient(c, d, a), orient(c, d, b)
    return (o1 > 0) != (o2 > 0) and (o3 > 0) != (o4 > 0)


# ---------------------------------------------------------------------------
# SVG piece builders
# ---------------------------------------------------------------------------
def _text(x, y, s, size, fill, family="sans", weight="400", anchor="middle",
          spacing=None, opacity=None, extra=""):
    fam = ("'Noto Serif CJK SC', 'Source Han Serif SC', 'Songti SC', 'STSong', 'SimSun', serif"
           if family == "serif"
           else "'Noto Sans CJK SC', 'Microsoft YaHei', 'PingFang SC', 'Noto Sans', sans-serif")
    attrs = [f'x="{x:.1f}"', f'y="{y:.1f}"', f'text-anchor="{anchor}"',
             f'font-family="{fam}"', f'font-size="{size}"', f'fill="{fill}"',
             f'font-weight="{weight}"']
    if spacing is not None:
        attrs.append(f'letter-spacing="{spacing}"')
    if opacity is not None:
        attrs.append(f'fill-opacity="{opacity}"')
    if extra:
        attrs.append(extra)
    return f'<text {" ".join(attrs)}>{escape(s)}</text>'


def make_svg(args):
    theme = THEMES[args.theme]
    dt = datetime.strptime(f"{args.date} {args.time}", "%Y-%m-%d %H:%M")
    lst, utc = lst_hours(dt, args.lon, args.tz)
    lat = args.lat
    moon_frac, moon_illum, moon_cn, moon_en = moon_phase(dt, args.tz)
    moon_ra, moon_dec = moon_equatorial(utc)
    moon_alt, moon_az = alt_az(moon_ra, moon_dec, lat, lst)
    W, H = 1050, 1485  # A4 at 5 px/mm, viewBox units only
    cx, cy, R = 525, 665, 375
    planet_objs = []
    for pkey, pcn, pen, pra, pdec in planet_positions(utc):
        palt, paz = alt_az(pra, pdec, lat, lst)
        if palt >= 0.0:
            px, py = project(palt, paz, cx, cy, R)
            planet_objs.append((pkey, pcn, pen, palt, paz, px, py))

    def alt_az_star(star):
        return alt_az(star[3], star[4], lat, lst)

    def pos_of(key, weights=None):
        s = STAR_BY_KEY[key]
        alt, az = alt_az_star(s)
        x, y = project(alt, az, cx, cy, R)
        return alt, az, x, y

    out = []
    add = out.append

    add(f'<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 {W} {H}">')
    add(f'''<defs>
  <linearGradient id="pageBg" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{theme['bg_top']}"/>
    <stop offset="0.55" stop-color="{theme['bg_mid']}"/>
    <stop offset="1" stop-color="{theme['bg_bottom']}"/>
  </linearGradient>
  <radialGradient id="skyFill" cx="50%" cy="46%" r="58%">
    <stop offset="0" stop-color="{theme['sky_center']}" stop-opacity="{0.98 if args.theme == 'dark' else 1}"/>
    <stop offset="0.62" stop-color="{theme['sky_mid']}" stop-opacity="{0.96 if args.theme == 'dark' else 1}"/>
    <stop offset="1" stop-color="{theme['sky_edge']}" stop-opacity="{0.98 if args.theme == 'dark' else 1}"/>
  </radialGradient>
  <radialGradient id="halo" cx="50%" cy="50%" r="50%">
    <stop offset="0" stop-color="#ffffff" stop-opacity="0.55"/>
    <stop offset="1" stop-color="#ffffff" stop-opacity="0"/>
  </radialGradient>
  <filter id="glow" x="-200%" y="-200%" width="500%" height="500%">
    <feGaussianBlur stdDeviation="3.2" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <clipPath id="skyClip"><circle cx="{cx}" cy="{cy}" r="{R}"/></clipPath>
</defs>''')
    add(f'<rect width="{W}" height="{H}" fill="url(#pageBg)"/>')

    # Header
    add(_text(cx, 62, "STARLEAF · ELINGWEN'S TROVE", 15, theme["accent"], anchor="middle", spacing=4, opacity=0.9))
    add(_text(cx, 126, args.title, 56, theme["text"], family="serif", weight="600", spacing=8))
    add(_text(cx, 168, "TONIGHT'S SKY", 21, theme["muted"], anchor="middle", spacing=7, opacity=0.85))
    tz_label = format_utc_offset(args.tz)
    meta = f"{args.place}  ·  {dt.year} 年 {dt.month} 月 {dt.day} 日  ·  {args.time}  ·  {tz_label}"
    add(_text(cx, 210, meta, 21, theme["muted"], anchor="middle", spacing=1, opacity=0.95))
    add(f'<line x1="{cx-160}" y1="232" x2="{cx+160}" y2="232" stroke="{theme["accent"]}" stroke-opacity="0.55" stroke-width="1.3"/>')

    # Sky disc
    add(f'<circle cx="{cx}" cy="{cy}" r="{R+15}" fill="{theme["bg_top"] if args.theme == "dark" else "#ffffff"}" stroke="{theme["accent"]}" stroke-opacity="0.35" stroke-width="1.2"/>')
    add(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#skyFill)" stroke="{theme["line"]}" stroke-width="2.2"/>')
    add('<g clip-path="url(#skyClip)">')

    # Milky Way (subtle points transformed from galactic coordinates)
    rng = random.Random(1219)
    add(f'<g fill="{"#b9c9ff" if args.theme == "dark" else "#8ea6d8"}">')
    for _ in range(520):
        l = rng.uniform(0, 360)
        b = rng.gauss(0, 5.5)
        ra, dec = galactic_to_radec(l, b)
        alt_g, az_g = alt_az(ra, dec, lat, lst)
        if alt_g < 3:
            continue
        x, y = project(alt_g, az_g, cx, cy, R)
        rr = rng.uniform(0.7, 2.0)
        op = rng.uniform(0.05, 0.19) * (0.55 + 0.45 * (90 - alt_g) / 90)
        if args.theme == "print":
            op *= 0.65
        add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rr:.2f}" fill-opacity="{op:.3f}"/>')
    add('</g>')

    # faint background stars
    add(f'<g fill="{"#e8eeff" if args.theme == "dark" else "#6d80a8"}">')
    for _ in range(430):
        ang = rng.uniform(0, 2 * math.pi)
        rad = R * math.sqrt(rng.uniform(0, 1))
        x = cx + rad * math.cos(ang)
        y = cy + rad * math.sin(ang)
        rr = rng.uniform(0.45, 1.25)
        op = rng.uniform(0.18, 0.58) * (1.0 if args.theme == "dark" else 0.55)
        add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rr:.2f}" fill-opacity="{op:.2f}"/>')
    add('</g>')

    # Altitude rings and spokes
    for alt_ring in (30, 60):
        rr = R * (90 - alt_ring) / 90
        add(f'<circle cx="{cx}" cy="{cy}" r="{rr:.1f}" fill="none" stroke="{theme["grid"]}" stroke-opacity="0.25" stroke-width="1" stroke-dasharray="3 7"/>')
    for az in range(0, 360, 30):
        a = math.radians(az)
        x1, y1 = cx - R * math.sin(a), cy - R * math.cos(a)
        add(f'<line x1="{cx}" y1="{cy}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{theme["grid"]}" stroke-opacity="0.12" stroke-width="1"/>')

    # Horizon rim and ticks
    add(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{theme["line"]}" stroke-opacity="0.9" stroke-width="2"/>')
    for az in range(0, 360, 10):
        a = math.radians(az)
        r1 = R - (12 if az % 30 == 0 else 6)
        x1, y1 = cx - r1 * math.sin(a), cy - r1 * math.cos(a)
        x2, y2 = cx - R * math.sin(a), cy - R * math.cos(a)
        add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{theme["line"]}" stroke-opacity="0.5" stroke-width="1.2"/>')

    # Zenith marker
    add(f'<circle cx="{cx}" cy="{cy}" r="2.5" fill="{theme["accent"]}" fill-opacity="0.8"/>')
    add(_text(cx + 9, cy - 8, "天顶 Zenith", 14, theme["muted"], anchor="start", opacity=0.75))

    # Constellation lines
    for _, _, chains in CONSTELLATIONS:
        for chain in chains:
            pts = [pos_of(k) for k in chain]
            seg = []
            for alt, az, x, y in pts:
                if alt >= 1.0:
                    seg.append((x, y))
                else:
                    if len(seg) >= 2:
                        add('<polyline points="' + ' '.join(f'{px:.1f},{py:.1f}' for px, py in seg) +
                            f'" fill="none" stroke="{theme["constellation"]}" stroke-opacity="0.48" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>')
                    seg = []
            if len(seg) >= 2:
                add('<polyline points="' + ' '.join(f'{px:.1f},{py:.1f}' for px, py in seg) +
                    f'" fill="none" stroke="{theme["constellation"]}" stroke-opacity="0.48" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>')

    # Visible stars: compute, draw dots first, then labels (brightest first)
    visible = []  # (star tuple, alt, az, x, y)
    for s in STARS:
        alt, az = alt_az_star(s)
        if alt >= 1.0:
            x, y = project(alt, az, cx, cy, R)
            visible.append((s, alt, az, x, y))

    for s, alt, az, x, y in visible:
        key, cn, en, ra, dec, mag, color = s
        rad = max(2.2, 3.2 + (2.6 - mag) * 2.6)
        fill = color if theme["star_print"] is None else theme["star_print"]
        if theme["glow"] and mag <= 1.1:
            add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rad*3.4:.1f}" fill="url(#halo)" opacity="0.85"/>')
            add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rad:.1f}" fill="{fill}" filter="url(#glow)"/>')
        elif theme["glow"]:
            add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rad*2.0:.1f}" fill="{fill}" opacity="0.13"/>')
            add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rad:.1f}" fill="{fill}" opacity="{0.95 if mag < 2.4 else 0.85}"/>')
        else:
            add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rad:.1f}" fill="{fill}"/>')

    # Deep-sky landmarks: small constellation-like symbols, distinct from star dots.
    visible_dso = []
    for obj in DEEP_SKY:
        alt_d, az_d = alt_az(obj[4], obj[5], lat, lst)
        if alt_d >= 10.0:
            dx, dy = project(alt_d, az_d, cx, cy, R)
            visible_dso.append((obj, alt_d, az_d, dx, dy))
    for obj, alt_d, az_d, dx, dy in visible_dso:
        code, cn, en, kind, _, _, _ = obj
        dcol = theme["deep_sky"]
        add(f'<g class="dso" data-dso="{escape(code)}" opacity="0.92">')
        if kind == "galaxy":
            add(f'<ellipse cx="{dx:.1f}" cy="{dy:.1f}" rx="8.2" ry="4.1" transform="rotate(-28 {dx:.1f} {dy:.1f})" fill="none" stroke="{dcol}" stroke-width="1.5"/>')
            add(f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="1.2" fill="{dcol}"/>')
        elif kind == "nebula":
            add(f'<path d="M {dx:.1f} {dy-6.2:.1f} L {dx+6.2:.1f} {dy:.1f} L {dx:.1f} {dy+6.2:.1f} L {dx-6.2:.1f} {dy:.1f} Z" fill="{dcol}" fill-opacity="0.18" stroke="{dcol}" stroke-width="1.4"/>')
        else:
            add(f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="6.4" fill="none" stroke="{dcol}" stroke-width="1.4" stroke-dasharray="2 2.4"/>')
            add(f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="1.4" fill="{dcol}"/>')
        add('</g>')

    # Naked-eye planets: teal ring-and-dot markers, distinct from stars, deep sky, and Moon.
    for pkey, pcn, pen, palt, paz, px, py in planet_objs:
        pcol = theme["planet"]
        add(f'<g class="planet" data-planet="{pkey}" data-alt="{int(round(palt))}">')
        if theme["glow"]:
            add(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="10.0" fill="{pcol}" opacity="0.10"/>')
        if pkey == "saturn":
            add(f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="8.4" ry="3.1" '
                f'transform="rotate(-22 {px:.1f} {py:.1f})" fill="none" '
                f'stroke="{pcol}" stroke-width="1.5"/>')
        add(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.8" '
            f'fill="{theme["sky_center"] if args.theme == "dark" else "#ffffff"}" '
            f'fill-opacity="0.76" stroke="{pcol}" stroke-width="1.6"/>')
        add(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="1.8" fill="{pcol}"/>')
        add('</g>')

    # The Moon: phase-shaped glyph drawn at its computed place in the sky.
    moon_info = None
    if moon_alt > 0:
        mx, my = project(moon_alt, moon_az, cx, cy, R)
        mr = 11.5
        moon_info = {"x": mx, "y": my, "r": mr}
        phase_slug = moon_en.lower().replace(" ", "-")
        add(f'<g class="moon" data-moon="1" data-phase="{phase_slug}" '
            f'data-illum="{int(round(moon_illum * 100))}">')
        if theme["glow"]:
            add(f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr * 2.3:.1f}" '
                f'fill="{theme["moon"]}" opacity="0.10"/>')
        add(f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr:.1f}" '
            f'fill="{theme["moon_dark"]}" fill-opacity="{0.62 if theme["glow"] else 1.0}" '
            f'stroke="{theme["moon"]}" stroke-width="1.5"/>')
        lit_path = moon_lit_path(mx, my, mr, moon_frac)
        if lit_path == "":
            add(f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr - 0.8:.1f}" fill="{theme["moon"]}"/>')
        elif lit_path:
            add(f'<path d="{lit_path}" fill="{theme["moon"]}"/>')
        add('</g>')

    # Label placement order: constellation names first (they sit inside the pattern),
    # then the Moon label, then bright-star labels, then fainter stars.
    placer = LabelPlacer()
    leader_lines = []
    zenith_box = (cx + 5, cy - 24, cx + 92, cy + 4)
    placer.place(zenith_box)
    dot_boxes = []
    for s, alt, az, x, y in visible:
        rad = max(2.2, 3.2 + (2.6 - s[5]) * 2.6)
        dot_boxes.append((x - rad, y - rad, x + rad, y + rad))
    if moon_info:
        dot_boxes.append((moon_info["x"] - moon_info["r"] - 3,
                          moon_info["y"] - moon_info["r"] - 3,
                          moon_info["x"] + moon_info["r"] + 3,
                          moon_info["y"] + moon_info["r"] + 3))
    planet_icon_boxes = [(px - 10, py - 10, px + 10, py + 10)
                         for _, _, _, _, _, px, py in planet_objs]
    dot_boxes.extend(planet_icon_boxes)
    dso_icon_boxes = [(dx - 7, dy - 7, dx + 7, dy + 7)
                      for _, _, _, dx, dy in visible_dso] + planet_icon_boxes

    def hits_dot(box, pad=1.0):
        return any(LabelPlacer._overlap(box, d, pad) for d in dot_boxes)

    const_placer = LabelPlacer()
    const_placer.boxes.append(zenith_box)
    for cn, en, chains in CONSTELLATIONS:
        keys = []
        for chain in chains:
            for k in chain:
                if k not in keys:
                    keys.append(k)
        pts = []
        for k in keys:
            alt, az, x, y = pos_of(k)
            if alt >= 10:
                pts.append((x, y))
        if len(pts) < 2:
            continue
        mx = sum(p[0] for p in pts) / len(pts)
        my = sum(p[1] for p in pts) / len(pts)
        fs_cn, fs_en = 17, 10
        tw = max(len(cn) * fs_cn, len(en) * fs_en * 0.62) + 8
        th = 36
        offsets = [(0, 0), (0, -28), (0, 28), (-32, 0), (32, 0),
                   (-32, -24), (32, 24), (-34, 24), (34, -24),
                   (0, -46), (0, 46), (-55, 0), (55, 0),
                   (-55, -30), (55, 30), (-55, 30), (55, -30)]
        for avoid_dots in (True, False):
            placed_const = False
            for ox, oy in offsets:
                tx, ty = mx + ox, my + oy
                if math.hypot(tx - cx, ty - cy) > R - 36:
                    continue
                box = (tx - tw / 2, ty - th / 2, tx + tw / 2, ty + th / 2)
                if avoid_dots and hits_dot(box, 0.0):
                    continue
                if const_placer.place(box):
                    placer.boxes.append(box)
                    add(_text(tx, ty - 1, cn, fs_cn, theme["constellation_label"],
                              family="serif", anchor="middle", spacing=1, opacity=0.95))
                    add(_text(tx, ty + 15, en, fs_en, theme["constellation_label"],
                              anchor="middle", spacing=0.5, opacity=0.72))
                    placed_const = True
                    break
            if placed_const:
                break

    if moon_info:
        mx, my, mr = moon_info["x"], moon_info["y"], moon_info["r"]
        fs = 14.5
        label = "月亮 Moon"
        w = 2 * fs + 4 + 4 * fs * 0.64 + 8
        h = fs + 5
        moon_dirs = [(1, 0), (-1, 0), (0, -1), (0, 1),
                     (0.7, -0.7), (-0.7, -0.7), (0.7, 0.7), (-0.7, 0.7)]
        placed_moon = False
        for avoid_dots in (True, False):
            for scale in (1.0, 1.45, 2.0, 2.7, 3.5):
                for ux, uy in moon_dirs:
                    tx = mx + ux * (mr + 5 + w / 2) * scale
                    ty = my + uy * (mr + 5 + h / 2) * scale
                    box = (tx - w / 2, ty - h / 2, tx + w / 2, ty + h / 2)
                    if any(math.hypot(bx - cx, by - cy) > R - 4
                           for bx in (box[0], box[2]) for by in (box[1], box[3])):
                        continue
                    if any(LabelPlacer._overlap(box, other) for other in placer.boxes):
                        continue
                    if avoid_dots and any(LabelPlacer._overlap(box, d, 1.0) for d in dot_boxes):
                        continue
                    if any(LabelPlacer._overlap(box, d, 0.0) for d in dso_icon_boxes):
                        continue
                    placer.boxes.append(box)
                    if scale > 1.3:
                        nx = min(max(mx, box[0]), box[2])
                        ny = min(max(my, box[1]), box[3])
                        add(f'<line x1="{mx:.1f}" y1="{my:.1f}" x2="{nx:.1f}" y2="{ny:.1f}" '
                            f'stroke="{theme["moon"]}" stroke-opacity="0.45" stroke-width="0.9"/>')
                    add(_text(tx, ty + fs * 0.34, label, fs, theme["moon"],
                              anchor="middle", spacing=0.4, weight="600", opacity=0.96))
                    placed_moon = True
                    break
                if placed_moon:
                    break
            if placed_moon:
                break

    # Planet labels get priority right after the Moon, before star labels.
    planet_dirs = [(1, 0), (-1, 0), (0, -1), (0, 1),
                   (0.7, -0.7), (-0.7, -0.7), (0.7, 0.7), (-0.7, 0.7)]
    for pkey, pcn, pen, palt, paz, px, py in planet_objs:
        label = f"{pcn} {pen}"
        placed_planet = False
        for fs, scales in ((14.0, (1.0, 1.45, 2.0, 2.7, 3.5)),
                           (12.0, (1.0, 1.45, 2.0, 2.8, 3.8))):
            w = 2 * fs + 4 + len(pen) * fs * 0.62 + 8
            h = fs + 5
            for avoid_dots in (True, False):
                options = []
                for scale in scales:
                    for ux, uy in planet_dirs:
                        tx = px + ux * (10 + w / 2) * scale
                        ty = py + uy * (10 + h / 2) * scale
                        box = (tx - w / 2, ty - h / 2, tx + w / 2, ty + h / 2)
                        if any(math.hypot(bx - cx, by - cy) > R - 4
                               for bx in (box[0], box[2])
                               for by in (box[1], box[3])):
                            continue
                        if any(LabelPlacer._overlap(box, other) for other in placer.boxes):
                            continue
                        if avoid_dots and any(LabelPlacer._overlap(box, d, 1.0)
                                              for d in dot_boxes):
                            continue
                        if any(LabelPlacer._overlap(box, d, 0.0) for d in dso_icon_boxes):
                            continue
                        cost = math.hypot(tx - px, ty - py)
                        options.append((cost, box, tx, ty, scale))
                if options:
                    _, box, tx, ty, scale = min(options, key=lambda o: o[0])
                    placer.boxes.append(box)
                    if scale > 1.3:
                        nx = min(max(px, box[0]), box[2])
                        ny = min(max(py, box[1]), box[3])
                        add(f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{nx:.1f}" y2="{ny:.1f}" '
                            f'stroke="{theme["planet"]}" stroke-opacity="0.40" stroke-width="0.9"/>')
                    add(_text(tx, ty + fs * 0.34, label, fs, theme["planet"],
                              anchor="middle", spacing=0.4, weight="600", opacity=0.96))
                    placed_planet = True
                    break
            if placed_planet:
                break

    def draw_star_label(item):
        s, alt, az, x, y = item
        key, cn, en, ra, dec, mag, color = s
        if not cn or mag > 2.7:
            return None
        rad = max(2.2, 3.2 + (2.6 - mag) * 2.6)
        directions = [
            (1, 0), (-1, 0), (0, -1), (0, 1),
            (0.72, -0.72), (-0.72, -0.72), (0.72, 0.72), (-0.72, 0.72),
            (0.38, -0.92), (-0.38, -0.92), (0.38, 0.92), (-0.38, 0.92),
            (0.92, -0.38), (-0.92, -0.38), (0.92, 0.38), (-0.92, 0.38),
        ]

        def attempt(fs, show_en, scales):
            fs_en = 11 if show_en else 0
            w = max(len(cn) * fs, (len(en) * fs_en * 0.62 if show_en else 0)) + 8
            h = fs + (fs_en + 5 if show_en else 0) + 4
            dx = w / 2 + rad + 5
            dy = h / 2 + rad + 5
            candidates = [
                (ux * dx * scale, uy * dy * scale)
                for scale in scales
                for ux, uy in directions
            ]
            for avoid_dots in (True,):
                options = []
                for ox, oy in candidates:
                    tx, ty = x + ox, y + oy
                    box = (tx - w / 2, ty - h / 2, tx + w / 2, ty + h / 2)
                    # Keep the whole label box inside the sky disc, so labels for
                    # low-altitude stars can sit closer to the limb without clipping.
                    if any(math.hypot(bx - cx, by - cy) > R - 4
                           for bx in (box[0], box[2]) for by in (box[1], box[3])):
                        continue
                    if avoid_dots and hits_dot(box, 1.0):
                        continue
                    if any(LabelPlacer._overlap(box, other) for other in placer.boxes):
                        continue
                    nx = min(max(x, box[0]), box[2])
                    ny = min(max(y, box[1]), box[3])
                    needs_line = abs(ox) > dx * 1.15 or abs(oy) > dy * 1.15
                    cost = math.hypot(ox, oy)
                    if needs_line:
                        seg = ((x, y), (nx, ny))
                        crossings = sum(
                            1 for other in leader_lines
                            if _segments_cross(seg[0], seg[1], other[0], other[1])
                        )
                        cost += crossings * 160
                    options.append((cost, box, tx, ty, nx, ny, needs_line))
                if options:
                    _, box, tx, ty, nx, ny, needs_line = min(options, key=lambda o: o[0])
                    placer.boxes.append(box)
                    if needs_line:
                        leader_lines.append(((x, y), (nx, ny)))
                        add(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{nx:.1f}" y2="{ny:.1f}" '
                            f'stroke="{theme["label"]}" stroke-opacity="0.28" stroke-width="0.8"/>')
                    add(_text(tx, ty + fs * 0.35, cn, fs, theme["label"],
                              family="serif", anchor="middle", spacing=1, opacity=0.95))
                    if show_en:
                        add(_text(tx, ty + fs * 0.35 + fs_en + 3, en, fs_en, theme["muted"], anchor="middle"))
                    return box
            return None

        fs_main = 22 if mag < 1.2 else (19 if mag < 1.9 else 16)
        show_en_main = bool(en) and mag <= 1.75
        box = attempt(fs_main, show_en_main, (1.0, 1.35, 1.75, 2.2, 2.7, 3.3, 4.0, 5.0))
        if box is None and mag <= 2.0:
            # Dense patch fallback: smaller single-line Chinese label.
            box = attempt(15, False, (1.0, 1.35, 1.75, 2.2, 2.7, 3.3, 4.0, 5.0))
        return box

    sorted_visible = sorted(visible, key=lambda item: item[0][5])
    for item in sorted_visible:
        if item[0][1] and item[0][5] <= 1.75:
            draw_star_label(item)
    for item in sorted_visible:
        if item[0][1] and item[0][5] > 1.75:
            draw_star_label(item)

    # Short codes for deep-sky landmarks; names are spelled out in the legend below.
    dso_dirs = [(1, 0), (-1, 0), (0, -1), (0, 1),
                (0.7, -0.7), (-0.7, -0.7), (0.7, 0.7), (-0.7, 0.7)]
    for obj, alt_d, az_d, dx, dy in sorted(visible_dso, key=lambda t: -t[1]):
        code = obj[0]
        fs = 11
        w = len(code) * fs * 0.68 + 5
        h = fs + 3
        placed = False
        for scale in (1.0, 1.65, 2.4):
            for ux, uy in dso_dirs:
                tx = dx + ux * (11 + w / 2) * scale
                ty = dy + uy * (11 + h / 2) * scale
                box = (tx - w / 2, ty - h / 2, tx + w / 2, ty + h / 2)
                if any(math.hypot(bx - cx, by - cy) > R - 4
                       for bx in (box[0], box[2]) for by in (box[1], box[3])):
                    continue
                if any(LabelPlacer._overlap(box, other) for other in placer.boxes):
                    continue
                if any(LabelPlacer._overlap(box, d, 1.0) for d in dot_boxes):
                    continue
                if any(LabelPlacer._overlap(box, d, 0.0) for d in dso_icon_boxes):
                    continue
                placer.boxes.append(box)
                if scale > 1.3:
                    nx = min(max(dx, box[0]), box[2])
                    ny = min(max(dy, box[1]), box[3])
                    add(f'<line x1="{dx:.1f}" y1="{dy:.1f}" x2="{nx:.1f}" y2="{ny:.1f}" '
                        f'stroke="{theme["deep_sky"]}" stroke-opacity="0.35" stroke-width="0.8"/>')
                add(_text(tx, ty + fs * 0.35, code, fs, theme["deep_sky"],
                          anchor="middle", spacing=0.4, opacity=0.95))
                placed = True
                break
            if placed:
                break

    add('</g>')

    # Cardinal directions (outside disc)
    for az, cn, en in [(0, "北", "N"), (90, "东", "E"), (180, "南", "S"), (270, "西", "W")]:
        a = math.radians(az)
        tx = cx - (R + 36) * math.sin(a)
        ty = cy - (R + 36) * math.cos(a)
        add(_text(tx, ty + 4, cn, 28, theme["label"], family="serif", weight="600", spacing=1))
        add(_text(tx, ty + 24, en, 13, theme["muted"], anchor="middle", spacing=2, opacity=0.85))

    # Highlights: average altitude of visible stars per constellation
    highlights = []
    for cn, en, chains in CONSTELLATIONS:
        keys = []
        for chain in chains:
            for k in chain:
                if k not in keys:
                    keys.append(k)
        alts, azs = [], []
        for k in keys:
            s = STAR_BY_KEY[k]
            alt, az = alt_az_star(s)
            if alt >= 12:
                alts.append(alt)
                azs.append(az)
        if len(alts) >= 2:
            mean_alt = sum(alts) / len(alts)
            sa = sum(math.sin(math.radians(a)) for a in azs)
            ca = sum(math.cos(math.radians(a)) for a in azs)
            mean_az = math.degrees(math.atan2(sa, ca)) % 360
            highlights.append((mean_alt, cn, en, mean_az))
    highlights.sort(reverse=True)
    highlights = highlights[:6]

    # Lower panel — every visible deep-sky code is spelled out in a compact key.
    legend_lines = deep_sky_legend_lines(sorted(visible_dso, key=lambda t: -t[1]))
    if legend_lines:
        multi = len(legend_lines) > 1
        legend_top = 1114 if multi else 1120
        for i, legend_line in enumerate(legend_lines):
            add(_text(95, legend_top + i * 15, legend_line, 11.5, theme["deep_sky"],
                      anchor="start", spacing=0.3, opacity=0.92))
        line_y = 1146 if multi else 1138
    else:
        line_y = 1138
    title_y = line_y + 31
    add(f'<line x1="95" y1="{line_y}" x2="{W-95}" y2="{line_y}" stroke="{theme["accent"]}" stroke-opacity="0.35" stroke-width="1"/>')
    add(_text(95, title_y, "今晚看什么", 25, theme["text"], family="serif", weight="600", anchor="start", spacing=2))
    add(_text(95 + 168, title_y, "TONIGHT'S HIGHLIGHTS", 14, theme["muted"], anchor="start", spacing=3, opacity=0.85))

    moon_where = "月亮在地平线上" if moon_alt > 0 else "月亮在地平线下"
    moon_text = f"月相 Moon · {moon_cn} {int(round(moon_illum * 100))}% · {moon_where}"
    add(_text(W - 95, title_y - 1, moon_text, 15.5, theme["muted"], anchor="end", spacing=0.8, opacity=0.95))
    dark = dark_window(dt, lat, args.lon, args.tz)
    add(_text(W - 95, title_y + 21, dark_window_summary(dark), 13, theme["muted"],
              anchor="end", spacing=0.3, opacity=0.82))

    if highlights:
        col_x = [95, 388, 681]
        row_step = 70 if len(legend_lines) > 1 else 78
        row_y = [title_y + 72, title_y + 72 + row_step]
        for i, (mean_alt, cn, en, mean_az) in enumerate(highlights):
            col = i % 3
            row = i // 3
            x = col_x[col]
            y = row_y[row]
            dc, de = direction_name(mean_az)
            add(f'<rect x="{x}" y="{y-32}" width="274" height="62" rx="7" fill="{theme["card"]}" fill-opacity="{0.62 if args.theme == "dark" else 0.72}" stroke="{theme["card_stroke"]}" stroke-opacity="0.4" stroke-width="1"/>')
            add(_text(x + 16, y - 6, f"{cn} {en}", 21, theme["text"], family="serif", anchor="start", weight="600"))
            add(_text(x + 16, y + 20, f"{dc} {de} · 高度 Alt {mean_alt:.0f}°", 14, theme["muted"], anchor="start"))
    else:
        add(_text(cx, 1250, "今晚地平线上没有足够的亮星座——换个时间或地点看看吧。", 18, theme["muted"], anchor="middle"))

    planet_windows = planet_dark_windows(dt, lat, args.lon, args.tz, dark)
    planet_line = planet_dark_summary(planet_windows, dark)
    if planet_line:
        add(_text(cx, 1368, planet_line, 12.5, theme["planet"], anchor="middle",
                  spacing=0.4, opacity=0.92))

    # Footer
    add(f'<line x1="95" y1="1384" x2="{W-95}" y2="1384" stroke="{theme["accent"]}" stroke-opacity="0.28" stroke-width="1"/>')
    lst_text = f"{int(lst):02d}h {int((lst % 1) * 60):02d}m"
    foot1 = f"{format_latitude(lat)}  ·  {format_longitude(args.lon)}  ·  本地恒星时 LST {lst_text}  ·  星位为近似值"
    add(_text(cx, 1416, foot1, 15, theme["muted"], anchor="middle", spacing=1, opacity=0.9))
    add(_text(cx, 1444, "Starleaf · Elingwen's Trove  ·  Approximate positions (≈1°), for beginner stargazing & teaching — not for navigation",
              12, theme["muted"], anchor="middle", spacing=0.5, opacity=0.7))

    add('</svg>')
    return "\n".join(out), highlights, (moon_cn, moon_en, moon_illum)


def main():
    today = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d")
    p = argparse.ArgumentParser(description="Starleaf · 星笺 — 生成可打印的今晚星空单页（A4 SVG）")
    p.add_argument("--version", action="version", version=f"Starleaf {__version__}")
    p.add_argument("--city", choices=sorted(CITY_PRESETS), default=None,
                   help=f"城市预设（默认 {DEFAULT_CITY}；--list-cities 查看全部）")
    p.add_argument("--list-cities", action="store_true", help="列出所有城市预设后退出")
    p.add_argument("--date", default=today, help="日期 YYYY-MM-DD（默认今天）")
    p.add_argument("--time", default="21:00", help="当地时间 HH:MM（默认 21:00）")
    p.add_argument("--lat", type=float, default=None, help="覆盖城市预设纬度")
    p.add_argument("--lon", type=float, default=None, help="覆盖城市预设经度")
    p.add_argument("--tz", type=float, default=None, help="覆盖城市预设时区（小时，自动处理夏令时）")
    p.add_argument("--place", default=None, help="覆盖城市预设的地点文字")
    p.add_argument("--title", default="今晚的星空", help="标题（默认 今晚的星空）")
    p.add_argument("--theme", choices=["dark", "print"], default="dark", help="主题：dark / print")
    p.add_argument("--out", default="starleaf.svg", help="输出 SVG 路径")
    p.add_argument("--table", action="store_true", help="在终端打印可见亮星表，便于核对")
    args = p.parse_args()

    if args.list_cities:
        print("Available city presets:")
        for key in sorted(CITY_PRESETS):
            c = CITY_PRESETS[key]
            dst = " + DST" if key in CITY_DST else ""
            print(f"  {key:<12} {c['place']}  ({c['lat']:.2f}, {c['lon']:.2f}, {format_utc_offset(c['tz'])}{dst})")
        return
    args = resolve_city_defaults(args)

    svg, highlights, moon = make_svg(args)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(svg)

    print(f"Starleaf -> {args.out}  ({len(svg):,} chars, theme={args.theme})")
    dt = datetime.strptime(f"{args.date} {args.time}", "%Y-%m-%d %H:%M")
    lst, utc = lst_hours(dt, args.lon, args.tz)
    moon_ra, moon_dec = moon_equatorial(utc)
    moon_alt, moon_az = alt_az(moon_ra, moon_dec, args.lat, lst)
    if moon_alt > 0:
        dc, de = direction_name(moon_az)
        moon_where = f"above horizon, alt {moon_alt:.0f}° {dc}/{de}"
    else:
        moon_where = f"below horizon (alt {moon_alt:.0f}°)"
    print(f"Moon: {moon[0]} {moon[1]} · {int(round(moon[2] * 100))}% illuminated · {moon_where}")
    win = dark_window(dt, args.lat, args.lon, args.tz)
    if win["status"] == "dark":
        print(f"Dark window (Sun below -18°): {win['dusk']:%H:%M} -> {win['dawn']:%H:%M} next day"
              f" · {format_duration(win['minutes'])}")
    elif win["status"] == "twilight":
        print("Dark window (Sun below -18°): none — white night / no astronomical darkness")
    elif win["status"] == "polar-day":
        print("Dark window (Sun below -18°): none — midnight sun")
    else:
        print("Dark window (Sun below -18°): all day — polar night")

    planets = visible_planets(dt, args.lat, args.lon, args.tz, 0.0)
    if planets:
        print("Planets above horizon:")
        for pkey, pcn, pen, pra, pdec, palt, paz in planets:
            dc, de = direction_name(paz)
            print(f"  {pcn} {pen}: {dc}/{de} ({paz:.0f}°), alt {palt:.0f}°")
    else:
        print("Planets above horizon: none")

    planet_windows = planet_dark_windows(dt, args.lat, args.lon, args.tz, win)
    if win["status"] == "dark":
        if planet_windows:
            print(f"Planets during the dark window ({win['dusk']:%H:%M} -> {win['dawn']:%H:%M}):")
            for e in planet_windows:
                if e["whole_night"]:
                    when = f"all night ({e['start']:%H:%M} -> {e['end']:%H:%M})"
                else:
                    when = f"{e['start']:%H:%M} -> {e['end']:%H:%M}"
                print(f"  {e['cn']} {e['en']}: {when}")
        else:
            print("Planets during the dark window: none above the horizon")

    if highlights:
        print("Tonight's highlights:")
        for mean_alt, cn, en, mean_az in highlights:
            dc, de = direction_name(mean_az)
            print(f"  {cn} {en}: {dc}/{de}, avg alt {mean_alt:.0f}°")

    dsos = visible_deep_sky(args.lat, lst, 10.0)
    if dsos:
        print("Deep-sky landmarks (above 10°):")
        for obj, alt, az in dsos:
            code, cn, en, kind, _, _, _ = obj
            dc, de = direction_name(az)
            print(f"  {code} {cn} {en}: {dc}/{de}, alt {alt:.0f}°")

    if args.table:
        print(f"\nLST = {lst:.3f} h; UTC = {utc:%Y-%m-%d %H:%M}")
        vis = []
        for s in STARS:
            alt, az = alt_az(s[3], s[4], args.lat, lst)
            if alt > 0:
                vis.append((alt, az, s[5], s[1] or s[2]))
        for alt, az, mag, nm in sorted(vis, key=lambda t: -t[0]):
            print(f"alt {alt:5.1f}  az {az:6.1f}  mag {mag:5.2f}  {nm}")


if __name__ == "__main__":
    main()