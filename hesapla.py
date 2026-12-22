import json
import math
import string
import streamlit as st
import streamlit.components.v1 as components
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import plotly.graph_objects as go

st.set_page_config(
    page_title="Endüstriyel Ambalaj & Sandık Hesaplama",
    page_icon="📦",
    layout="wide"
)

st.title("📦 Endüstriyel Ambalaj & Sandık Hesaplama Modülü")
st.write("Ürün seçimi, iç/dış ölçü tercihi, 2B teknik çizim ve 3B parametrik görünüm.")

if 'sepet' not in st.session_state:
    st.session_state.sepet = [{
        'urun_tipi': "Ahşap Destekli Kontrplak Sandık (KONTRPLAK_SANDIK)",
        'olcu_tipi': "İç Ölçü",
        'en': 233.0,
        'boy': 412.0,
        'yukseklik': 240.0,
        'palet_tipi': "Trans Palet (Tam Kapalı)",
        'kusak_tipi': "Palete kadar Standart Kuşak",
        'giris_yonu': "Boy",
        'kontra_kalinlik': 0.6,
        'doluluk_orani': 60.0,
        'en_destek_sayisi': 0,
        'boy_destek_sayisi': 0,
        'ust_destek_sayisi': 0,
        'manuel_ayak_sayisi': 0,
        'manuel_takoz_sayisi': 0,
        'manuel_kalinlik_acik': False,
        'palet_tahta_kal': 2.6,
        'karkas_kal': 2.1,
        'adet': 1
    }]

st.subheader("1️⃣ Ürün Seçimi ve Ölçü Kalemleri")

urun_listesi = [
    "Ahşap Destekli Kontrplak Sandık (KONTRPLAK_SANDIK)",
    "Tam Ahşap İhracat Sandığı (İHRACAT_SANDIĞI_İSPM15)",
    "Kafes Ahşap Sandık (KAFES_AHŞAP_SANDIK)",
    "Metal Çerçeveli Kontrplak Sandık (Y_PACK)",
    "Palet (Sadece Palet)"
]

palet_tipleri = [
    "Trans Palet (Tam Kapalı)",
    "Trans Palet (%50 Açık)",
    "5x10 Kadraj Palet (Tam Kapalı)",
    "5x10 Kadraj Palet (%50 Açık)",
    "10x10 Kadraj Palet (Tam Kapalı)",
    "10x10 Kadraj Palet (%50 Açık)"
]

kusak_tipleri = [
    "Palete kadar Standart Kuşak",
    "Takoza kadar uzatılmış kuşak"
]


def yari_acik_standart_disi_mi(urun_tipi, palet_tipi):
    if (("KONTRPLAK_SANDIK" in urun_tipi) or ("İHRACAT_SANDIĞI" in urun_tipi)) and ("%50 Açık" in palet_tipi):
        return True
    return False


def excel_round(val, digits=0):
    p = 10 ** digits
    return math.floor(val * p + 0.5) / p


def excel_palet_a9(boy):
    for limit, val in [(69, 2), (171, 3), (209, 4), (461, 5), (661, 6), (761, 7), (861, 8), (961, 9), (1061, 10)]:
        if boy < limit:
            return val
    return 10


def excel_palet_c9(en):
    for limit, val in [(69, 2), (191, 3), (299, 4), (455, 5)]:
        if en < limit:
            return val
    return 5


def excel_palet_e9(en):
    for limit, val in [(135, 5), (195, 7), (255, 11), (355, 17), (455, 21)]:
        if en < limit:
            return val
    return 21


def excel_katlanir_179(val):
    if val < 179:
        return 2
    if val < 249:
        return 3
    if val < 400:
        return 4
    return 4


def excel_palet_hesapla(en, boy, palet_tipi, giris_yonu, palet_tahta_kal=2.6,
                        manuel_ayak_sayisi=0, manuel_takoz_sayisi=0):
    a9 = excel_palet_a9(boy)
    c9 = excel_palet_c9(en)
    e9 = excel_palet_e9(en)
    pt_kal = float(palet_tahta_kal)

    aktif_ayak = int(manuel_ayak_sayisi) if int(manuel_ayak_sayisi) > 0 else c9
    aktif_takoz_standart = a9 * aktif_ayak
    aktif_takoz = int(manuel_takoz_sayisi) if int(manuel_takoz_sayisi) > 0 else aktif_takoz_standart

    if palet_tipi == "Trans Palet (%50 Açık)":
        v8 = 2
    elif palet_tipi == "Trans Palet (Tam Kapalı)":
        v8 = 3
    elif palet_tipi == "5x10 Kadraj Palet (%50 Açık)":
        v8 = 4
    elif palet_tipi == "5x10 Kadraj Palet (Tam Kapalı)":
        v8 = 5
    elif palet_tipi == "10x10 Kadraj Palet (%50 Açık)":
        v8 = 6
    else:
        v8 = 7

    if v8 in (2, 3):
        ust_adet = float(e9) if v8 == 2 else (en / 10.0)
        ust_m3 = (boy * 10.0 * pt_kal * ust_adet) / 1_000_000.0
        ara_m3 = (en * 10.0 * pt_kal * a9) / 1_000_000.0
        alt_m3 = (boy * 10.0 * pt_kal * aktif_ayak) / 1_000_000.0
        takoz_m3 = (10.0 * 10.0 * 10.0 * aktif_takoz) / 1_000_000.0
        toplam_m3 = ust_m3 + ara_m3 + alt_m3 + takoz_m3
        palet_yuk_cm = 15.2
        return {
            "palet_m3": toplam_m3,
            "palet_yuk_cm": palet_yuk_cm,
            "boy_sirasi": aktif_ayak,
            "hat_sayisi": a9,
            "takoz_adedi": int(aktif_takoz),
            "ust_tahta_adet": math.ceil(ust_adet),
            "palet_aciklama": f"{palet_tipi} (Giriş: {giris_yonu})"
        }
    else:
        ae3 = 5.0 if v8 in (4, 5) else 10.0
        ust_adet = (en / 10.0 / 2.0) if v8 in (4, 6) else (en / 10.0)
        ust_m3 = (boy * 10.0 * pt_kal * ust_adet) / 1_000_000.0
        ayak_m3 = (en * ae3 * 10.0 * a9) / 1_000_000.0
        toplam_m3 = ust_m3 + ayak_m3
        palet_yuk_cm = 12.6
        return {
            "palet_m3": toplam_m3,
            "palet_yuk_cm": palet_yuk_cm,
            "boy_sirasi": aktif_ayak,
            "hat_sayisi": a9,
            "takoz_adedi": 0,
            "ust_tahta_adet": math.ceil(ust_adet),
            "palet_aciklama": f"{palet_tipi} (Alt Kızaksız - Giriş: {giris_yonu})"
        }


def malzeme_hesapla(giris_en, giris_boy, giris_yuk, adet, urun_tipi, olcu_tipi, palet_tipi, giris_yonu,
                    kontra_kalinlik=0.6, doluluk_orani=60.0,
                    en_destek_sayisi=0, boy_destek_sayisi=0, ust_destek_sayisi=0,
                    manuel_ayak_sayisi=0, manuel_takoz_sayisi=0,
                    palet_tahta_kal=2.6, karkas_kal=2.1):
    if olcu_tipi == "Dış Ölçü":
        en = max(giris_en - 5.0, 10.0)
        boy = max(giris_boy - 5.0, 10.0)
        yukseklik = max(giris_yuk - 10.0, 10.0)
    else:
        en, boy, yukseklik = giris_en, giris_boy, giris_yuk

    c3, d3, e3, f3 = en, boy, yukseklik, kontra_kalinlik
    kk = float(karkas_kal)

    palet_res = excel_palet_hesapla(
        c3, d3, palet_tipi, giris_yonu,
        palet_tahta_kal=palet_tahta_kal,
        manuel_ayak_sayisi=manuel_ayak_sayisi,
        manuel_takoz_sayisi=manuel_takoz_sayisi
    )
    palet_m3 = palet_res["palet_m3"]
    palet_yuk_cm = palet_res["palet_yuk_cm"]

    boy_m, en_m, yuk_m = d3 / 100.0, c3 / 100.0, e3 / 100.0
    alan_m2 = 2.0 * (boy_m * yuk_m) + 2.0 * (en_m * yuk_m) + (boy_m * en_m)

    n_en_dest = max(int(en_destek_sayisi), 0)
    n_boy_dest = max(int(boy_destek_sayisi), 0)
    n_ust_dest = max(int(ust_destek_sayisi), 0)

    if "KONTRPLAK_SANDIK" in urun_tipi:
        tekil_ply_dm3_raw = round(alan_m2 * 10000.0 * f3 / 1000.0)
        kontra_m3 = tekil_ply_dm3_raw / 1000.0

        fl3 = (d3 * 10.0 * kk * (excel_katlanir_179(e3) * 2)) / 1_000_000.0
        fq3 = (e3 * 10.0 * kk * (excel_palet_a9(d3) * 2)) / 1_000_000.0
        fv3 = (c3 * 10.0 * kk * (excel_katlanir_179(e3) * 2)) / 1_000_000.0
        ga3 = (e3 * 10.0 * kk * (excel_katlanir_179(c3) * 2)) / 1_000_000.0
        gf3 = (d3 * 10.0 * kk * excel_katlanir_179(c3)) / 1_000_000.0
        gk3 = (c3 * 10.0 * kk * excel_palet_a9(d3)) / 1_000_000.0

        ek_en_m3 = (e3 * 10.0 * kk * (n_en_dest * 2)) / 1_000_000.0
        ek_boy_m3 = (e3 * 10.0 * kk * (n_boy_dest * 2)) / 1_000_000.0
        ek_ust_m3 = (d3 * 10.0 * kk * n_ust_dest) / 1_000_000.0

        karkas_m3 = fl3 + fq3 + fv3 + ga3 + gf3 + gk3 + ek_en_m3 + ek_boy_m3 + ek_ust_m3

        ahsap_m3 = palet_m3 + karkas_m3
        sac_kg = 0.0

    elif "İHRACAT_SANDIĞI" in urun_tipi:
        j4 = 2 if d3 < 99 else (3 if d3 < 199 else (4 if d3 < 399 else 5))
        k4 = 2 if c3 < 99 else (3 if c3 < 199 else (4 if c3 < 399 else 5))

        x4 = d3 + 4.0 * kk
        aa4 = (e3 + 4.0 * kk) / 10.0
        ac4 = (x4 * 10.0 * kk * (aa4 * 2.0)) / 1_000_000.0

        ad4 = (e3 + 4.0 * kk + 10.0) - 10.0
        ai4 = (ad4 * 10.0 * kk * (j4 * 2.0)) / 1_000_000.0
        aj4 = ac4 + ai4

        ak4 = c3
        ap4 = (ak4 * 10.0 * kk * (aa4 * 2.0)) / 1_000_000.0
        av4 = (ad4 * 10.0 * kk * (k4 * 2.0)) / 1_000_000.0
        aw4 = ap4 + av4

        ax4 = d3 + 2.0 * kk
        ba4 = (ak4 + 2.0 * kk) / 10.0
        bb4 = (ax4 * 10.0 * kk * ba4) / 1_000_000.0

        bc4 = c3 + 4.0 * kk
        bg4 = (bc4 * 10.0 * kk * j4) / 1_000_000.0
        bh4 = bb4 + bg4

        ek_en_m3 = (ad4 * 10.0 * kk * (n_en_dest * 2)) / 1_000_000.0
        ek_boy_m3 = (ad4 * 10.0 * kk * (n_boy_dest * 2)) / 1_000_000.0
        ek_ust_m3 = (ax4 * 10.0 * kk * n_ust_dest) / 1_000_000.0

        karkas_m3 = aj4 + aw4 + bh4 + ek_en_m3 + ek_boy_m3 + ek_ust_m3
        ahsap_m3 = karkas_m3 + palet_m3
        kontra_m3 = 0.0
        sac_kg = 0.0

    elif "KAFES_AHŞAP_SANDIK" in urun_tipi:
        q1 = doluluk_orani
        q2 = 20.0 if q1 == 10 else q1

        j4 = 0 if q1 == 0 else (2 if d3 < 129 else (3 if d3 < 200 else (4 if d3 < 399 else 4)))
        k4 = e3 / 10.0
        l4 = excel_round(q1 * k4 / 100.0, 0)
        m4 = 0 if q1 == 0 else (2 if c3 < 109 else (3 if c3 < 200 else (4 if c3 < 399 else 4)))
        p4 = c3 / 10.0
        q4 = q2 * p4 / 100.0 + 1.0

        r4 = (e3 + 2.0 * kk + palet_yuk_cm) - 1.0
        v4 = (r4 * 10.0 * kk * (j4 * 2.0)) / 1_000_000.0

        w4 = d3 + 2.0 * kk
        z4 = l4 * 2.0
        aa4 = (w4 * 10.0 * kk * z4) / 1_000_000.0

        af4 = (r4 * 10.0 * kk * (m4 * 2.0)) / 1_000_000.0

        ag4 = c3 + 2.0 * kk
        ak4 = (ag4 * 10.0 * kk * z4) / 1_000_000.0

        ap4 = (ag4 * 10.0 * kk * j4) / 1_000_000.0
        au4 = (w4 * 10.0 * kk * q4) / 1_000_000.0

        ek_en_m3 = (r4 * 10.0 * kk * (n_en_dest * 2)) / 1_000_000.0
        ek_boy_m3 = (r4 * 10.0 * kk * (n_boy_dest * 2)) / 1_000_000.0
        ek_ust_m3 = (w4 * 10.0 * kk * n_ust_dest) / 1_000_000.0

        karkas_m3 = v4 + aa4 + af4 + ak4 + ap4 + au4 + ek_en_m3 + ek_boy_m3 + ek_ust_m3
        ahsap_m3 = karkas_m3 + palet_m3
        kontra_m3 = 0.0
        sac_kg = 0.0

    elif "Y_PACK" in urun_tipi:
        kontra_m3 = (
            ((c3 + 1.1) * (d3 + 1.1) * (f3 / 10.0) * 2.0)
            + ((c3 * e3) * (f3 / 10.0) * 2.0)
            + ((d3 * e3) * (f3 / 10.0) * 2.0)
        ) / 100_000.0

        karkas_m3 = 0.0
        ahsap_m3 = palet_m3

        aj3 = c3 + c3 + d3 + d3 + (f3 * 8.0) + 4.0 + 2.0
        ak3 = (aj3 * 0.209 * 2.0) / 100.0
        am3 = e3 * 4.0
        an3 = (am3 * 0.179) / 100.0
        ap3 = (aj3 / 50.0) * 2.0
        aq3 = ap3 * 0.003
        sac_kg = ak3 + an3 + aq3

    else:
        kontra_m3 = 0.0
        karkas_m3 = 0.0
        ahsap_m3 = palet_m3
        sac_kg = 0.0

    tekil_ahsap_dm3 = round(ahsap_m3 * 1000.0)
    tekil_ply_dm3 = round(kontra_m3 * 1000.0)
    tekil_ply_m2 = (tekil_ply_dm3 * 1000.0 / f3) / 10000.0 if (tekil_ply_dm3 > 0 and f3 > 0) else 0.0

    return {
        "en": en,
        "boy": boy,
        "yukseklik": yukseklik,
        "boy_sirasi": palet_res["boy_sirasi"],
        "hat_sayisi": palet_res["hat_sayisi"],
        "takoz_adedi": palet_res["takoz_adedi"],
        "ust_tahta_adet": palet_res["ust_tahta_adet"],
        "ara_tahta_adet": palet_res["hat_sayisi"],
        "palet_toplam_dm3": palet_m3 * 1000.0,
        "karkas_toplam_dm3": karkas_m3 * 1000.0,
        "kalem_ahsap_dm3": tekil_ahsap_dm3 * adet,
        "kalem_ply_dm3": tekil_ply_dm3 * adet,
        "kalem_ply_m2": tekil_ply_m2 * adet,
        "kalem_sac_kg": sac_kg * adet,
        "palet_yuk_cm": palet_yuk_cm,
        "palet_aciklama": palet_res["palet_aciklama"],
    }


def ciz_2b_teknik(en, boy, yuk, palet_kalinlik, urun_tipi, olcu_tipi):
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.0))
    fig.patch.set_facecolor("#ffffff")

    ax_top = axes[0]
    ax_top.add_patch(Rectangle((0, 0), en, boy, fill=False, edgecolor="#1f2937", linewidth=2))
    ax_top.set_xlim(-10, en + 15)
    ax_top.set_ylim(-10, boy + 15)
    ax_top.set_aspect("equal")
    ax_top.set_title(f"ÜST GÖRÜNÜŞ [{olcu_tipi}] ({en:.1f} x {boy:.1f} cm)", fontsize=10, fontweight="bold")
    ax_top.grid(True, linestyle=":", alpha=0.5)

    ax_front = axes[1]
    toplam_yuk = yuk if "Palet (Sadece Palet)" in urun_tipi else (palet_kalinlik + yuk)
    ax_front.add_patch(
        Rectangle((0, 0), en, palet_kalinlik, facecolor="#fde68a", edgecolor="#92400e", linewidth=1.5)
    )
    if "Palet (Sadece Palet)" not in urun_tipi:
        ax_front.add_patch(
            Rectangle((0, palet_kalinlik), en, yuk, fill=False, edgecolor="#1f2937", linewidth=2)
        )
    ax_front.set_xlim(-10, en + 15)
    ax_front.set_ylim(-10, toplam_yuk + 15)
    ax_front.set_aspect("equal")
    ax_front.set_title(f"ÖN GÖRÜNÜŞ [{olcu_tipi}] ({en:.1f} x {toplam_yuk:.1f} cm)", fontsize=10, fontweight="bold")
    ax_front.grid(True, linestyle=":", alpha=0.5)

    ax_side = axes[2]
    ax_side.add_patch(
        Rectangle((0, 0), boy, palet_kalinlik, facecolor="#fde68a", edgecolor="#92400e", linewidth=1.5)
    )
    if "Palet (Sadece Palet)" not in urun_tipi:
        ax_side.add_patch(
            Rectangle((0, palet_kalinlik), boy, yuk, fill=False, edgecolor="#1f2937", linewidth=2)
        )
    ax_side.set_xlim(-10, boy + 15)
    ax_side.set_ylim(-10, toplam_yuk + 15)
    ax_side.set_aspect("equal")
    ax_side.set_title(f"YAN GÖRÜNÜŞ [{olcu_tipi}] ({boy:.1f} x {toplam_yuk:.1f} cm)", fontsize=10, fontweight="bold")
    ax_side.grid(True, linestyle=":", alpha=0.5)

    plt.tight_layout()
    return fig


def kutu_ekle(parca_geometri, parca_no, ad, renk, opaklik, x0, y0, z0, dx, dy, dz):
    parca_no = str(parca_no)
    if parca_no not in parca_geometri:
        parca_geometri[parca_no] = {
            "ad": ad,
            "renk": renk,
            "opaklik": float(opaklik),
            "vx": [], "vy": [], "vz": [],
            "ii": [], "jj": [], "kk": [],
            "kx": [], "ky": [], "kz": []
        }
    g = parca_geometri[parca_no]
    base = len(g["vx"])

    pts = [
        (x0, y0, z0),
        (x0 + dx, y0, z0),
        (x0 + dx, y0 + dy, z0),
        (x0, y0 + dy, z0),
        (x0, y0, z0 + dz),
        (x0 + dx, y0, z0 + dz),
        (x0 + dx, y0 + dy, z0 + dz),
        (x0, y0 + dy, z0 + dz),
    ]
    for px, py, pz in pts:
        g["vx"].append(px)
        g["vy"].append(py)
        g["vz"].append(pz)

    tris = [
        (7, 3, 0), (0, 7, 4),
        (0, 4, 1), (1, 4, 5),
        (0, 1, 2), (2, 3, 0),
        (4, 5, 6), (6, 7, 4),
        (6, 5, 2), (2, 5, 1),
        (4, 0, 3), (3, 7, 4),
        (3, 2, 6), (6, 7, 3),
        (2, 1, 5), (5, 6, 2),
    ]
    for a, b, c in tris:
        g["ii"].append(base + a)
        g["jj"].append(base + b)
        g["kk"].append(base + c)

    edges = [
        (0, 1), (1, 2), (2, 3), (3, 0),
        (4, 5), (5, 6), (6, 7), (7, 4),
        (0, 4), (1, 5), (2, 6), (3, 7),
    ]
    for a, b in edges:
        xa, ya, za = pts[a]
        xb, yb, zb = pts[b]
        g["kx"].extend([xa, xb, None])
        g["ky"].extend([ya, yb, None])
        g["kz"].extend([za, zb, None])


def ara_tahta_kose_harfleri(ara_tahta_kutulari):
    harfler = list(string.ascii_uppercase)
    hx, hy, hz, h_metin, h_hover = [], [], [], [], []
    nokta_haritasi = {}
    idx = 0

    for t_idx, (x0, y0, z0, dx, dy, dz) in enumerate(ara_tahta_kutulari, start=1):
        z_ust = z0 + dz
        ust_koseler = [
            ("Üst-Sol-Alt", x0, y0),
            ("Üst-Sağ-Alt", x0 + dx, y0),
            ("Üst-Sağ-Üst", x0 + dx, y0 + dy),
            ("Üst-Sol-Üst", x0, y0 + dy),
        ]
        for k_ad, kx, ky in ust_koseler:
            etiket = harfler[idx % len(harfler)] + (str(idx // len(harfler) + 1) if idx >= len(harfler) else "")
            idx += 1
            nokta_haritasi[etiket] = (kx, ky, z_ust)
            hx.append(kx)
            hy.append(ky)
            hz.append(z_ust)
            h_metin.append(etiket)
            h_hover.append(f"<b>3. Ara Tahta #{t_idx} ({k_ad}) — Nokta {etiket}</b><br>({kx:.1f}, {ky:.1f}, {z_ust:.1f}) cm<extra></extra>")

    if not hx:
        return [], nokta_haritasi

    trace = go.Scatter3d(
        x=hx, y=hy, z=hz,
        mode="markers+text",
        marker=dict(size=6, color="#2563eb", symbol="circle"),
        text=h_metin,
        textposition="top center",
        textfont=dict(size=12, color="#1d4ed8"),
        hovertemplate=h_hover,
        name="3 - Ara Tahta Üst Köşeleri",
        showlegend=False
    )
    return [trace], nokta_haritasi


def dis_zarf_cizgileri(x0, y0, z0, dx, dy, dz):
    kx = [x0, x0 + dx, x0 + dx, x0, x0, None,
          x0, x0 + dx, x0 + dx, x0, x0, None,
          x0, x0, None, x0 + dx, x0 + dx, None,
          x0 + dx, x0 + dx, None, x0, x0]
    ky = [y0, y0, y0 + dy, y0 + dy, y0, None,
          y0, y0, y0 + dy, y0 + dy, y0, None,
          y0, y0, None, y0, y0, None,
          y0 + dy, y0 + dy, None, y0 + dy, y0 + dy]
    kz = [z0, z0, z0, z0, z0, None,
          z0 + dz, z0 + dz, z0 + dz, z0 + dz, z0 + dz, None,
          z0, z0 + dz, None, z0, z0 + dz, None,
          z0, z0 + dz, None, z0, z0 + dz]
    return [
        go.Scatter3d(
            x=kx, y=ky, z=kz,
            mode="lines",
            line=dict(color="#dc2626", width=3.0, dash="dash"),
            showlegend=False,
            hoverinfo="skip"
        )
    ]


def olcu_oku_izleri(dis_en, dis_boy, en_ust_z, dis_yuk_etiket, ofset):
    z_ok_x = dis_en + ofset
    z_ok_y = dis_boy + ofset * 0.25
    en_ok_y = -ofset
    boy_ok_x = -ofset

    uzatma_x = [0.0, 0.0, None, dis_en, dis_en, None, 0.0, boy_ok_x, None, dis_en, dis_en, None, dis_en, z_ok_x, None, dis_en, z_ok_x, None]
    uzatma_y = [0.0, en_ok_y, None, 0.0, en_ok_y, None, 0.0, 0.0, None, dis_boy, dis_boy, None, 0.0, z_ok_y, None, 0.0, z_ok_y, None]
    uzatma_z = [0.0, 0.0, None, 0.0, 0.0, None, 0.0, 0.0, None, 0.0, 0.0, None, 0.0, 0.0, None, en_ust_z, en_ust_z, None]

    cizgi_x = [0.0, dis_en, None, boy_ok_x, boy_ok_x, None, z_ok_x, z_ok_x, None]
    cizgi_y = [en_ok_y, en_ok_y, None, 0.0, dis_boy, None, z_ok_y, z_ok_y, None]
    cizgi_z = [0.0, 0.0, None, 0.0, 0.0, None, 0.0, en_ust_z, None]

    return [
        go.Scatter3d(x=uzatma_x, y=uzatma_y, z=uzatma_z, mode="lines", line=dict(color="#dc2626", width=1.4, dash="dot"), showlegend=False, hoverinfo="skip"),
        go.Scatter3d(x=cizgi_x, y=cizgi_y, z=cizgi_z, mode="lines", line=dict(color="#b91c1c", width=3.0), showlegend=False, hoverinfo="skip"),
        go.Scatter3d(
            x=[dis_en * 0.5, boy_ok_x - ofset * 0.45, z_ok_x + ofset * 0.45],
            y=[en_ok_y - ofset * 0.45, dis_boy * 0.5, z_ok_y],
            z=[0.0, 0.0, en_ust_z * 0.5],
            mode="text",
            text=[
                f"◄── Dış En Ölçü: {dis_en:.1f} cm ──►",
                f"Dış Boy Ölçü: {dis_boy:.1f} cm",
                f"Dış Yükseklik: {dis_yuk_etiket:.1f} cm"
            ],
            textfont=dict(size=11, color="#b91c1c"),
            showlegend=False,
            hoverinfo="skip"
        )
    ]


def kritik_arasi_pozisyonlar(alt_sinir, ust_sinir, parca_genisligi, destek_sayisi):
    adet = max(int(destek_sayisi), 0)
    if adet <= 0:
        return []
    baslangic = alt_sinir + parca_genisligi * 0.5
    bitis = max(ust_sinir - parca_genisligi * 0.5, baslangic)
    aralik = (bitis - baslangic) / (adet + 1)
    return [baslangic + (k + 1) * aralik - parca_genisligi * 0.5 for k in range(adet)]


def boy_destek_pozisyonlari(alt_sinir, ust_sinir, parca_genisligi, destek_sayisi,
                            ayak_y_listesi, ayak_genisligi, takoza_kadar):
    adet = max(int(destek_sayisi), 0)
    if adet <= 0:
        return [], []

    if not takoza_kadar:
        return [], kritik_arasi_pozisyonlar(alt_sinir, ust_sinir, parca_genisligi, adet)

    ayak_hizalari = [
        max(min(ya + (ayak_genisligi - parca_genisligi) * 0.5, ust_sinir), alt_sinir)
        for ya in ayak_y_listesi
    ]
    hizali_adet = min(adet, len(ayak_hizalari))
    secilen_hizalar = sorted(ayak_hizalari[:hizali_adet])
    kalan_adet = adet - hizali_adet

    fazla_pozisyonlar = []
    if kalan_adet > 0:
        tum_noktalar = sorted([alt_sinir] + secilen_hizalar + [ust_sinir])
        en_iyi_bas, en_iyi_son = tum_noktalar[0], tum_noktalar[-1]
        en_buyuk_aralik = -1.0
        for idx_n in range(len(tum_noktalar) - 1):
            aralik = tum_noktalar[idx_n + 1] - tum_noktalar[idx_n]
            if aralik > en_buyuk_aralik:
                en_buyuk_aralik = aralik
                en_iyi_bas, en_iyi_son = tum_noktalar[idx_n], tum_noktalar[idx_n + 1]

        fazla_pozisyonlar = sorted(
            kritik_arasi_pozisyonlar(en_iyi_bas, en_iyi_son, parca_genisligi, kalan_adet)
        )

    return secilen_hizalar, fazla_pozisyonlar


def en_destek_pozisyonlari(alt_sinir, ust_sinir, parca_genisligi, destek_sayisi,
                           takoz_x_listesi, takoz_genisligi, takoza_kadar):
    adet = max(int(destek_sayisi), 0)
    if adet <= 0:
        return [], []

    if not takoza_kadar:
        return [], kritik_arasi_pozisyonlar(alt_sinir, ust_sinir, parca_genisligi, adet)

    takoz_hizalari = [
        max(min(xt + (takoz_genisligi - parca_genisligi) * 0.5, ust_sinir), alt_sinir)
        for xt in takoz_x_listesi
    ]
    hizali_adet = min(adet, len(takoz_hizalari))
    secilen_hizalar = sorted(takoz_hizalari[:hizali_adet])
    kalan_adet = adet - hizali_adet

    fazla_pozisyonlar = []
    if kalan_adet > 0:
        tum_noktalar = sorted([alt_sinir] + secilen_hizalar + [ust_sinir])
        en_iyi_bas, en_iyi_son = tum_noktalar[0], tum_noktalar[-1]
        en_buyuk_aralik = -1.0
        for idx_n in range(len(tum_noktalar) - 1):
            aralik = tum_noktalar[idx_n + 1] - tum_noktalar[idx_n]
            if aralik > en_buyuk_aralik:
                en_buyuk_aralik = aralik
                en_iyi_bas, en_iyi_son = tum_noktalar[idx_n], tum_noktalar[idx_n + 1]

        fazla_pozisyonlar = sorted(
            kritik_arasi_pozisyonlar(en_iyi_bas, en_iyi_son, parca_genisligi, kalan_adet)
        )

    return secilen_hizalar, fazla_pozisyonlar


def ciz_3b_model(en, boy, yuk, giris_en, giris_boy, giris_yuk, olcu_tipi,
                 palet_tipi, giris_yonu, boy_sirasi, hat_sayisi, urun_tipi,
                 ayrik_mod=False, panel_opaklik=0.20, gorunum_kapsami="Tümü (Sandık + Palet)",
                 takoz_adedi=9, kontra_kalinlik=0.6, kusak_tipi="Palete kadar Standart Kuşak",
                 en_destek_sayisi=0, boy_destek_sayisi=0, ust_destek_sayisi=0,
                 manuel_ayak_sayisi=0, manuel_takoz_sayisi=0):
    fig3d = go.Figure()

    kadraj_mi = ("Kadraj" in palet_tipi)
    kad_kal = 5.0 if "5x10" in palet_tipi else 10.0
    palet_kal_ref = 12.6 if kadraj_mi else 15.2

    efektif_kapsam = "Sadece Palet" if "Palet (Sadece Palet)" in urun_tipi else gorunum_kapsami
    palet_ciz = efektif_kapsam in ["Tümü (Sandık + Palet)", "Sadece Palet"]
    sandik_ciz = efektif_kapsam in ["Tümü (Sandık + Palet)", "Sadece Sandık"]

    k_kal = 2.1
    t_pan = 0.0 if "KAFES" in urun_tipi else (kontra_kalinlik if ("KONTRPLAK" in urun_tipi or "Y_PACK" in urun_tipi) else 2.1)
    duvar_payi = k_kal + t_pan

    if "Palet (Sadece Palet)" in urun_tipi:
        dis_en = giris_en if olcu_tipi == "Dış Ölçü" else en
        dis_boy = (giris_boy if olcu_tipi == "Dış Ölçü" else boy) + 5.4
        dis_yuk = palet_kal_ref
        ic_en, ic_boy, ic_yuk = dis_en, dis_boy, yuk
    elif olcu_tipi == "Dış Ölçü":
        dis_en, dis_boy, dis_yuk = giris_en, giris_boy + 5.4, giris_yuk
        ic_en = max(dis_en - 2.0 * duvar_payi, 10.0)
        ic_boy = max(dis_boy - 2.0 * duvar_payi, 10.0)
        ic_yuk = max(dis_yuk - palet_kal_ref - duvar_payi, 10.0)
    else:
        ic_en, ic_boy, ic_yuk = en, boy, yuk
        dis_en = ic_en + 2.0 * duvar_payi
        dis_boy = ic_boy + 2.0 * duvar_payi + 5.4
        dis_yuk = ic_yuk + palet_kal_ref + duvar_payi

    gap1 = 8.0 if ayrik_mod else 0.0
    gap2 = 16.0 if ayrik_mod else 0.0
    gap3 = 24.0 if ayrik_mod else 0.0
    s_gap = 12.0 if ayrik_mod else 0.0

    ahsap_ton = "#c89d66"
    koyu_ahsap = "#a4743d"
    ply_renk = "#cf9f61"

    parca_geometri = {}
    ok_etiketleri = {}
    ara_tahta_kutulari = []
    dis_ofset = max(min(dis_en, dis_boy) * 0.10, 10.0)

    def ok_ekle(no, ad, px, py, pz, ox, oy, oz):
        no_str = str(no)
        if no_str not in ok_etiketleri:
            ok_etiketleri[no_str] = (ad, px, py, pz, ox, oy, oz)

    kenar_bosluk = 2.7
    ust_x0 = kenar_bosluk
    ust_y0 = kenar_bosluk
    ust_dx = max(dis_en - 2.0 * kenar_bosluk, 5.0)
    ust_dy = max(dis_boy - 2.0 * kenar_bosluk, 5.0)

    alt_kal = 2.3
    alt_en = 10.0
    ara_hat_sayisi = max(int(hat_sayisi), 1)
    y_pos_ara = [i * max((dis_boy - alt_en) / (ara_hat_sayisi - 1), 0.0) for i in range(ara_hat_sayisi)] if ara_hat_sayisi > 1 else [0.0]

    if giris_yonu == "En":
        boylamasına_say = int(manuel_ayak_sayisi) if int(manuel_ayak_sayisi) > 0 else max(int(boy_sirasi), 2)
        boylamasına_say = max(boylamasına_say, 1)
        x_pos_ayak = [j * max((dis_en - alt_en) / (boylamasına_say - 1), 0.0) for j in range(boylamasına_say)] if boylamasına_say > 1 else [max((dis_en - alt_en) * 0.5, 0.0)]
        efektif_takoz_sayisi = int(manuel_takoz_sayisi) if int(manuel_takoz_sayisi) > 0 else int(takoz_adedi)
        sira_takoz_say = max(int(round(efektif_takoz_sayisi / boylamasına_say)), 1) if efektif_takoz_sayisi > 0 else 3
        y_pos_takoz = [i * max((dis_boy - 10.0) / (sira_takoz_say - 1), 0.0) for i in range(sira_takoz_say)] if sira_takoz_say > 1 else [max((dis_boy - 10.0) * 0.5, 0.0)]
        y_pos_ayak = list(y_pos_takoz)
        x_pos_takoz = list(x_pos_ayak)
    else:
        if int(manuel_ayak_sayisi) > 0:
            m_ayak = max(int(manuel_ayak_sayisi), 1)
            y_pos_ayak = [i * max((dis_boy - alt_en) / (m_ayak - 1), 0.0) for i in range(m_ayak)] if m_ayak > 1 else [max((dis_boy - alt_en) * 0.5, 0.0)]
        elif ara_hat_sayisi >= 3 and ara_hat_sayisi % 2 == 1 and int(boy_sirasi) < ara_hat_sayisi:
            orta_idx = ara_hat_sayisi // 2
            y_pos_ayak = [y_p for idx_h, y_p in enumerate(y_pos_ara) if idx_h != orta_idx]
        elif int(boy_sirasi) > 0 and int(boy_sirasi) < ara_hat_sayisi:
            secilen_say = max(min(int(boy_sirasi), ara_hat_sayisi), 2)
            adim = (ara_hat_sayisi - 1) / (secilen_say - 1)
            secili_indeksler = sorted({min(round(k * adim), ara_hat_sayisi - 1) for k in range(secilen_say)})
            if 0 not in secili_indeksler:
                secili_indeksler.insert(0, 0)
            if (ara_hat_sayisi - 1) not in secili_indeksler:
                secili_indeksler.append(ara_hat_sayisi - 1)
            y_pos_ayak = [y_pos_ara[idx_h] for idx_h in secili_indeksler]
        else:
            y_pos_ayak = list(y_pos_ara)

        ayak_sayisi = max(len(y_pos_ayak), 1)
        efektif_takoz_sayisi = int(manuel_takoz_sayisi) if int(manuel_takoz_sayisi) > 0 else int(takoz_adedi)
        ayak_takoz_sayisi = max(int(round(efektif_takoz_sayisi / ayak_sayisi)), 1) if efektif_takoz_sayisi > 0 else 3
        x_pos_takoz = [j * max((dis_en - 10.0) / (ayak_takoz_sayisi - 1), 0.0) for j in range(ayak_takoz_sayisi)] if ayak_takoz_sayisi > 1 else [max((dis_en - 10.0) * 0.5, 0.0)]
        y_pos_takoz = list(y_pos_ayak)

    palet_son_z = 0.0
    ara_tahta_ust_z = 0.0
    takoz_bitim_z = 0.0
    if palet_ciz:
        if kadraj_mi:
            z_takoz = 0.0
            if giris_yonu == "Boy":
                for y_p in y_pos_ayak:
                    kutu_ekle(parca_geometri, "2", f"{'5x10' if kad_kal == 5.0 else '10x10'} Kadraj Kiriş", ahsap_ton, 0.94, 0.0, y_p + (alt_en - kad_kal) / 2.0, z_takoz, dis_en, kad_kal, 10.0)
                ok_ekle("2", f"{'5x10' if kad_kal == 5.0 else '10x10'} Kadraj Kiriş", 0.0, y_pos_ayak[0] + alt_en * 0.5, z_takoz + 5.0, -dis_ofset, y_pos_ayak[0] + alt_en * 0.5, z_takoz + 5.0)
            else:
                for x_p in x_pos_takoz:
                    kutu_ekle(parca_geometri, "2", f"{'5x10' if kad_kal == 5.0 else '10x10'} Kadraj Kiriş", ahsap_ton, 0.94, x_p + (10.0 - kad_kal) / 2.0, 0.0, z_takoz, kad_kal, dis_boy, 10.0)
                ok_ekle("2", f"{'5x10' if kad_kal == 5.0 else '10x10'} Kadraj Kiriş", x_pos_takoz[0] + 5.0, 0.0, z_takoz + 5.0, x_pos_takoz[0] + 5.0, -dis_ofset, z_takoz + 5.0)
            takoz_bitim_z = z_takoz + 10.0
            ara_tahta_ust_z = takoz_bitim_z
            z_ust = ara_tahta_ust_z + gap1
        else:
            if giris_yonu == "En":
                for x_a in x_pos_ayak:
                    kutu_ekle(parca_geometri, "1", "Alt Kızak", koyu_ahsap, 0.95, x_a, 0.0, 0.0, alt_en, dis_boy, alt_kal)
                ok_ekle("1", "Alt Kızak", x_pos_ayak[0] + alt_en * 0.5, 0.0, alt_kal * 0.5, x_pos_ayak[0] + alt_en * 0.5, -dis_ofset, alt_kal * 0.5)

                z_takoz = alt_kal + gap1
                takoz_yerlesim = []
                for x_a in x_pos_ayak:
                    for y_t in y_pos_takoz:
                        takoz_yerlesim.append((x_a, y_t))
                if int(manuel_takoz_sayisi) > 0:
                    hedef_takoz_adet = int(manuel_takoz_sayisi)
                    if len(takoz_yerlesim) > hedef_takoz_adet:
                        takoz_yerlesim = takoz_yerlesim[:hedef_takoz_adet]
                    elif len(takoz_yerlesim) < hedef_takoz_adet:
                        ek_say = hedef_takoz_adet - len(takoz_yerlesim)
                        ek_y = [i * max((dis_boy - 10.0) / max(ek_say - 1, 1), 0.0) for i in range(ek_say)] if ek_say > 1 else [max((dis_boy - 10.0) * 0.5, 0.0)]
                        x_ek = x_pos_ayak[-1]
                        for y_ey in ek_y:
                            takoz_yerlesim.append((x_ek, y_ey))

                for x_t, y_t in takoz_yerlesim:
                    kutu_ekle(parca_geometri, "2", "Takoz (10x10x10)", ahsap_ton, 0.94, x_t, y_t, z_takoz, 10.0, 10.0, 10.0)
                ok_ekle("2", "Takoz (10x10x10)", x_pos_ayak[0] + 5.0, 0.0, z_takoz + 5.0, x_pos_ayak[0] + 5.0, -dis_ofset, z_takoz + 5.0)
            else:
                for y_a in y_pos_ayak:
                    kutu_ekle(parca_geometri, "1", "Alt Kızak", koyu_ahsap, 0.95, 0.0, y_a, 0.0, dis_en, alt_en, alt_kal)
                ok_ekle("1", "Alt Kızak", 0.0, y_pos_ayak[0] + alt_en * 0.5, alt_kal * 0.5, -dis_ofset, y_pos_ayak[0] + alt_en * 0.5, alt_kal * 0.5)

                z_takoz = alt_kal + gap1
                takoz_yerlesim = []
                for y_a in y_pos_ayak:
                    for x_t in x_pos_takoz:
                        takoz_yerlesim.append((x_t, y_a))
                if int(manuel_takoz_sayisi) > 0:
                    hedef_takoz_adet = int(manuel_takoz_sayisi)
                    if len(takoz_yerlesim) > hedef_takoz_adet:
                        takoz_yerlesim = takoz_yerlesim[:hedef_takoz_adet]
                    elif len(takoz_yerlesim) < hedef_takoz_adet:
                        ek_say = hedef_takoz_adet - len(takoz_yerlesim)
                        ek_x = [j * max((dis_en - 10.0) / max(ek_say - 1, 1), 0.0) for j in range(ek_say)] if ek_say > 1 else [max((dis_en - 10.0) * 0.5, 0.0)]
                        y_ek = y_pos_ayak[-1]
                        for x_ex in ek_x:
                            takoz_yerlesim.append((x_ex, y_ek))

                for x_t, y_t in takoz_yerlesim:
                    kutu_ekle(parca_geometri, "2", "Takoz (10x10x10)", ahsap_ton, 0.94, x_t, y_t, z_takoz, 10.0, 10.0, 10.0)
                ok_ekle("2", "Takoz (10x10x10)", 0.0, y_pos_ayak[0] + 5.0, z_takoz + 5.0, -dis_ofset, y_pos_ayak[0] + 5.0, z_takoz + 5.0)

            takoz_bitim_z = z_takoz + 10.0

            z_ara = takoz_bitim_z + gap2
            for y_ar in y_pos_ara:
                kutu_ekle(parca_geometri, "3", "Palet Ara Tahta", koyu_ahsap, 0.94, 0.0, y_ar, z_ara, dis_en, alt_en, 2.6)
                ara_tahta_kutulari.append((0.0, y_ar, z_ara, dis_en, alt_en, 2.6))
            ok_ekle("3", "Palet Ara Tahta", 0.0, y_pos_ara[0] + alt_en * 0.5, z_ara + 1.3, -dis_ofset, y_pos_ara[0] + alt_en * 0.5, z_ara + 1.3)
            ara_tahta_ust_z = z_ara + 2.6
            z_ust = ara_tahta_ust_z + gap3

        ust_adet = max(math.ceil(ust_dx / 10.0), 1)
        for u_idx in range(ust_adet):
            x_u = ust_x0 + (u_idx * (ust_dx / ust_adet) if "%50 Açık" in palet_tipi else u_idx * 10.0)
            en_u = min(6.5 if "%50 Açık" in palet_tipi else 10.0, max(ust_x0 + ust_dx - x_u, 1.0))
            kutu_ekle(parca_geometri, "4", "Palet Üst Tahta", ahsap_ton, 0.94, x_u, ust_y0, z_ust, en_u, ust_dy, 2.6)
        ok_ekle("4", "Palet Üst Tahta", ust_x0 + ust_dx, ust_y0 + ust_dy * 0.5, z_ust + 1.3, dis_en + dis_ofset, dis_boy * 0.5, z_ust + 1.3)
        palet_son_z = z_ust + 2.6

    harf_izleri, nokta_haritasi = ara_tahta_kose_harfleri(ara_tahta_kutulari)

    takoza_kadar = ("Takoza kadar uzatılmış kuşak" in kusak_tipi) and palet_ciz
    z_sandik = (ara_tahta_ust_z + (gap2 if ayrik_mod else 0.0)) if palet_ciz else 0.0
    duvar_yuk = ic_yuk + t_pan
    en_ust_z = palet_son_z if palet_ciz else 0.0

    if sandik_ciz:
        k_en = min(10.0, max(min(dis_en, dis_boy) / 5.0, 2.5))
        s_x0 = ust_x0
        s_y0 = kenar_bosluk
        s_en = ust_dx
        s_boy = max(dis_boy - 2.0 * kenar_bosluk, 5.0)

        ilk_x0 = x_pos_takoz[0] if x_pos_takoz else 0.0
        son_x1 = (x_pos_takoz[-1] + 10.0) if x_pos_takoz else dis_en

        x_aj0 = max(min(ilk_x0, nokta_haritasi.get("A", (ilk_x0, 0.0, 0.0))[0], nokta_haritasi.get("J", (son_x1, 0.0, 0.0))[0]), 0.0)
        x_aj1 = min(max(son_x1, nokta_haritasi.get("A", (ilk_x0, 0.0, 0.0))[0], nokta_haritasi.get("J", (son_x1, 0.0, 0.0))[0]), dis_en)
        en_kapak_dx = max(x_aj1 - x_aj0, 5.0)

        en_uzatma = 2.1
        y_da0 = max(min(0.0, nokta_haritasi.get("D", (0.0, 0.0, 0.0))[1], nokta_haritasi.get("A", (0.0, 0.0, 0.0))[1]) - en_uzatma, 0.0)
        y_da1 = min(max(dis_boy, nokta_haritasi.get("D", (0.0, dis_boy, 0.0))[1], nokta_haritasi.get("A", (0.0, dis_boy, 0.0))[1]) + en_uzatma, dis_boy)
        boy_kapak_dy = max(y_da1 - y_da0, 5.0)

        pan_x0, pan_y0 = x_aj0 + k_kal, y_da0 + k_kal
        pan_dis_en = max(en_kapak_dx - 2.0 * k_kal, 10.0)
        pan_dis_boy = max(boy_kapak_dy - 2.0 * k_kal, 10.0)
        ic_kusak_boy = max(boy_kapak_dy - 2.0 * k_en, 5.0)

        boy_kusak_y0 = max(y_da0 + k_en - (k_en * 0.5), 0.0)
        boy_kusak_dy = min(ic_kusak_boy + k_en, max(dis_boy - boy_kusak_y0, 5.0))
        dikme_yuk_3b = duvar_yuk + 2.1

        en_kusak_x0 = max(x_aj0 + 10.0, 0.0)
        en_kusak_dx = max(min(en_kapak_dx - 20.0, dis_en - en_kusak_x0), 5.0)

        z_alt_kusak = z_sandik
        z_dikey_kusak = z_alt_kusak + k_en + s_gap
        z_ust_kusak = z_dikey_kusak + dikme_yuk_3b + s_gap
        z_kapak_panel = z_ust_kusak + k_en + s_gap
        z_ust_k = z_kapak_panel + t_pan + s_gap

        en_alt_uzatma = 10.0
        en_alt_x0 = max(en_kusak_x0 - en_alt_uzatma, 0.0)
        en_alt_dx = max(min(en_kusak_dx + 2.0 * en_alt_uzatma, dis_en - en_alt_x0), 5.0)

        y_aj = max(min(y_da0, dis_boy - k_kal), 0.0)
        y_dk = max(min(y_da1 - k_kal, dis_boy - k_kal), 0.0)
        for z_k in [z_alt_kusak, z_ust_kusak]:
            if z_k == z_alt_kusak:
                kutu_ekle(parca_geometri, "5", "En Yatay Kuşak", koyu_ahsap, 0.95, en_alt_x0, y_aj, z_k, en_alt_dx, k_kal, k_en)
                kutu_ekle(parca_geometri, "5", "En Yatay Kuşak", koyu_ahsap, 0.95, en_alt_x0, y_dk, z_k, en_alt_dx, k_kal, k_en)
            else:
                kutu_ekle(parca_geometri, "5", "En Yatay Kuşak", koyu_ahsap, 0.95, en_kusak_x0, y_aj, z_k, en_kusak_dx, k_kal, k_en)
                kutu_ekle(parca_geometri, "5", "En Yatay Kuşak", koyu_ahsap, 0.95, en_kusak_x0, y_dk, z_k, en_kusak_dx, k_kal, k_en)
        ok_ekle("5", "En Yatay Kuşak", en_alt_x0 + en_alt_dx * 0.5, y_aj, z_alt_kusak + k_en * 0.5, dis_en * 0.5, -dis_ofset, z_alt_kusak + k_en * 0.5)

        boy_alt_uzatma = 2.7
        boy_alt_y0 = max(boy_kusak_y0 - boy_alt_uzatma, 0.0)
        boy_alt_dy = max(min(boy_kusak_dy + 2.0 * boy_alt_uzatma, dis_boy - boy_alt_y0), 5.0)

        x_da = max(min(x_aj0, dis_en - k_kal), 0.0)
        x_kj = max(min(x_aj1 - k_kal, dis_en - k_kal), 0.0)
        for z_k in [z_alt_kusak, z_ust_kusak]:
            if z_k == z_alt_kusak:
                kutu_ekle(parca_geometri, "6", "Boy Yatay Kuşak", ahsap_ton, 0.95, x_da, boy_alt_y0, z_k, k_kal, boy_alt_dy, k_en)
                kutu_ekle(parca_geometri, "6", "Boy Yatay Kuşak", ahsap_ton, 0.95, x_kj, boy_alt_y0, z_k, k_kal, boy_alt_dy, k_en)
            else:
                kutu_ekle(parca_geometri, "6", "Boy Yatay Kuşak", ahsap_ton, 0.95, x_da, boy_kusak_y0, z_k, k_kal, boy_kusak_dy, k_en)
                kutu_ekle(parca_geometri, "6", "Boy Yatay Kuşak", ahsap_ton, 0.95, x_kj, boy_kusak_y0, z_k, k_kal, boy_kusak_dy, k_en)
        ok_ekle("6", "Boy Yatay Kuşak", x_da, boy_alt_y0 + boy_alt_dy * 0.5, z_alt_kusak + k_en * 0.5, -dis_ofset, dis_boy * 0.5, z_alt_kusak + k_en * 0.5)

        en_dikme_ust_z = z_ust_kusak + k_en
        standart_z0 = z_alt_kusak + k_en
        standart_dz = max(en_dikme_ust_z - standart_z0, 5.0)
        uzatilan_z0 = 0.0 if takoza_kadar else standart_z0
        uzatilan_dz = max(en_dikme_ust_z - uzatilan_z0, 5.0)

        kritik_en_sol = max(x_aj0, 0.0)
        kritik_en_sag = max(min(x_aj1 - k_en, dis_en - k_en), 0.0)
        takoz_hizali_x, fazla_en_simetrik_x = en_destek_pozisyonlari(
            kritik_en_sol + k_en, kritik_en_sag, k_en,
            en_destek_sayisi, x_pos_takoz, 10.0, takoza_kadar
        )

        for cx in [kritik_en_sol, kritik_en_sag]:
            for cy in [y_aj, y_dk]:
                kutu_ekle(parca_geometri, "7", "En Dikey Kuşak", koyu_ahsap, 0.98, cx, cy, uzatilan_z0, k_en, k_kal, uzatilan_dz)

        for x_val in takoz_hizali_x:
            cx = max(min(x_val, dis_en - k_en), 0.0)
            for cy in [y_aj, y_dk]:
                kutu_ekle(parca_geometri, "7", "En Dikey Kuşak", koyu_ahsap, 0.98, cx, cy, uzatilan_z0, k_en, k_kal, uzatilan_dz)

        for x_val in fazla_en_simetrik_x:
            cx = max(min(x_val, dis_en - k_en), 0.0)
            for cy in [y_aj, y_dk]:
                kutu_ekle(parca_geometri, "7", "En Dikey Kuşak", koyu_ahsap, 0.98, cx, cy, standart_z0, k_en, k_kal, standart_dz)

        ok_ekle("7", "En Dikey Kuşak", kritik_en_sol, y_aj, standart_z0 + standart_dz * 0.35, -dis_ofset, -dis_ofset * 0.7, standart_z0 + standart_dz * 0.35)

        boy_dikme_ust_z = z_ust_kusak + k_en
        kritik_boy_on = max(y_da0, 0.0)
        kritik_boy_arka = max(min(y_da1 - k_en, dis_boy - k_en), 0.0)

        ayak_hizali_y, fazla_simetrik_y = boy_destek_pozisyonlari(
            kritik_boy_on + k_en, kritik_boy_arka, k_en,
            boy_destek_sayisi, y_pos_ayak, alt_en, takoza_kadar
        )

        for cx in [x_da, x_kj]:
            for cy in [kritik_boy_on, kritik_boy_arka]:
                kutu_ekle(parca_geometri, "8", "Boy Dikey Kuşak", ahsap_ton, 0.98, cx, cy, uzatilan_z0, k_kal, k_en, uzatilan_dz)

        for cx in [x_da, x_kj]:
            for y_val in ayak_hizali_y:
                cy = max(min(y_val, dis_boy - k_en), 0.0)
                kutu_ekle(parca_geometri, "8", "Boy Dikey Kuşak", ahsap_ton, 0.98, cx, cy, uzatilan_z0, k_kal, k_en, uzatilan_dz)

        for cx in [x_da, x_kj]:
            for y_val in fazla_simetrik_y:
                cy = max(min(y_val, dis_boy - k_en), 0.0)
                kutu_ekle(parca_geometri, "8", "Boy Dikey Kuşak", ahsap_ton, 0.98, cx, cy, standart_z0, k_kal, k_en, standart_dz)

        ok_ekle("8", "Boy Dikey Kuşak", x_da, kritik_boy_arka, standart_z0 + standart_dz * 0.65, -dis_ofset, dis_boy + dis_ofset * 0.5, standart_z0 + standart_dz * 0.65)

        ust_kapak_x0 = max(s_x0 - 2.7, 0.0)
        ust_kapak_y0 = max(s_y0 - 2.7, 0.0)
        ust_kapak_en = min(s_en + 5.4, dis_en - ust_kapak_x0)
        ust_kapak_boy = min(s_boy + 5.4, dis_boy - ust_kapak_y0)
        ust_ic_boy = max(ust_kapak_boy - 2.0 * k_en, 5.0)

        kutu_ekle(parca_geometri, "9", "Üst Kapak Kenar Kuşağı", koyu_ahsap, 0.96, ust_kapak_x0, ust_kapak_y0, z_ust_k, ust_kapak_en, k_en, k_kal)
        kutu_ekle(parca_geometri, "9", "Üst Kapak Kenar Kuşağı", koyu_ahsap, 0.96, ust_kapak_x0, max(ust_kapak_y0 + ust_kapak_boy - k_en, ust_kapak_y0), z_ust_k, ust_kapak_en, k_en, k_kal)
        kutu_ekle(parca_geometri, "9", "Üst Kapak Kenar Kuşağı", koyu_ahsap, 0.96, ust_kapak_x0, ust_kapak_y0 + k_en, z_ust_k, k_en, ust_ic_boy, k_kal)
        kutu_ekle(parca_geometri, "9", "Üst Kapak Kenar Kuşağı", koyu_ahsap, 0.96, max(ust_kapak_x0 + ust_kapak_en - k_en, ust_kapak_x0), ust_kapak_y0 + k_en, z_ust_k, k_en, ust_ic_boy, k_kal)

        ust_dest_y_list = kritik_arasi_pozisyonlar(ust_kapak_y0 + k_en, ust_kapak_y0 + ust_kapak_boy - k_en, k_en, ust_destek_sayisi)
        for uy in ust_dest_y_list:
            kutu_ekle(parca_geometri, "9", "Üst Kapak Kenar Kuşağı", koyu_ahsap, 0.96, ust_kapak_x0 + k_en, uy, z_ust_k, max(ust_kapak_en - 2.0 * k_en, 5.0), k_en, k_kal)

        ok_ekle("9", "Üst Kapak Kenar Kuşağı", ust_kapak_x0 + ust_kapak_en, ust_kapak_y0 + ust_kapak_boy * 0.5, z_ust_k + k_kal * 0.5, dis_en + dis_ofset, dis_boy * 0.5, z_ust_k + k_kal * 0.5)
        en_ust_z = max(en_ust_z, z_ust_k + k_kal)

        if "KAFES" in urun_tipi:
            orta_z = z_dikey_kusak + dikme_yuk_3b * 0.5 - k_en * 0.5
            kutu_ekle(parca_geometri, "10", "Kafes Ara Çıta", ahsap_ton, 0.90, x_aj0, y_aj, orta_z, en_kapak_dx, k_kal, k_en)
            kutu_ekle(parca_geometri, "10", "Kafes Ara Çıta", ahsap_ton, 0.90, x_aj0, y_dk, orta_z, en_kapak_dx, k_kal, k_en)
            ok_ekle("10", "Kafes Ara Çıta", x_aj0 + en_kapak_dx * 0.5, y_aj, orta_z + k_en * 0.5, dis_en * 0.5, -dis_ofset, orta_z + k_en * 0.5)
        elif panel_opaklik > 0:
            pan_op = min(max(panel_opaklik, 0.25), 0.95)
            kutu_ekle(parca_geometri, "10", "İç Plywood Panel / Kapak", ply_renk, pan_op, pan_x0, y_aj, z_dikey_kusak, pan_dis_en, t_pan, dikme_yuk_3b)
            kutu_ekle(parca_geometri, "10", "İç Plywood Panel / Kapak", ply_renk, pan_op, pan_x0, max(y_dk + k_kal - t_pan, y_aj), z_dikey_kusak, pan_dis_en, t_pan, dikme_yuk_3b)
            kutu_ekle(parca_geometri, "10", "İç Plywood Panel / Kapak", ply_renk, pan_op, x_da, pan_y0, z_dikey_kusak, t_pan, pan_dis_boy, dikme_yuk_3b)
            kutu_ekle(parca_geometri, "10", "İç Plywood Panel / Kapak", ply_renk, pan_op, max(x_kj + k_kal - t_pan, x_da), pan_y0, z_dikey_kusak, t_pan, pan_dis_boy, dikme_yuk_3b)
            kutu_ekle(parca_geometri, "10", "İç Plywood Panel / Kapak", ply_renk, min(pan_op + 0.08, 0.95), ust_kapak_x0 + k_kal, ust_kapak_y0 + k_kal, z_kapak_panel, max(ust_kapak_en - 2.0 * k_kal, 10.0), max(ust_kapak_boy - 2.0 * k_kal, 10.0), t_pan)
            ok_ekle("10", "İç Plywood Panel / Kapak", ust_kapak_x0 + ust_kapak_en * 0.5, ust_kapak_y0 + ust_kapak_boy * 0.5, z_kapak_panel + t_pan * 0.5, dis_en * 0.5, dis_boy * 0.5, z_ust_k + k_kal + dis_ofset)

    parca_trace_haritasi = {}
    for no, g in sorted(parca_geometri.items(), key=lambda x: int(x[0])):
        mesh_idx = len(fig3d.data)
        fig3d.add_trace(
            go.Mesh3d(
                x=g["vx"], y=g["vy"], z=g["vz"],
                i=g["ii"], j=g["jj"], k=g["kk"],
                color=g["renk"],
                opacity=g["opaklik"],
                name=f"{no}: {g['ad']}",
                flatshading=True,
                showlegend=False,
                hoverinfo="skip"
            )
        )
        edge_color = "#5c3d1e" if no == "10" else "#291d12"
        edge_idx = len(fig3d.data)
        fig3d.add_trace(
            go.Scatter3d(
                x=g["kx"], y=g["ky"], z=g["kz"],
                mode="lines",
                line=dict(color=edge_color, width=1.4 if no == "10" else 1.8),
                showlegend=False,
                hoverinfo="skip"
            )
        )
        parca_trace_haritasi[no] = {
            "ad": g["ad"],
            "orig_color": g["renk"],
            "mesh_idx": mesh_idx,
            "edge_idx": edge_idx
        }

    if efektif_kapsam == "Sadece Sandık":
        gosterilen_yuk = (duvar_yuk + k_kal) if sandik_ciz else ic_yuk
    elif efektif_kapsam == "Sadece Palet":
        gosterilen_yuk = palet_kal_ref
    else:
        gosterilen_yuk = dis_yuk

    zarf_yuk = en_ust_z if ayrik_mod else gosterilen_yuk
    for z_tr in dis_zarf_cizgileri(0.0, 0.0, 0.0, dis_en, dis_boy, zarf_yuk):
        fig3d.add_trace(z_tr)
    for ok_tr in olcu_oku_izleri(dis_en, dis_boy, zarf_yuk, gosterilen_yuk, dis_ofset):
        fig3d.add_trace(ok_tr)
    for harf_tr in harf_izleri:
        fig3d.add_trace(harf_tr)

    for no, (ad, px, py, pz, ox, oy, oz) in sorted(ok_etiketleri.items(), key=lambda x: int(x[0])):
        fig3d.add_trace(
            go.Scatter3d(
                x=[px, ox], y=[py, oy], z=[pz, oz],
                mode="lines", line=dict(color="#111827", width=2.0),
                showlegend=False, hoverinfo="skip"
            )
        )
        fig3d.add_trace(
            go.Scatter3d(
                x=[ox], y=[oy], z=[oz],
                mode="markers+text",
                marker=dict(size=15, color="#111827"),
                text=[no], textposition="middle center",
                textfont=dict(size=10, color="#ffffff"),
                customdata=[no],
                hovertemplate=f"<b>{no} - {ad}</b><extra></extra>",
                showlegend=False
            )
        )

    baslik = (
        f"[{efektif_kapsam.upper()} | {olcu_tipi.upper()}]  |  "
        f"Dış Ölçü: {dis_en:.1f} x {dis_boy:.1f} x {gosterilen_yuk:.1f} cm  |  "
        f"Net İç Ölçü: {ic_en:.1f} x {ic_boy:.1f} x {ic_yuk:.1f} cm"
    )
    eksen_sade = dict(title=dict(text=""), showticklabels=False, showgrid=False, zeroline=False, showbackground=False, showspikes=False)

    fig3d.update_layout(
        title=dict(text=baslik, font=dict(size=13)),
        scene=dict(xaxis=eksen_sade, yaxis=eksen_sade, zaxis=eksen_sade, aspectmode="data", camera=dict(eye=dict(x=1.25, y=1.25, z=0.95))),
        margin=dict(l=0, r=0, t=40, b=0),
        height=490
    )

    return fig3d, parca_trace_haritasi


def goster_3b_ve_siklar(fig3d, parca_trace_haritasi, div_id="plotly_3b_view", yukseklik=490):
    fig_json = json.dumps(fig3d.to_plotly_json())
    map_json = json.dumps(parca_trace_haritasi)

    sik_html = "".join([
        f'<span data-no="{no}" '
        f'style="display:inline-flex; align-items:center; gap:5px; padding:4px 10px; '
        f'margin:3px 5px 3px 0; border-radius:999px; border:1px solid #d1d5db; '
        f'background:#f9fafb; color:#111827; font-size:12px; font-weight:600; cursor:pointer; user-select:none;">'
        f'<span style="background:#111827; color:#ffffff; border-radius:50%; width:18px; height:18px; '
        f'display:inline-flex; align-items:center; justify-content:center; font-size:11px;">{no}</span>'
        f'<span>{bilgi["ad"]}</span></span>'
        for no, bilgi in sorted(parca_trace_haritasi.items(), key=lambda x: int(x[0]))
    ])

    html_kod = f"""
    <div style="font-family: sans-serif; width:100%;">
      <div id="{div_id}" style="width:100%; height:{yukseklik}px;"></div>
      <div style="margin-top:6px; padding:8px 10px; border-top:1px dashed #d1d5db;">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:6px;">
          <div style="display:flex; align-items:center; gap:8px; font-size:12px; color:#b91c1c; font-weight:700;">
            <span style="display:inline-block; width:18px; border-top:3px dashed #dc2626;"></span>
            <span>Dış Ölçü Parça Dökümü</span>
          </div>
          <div style="font-size:11px; color:#4b5563;">
            Numaraların üzerine gelince veya tıklayınca 3B modelde <b>kırmızı</b> görünür
          </div>
        </div>
        <div id="{div_id}_siklar" style="display:flex; flex-wrap:wrap; align-items:center;">
          {sik_html}
        </div>
      </div>
    </div>
    <script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
    <script>
      (function() {{
        const spec = {fig_json};
        const parcaMap = {map_json};
        const el = document.getElementById("{div_id}");
        if (!el) return;

        let gdRef = null;
        let activeNo = null;
        let pinnedNo = null;
        let rafId = null;
        let pendingNo = null;

        function sikStillendir(currentNo) {{
          document.querySelectorAll("#{div_id}_siklar [data-no]").forEach(chip => {{
            const noStr = String(chip.getAttribute("data-no"));
            const isRed = currentNo === noStr;
            const badge = chip.firstElementChild;
            chip.style.background = isRed ? "#fef2f2" : "#f9fafb";
            chip.style.borderColor = isRed ? "#dc2626" : "#d1d5db";
            chip.style.color = isRed ? "#b91c1c" : "#111827";
            if (badge) badge.style.background = isRed ? "#dc2626" : "#111827";
          }});
        }}

        function uygula() {{
          rafId = null;
          if (!gdRef) return;
          const hedef = (pendingNo && parcaMap[String(pendingNo)]) ? String(pendingNo) : null;
          if (hedef === activeNo) return;
          const eski = activeNo;
          activeNo = hedef;
          sikStillendir(activeNo);

          const indices = [];
          const colors = [];
          if (eski && parcaMap[eski]) {{
            indices.push(parcaMap[eski].mesh_idx);
            colors.push(parcaMap[eski].orig_color);
          }}
          if (activeNo && parcaMap[activeNo] && activeNo !== eski) {{
            indices.push(parcaMap[activeNo].mesh_idx);
            colors.push("#ef4444");
          }}
          if (indices.length > 0) {{
            Plotly.restyle(gdRef, {{ color: colors }}, indices);
          }}
        }}

        function zamanla(noStr) {{
          pendingNo = noStr;
          if (rafId === null) {{
            rafId = requestAnimationFrame(uygula);
          }}
        }}

        function kur() {{
          if (typeof Plotly === "undefined") {{
            setTimeout(kur, 80);
            return;
          }}
          if (el.querySelector(".js-plotly-plot")) {{
            Plotly.purge(el);
          }}
          Plotly.newPlot(el, spec.data, spec.layout, {{responsive: true, displaylogo: false}}).then(function(gd) {{
            gdRef = gd;
            gd.on("plotly_click", function(ev) {{
              if (!ev || !ev.points || !ev.points.length) return;
              let cd = ev.points[0].customdata;
              if (Array.isArray(cd)) cd = cd[0];
              if (cd !== undefined && cd !== null) {{
                const tiklanan = String(cd);
                pinnedNo = (pinnedNo === tiklanan) ? null : tiklanan;
                zamanla(pinnedNo);
              }}
            }});
          }});
        }}

        kur();

        document.querySelectorAll("#{div_id}_siklar [data-no]").forEach(chip => {{
          const noStr = String(chip.getAttribute("data-no"));
          chip.addEventListener("mouseenter", () => {{
            if (!pinnedNo) zamanla(noStr);
          }});
          chip.addEventListener("mouseleave", () => {{
            if (!pinnedNo) zamanla(null);
          }});
          chip.addEventListener("click", () => {{
            pinnedNo = (pinnedNo === noStr) ? null : noStr;
            zamanla(pinnedNo);
          }});
        }});
      }})();
    </script>
    """
    components.html(html_kod, height=yukseklik + 125, scrolling=False)


for i, item in enumerate(st.session_state.sepet):
    st.markdown(f"#### 🏷️ Kalem #{i+1}")
    c1, c2 = st.columns([3, 1])
    with c1:
        item['urun_tipi'] = st.selectbox("Ürün Tipi Seçin", urun_listesi, index=urun_listesi.index(item['urun_tipi']), key=f"utipi_{i}")
    with c2:
        item['olcu_tipi'] = st.selectbox("Ölçü Türü", ["İç Ölçü", "Dış Ölçü"], index=0 if item['olcu_tipi'] == "İç Ölçü" else 1, key=f"otip_{i}")

    c3, c4, c5, c6, c7 = st.columns([2, 2, 1.5, 1.5, 1])
    with c3:
        item['palet_tipi'] = st.selectbox("Palet / Takoz Yapısı", palet_tipleri, index=palet_tipleri.index(item['palet_tipi']), key=f"ptipi_{i}")
    with c4:
        item['kusak_tipi'] = st.selectbox("Kuşak Tipi", kusak_tipleri, index=kusak_tipleri.index(item.get('kusak_tipi', "Palete kadar Standart Kuşak")), key=f"ktipi_{i}")
    with c5:
        item['giris_yonu'] = st.selectbox("Transpalet Giriş Yönü", ["Boy", "En"], index=0 if item.get('giris_yonu', "Boy") == "Boy" else 1, key=f"gyon_{i}")
    with c6:
        if "KAFES" in item['urun_tipi']:
            item['doluluk_orani'] = st.number_input("Doluluk (%)", value=float(item.get('doluluk_orani', 60.0)), min_value=10.0, max_value=100.0, step=10.0, key=f"dol_{i}")
        else:
            item['kontra_kalinlik'] = st.selectbox("Kontrplak Kalınlık (cm)", [0.4, 0.6, 0.8, 0.9, 1.0, 1.2, 1.5, 1.8, 2.0, 2.5, 3.0], index=1, key=f"kkal_{i}")
    with c7:
        item['adet'] = st.number_input("Adet", value=item['adet'], min_value=1, step=1, key=f"adet_{i}")

    if ("KONTRPLAK_SANDIK" in item['urun_tipi']) or ("İHRACAT_SANDIĞI" in item['urun_tipi']):
        if yari_acik_standart_disi_mi(item['urun_tipi'], item['palet_tipi']):
            st.markdown(
                '<div style="color:#dc2626; font-weight:700; font-size:13px; margin:2px 0 6px 0;">'
                '🔴 Dikkat: Seçilen "%50 Açık" palet tipi bu sandık türünde standart değildir (müşteri özel talebiyle seçildi). '
                'Standart dışı %50 Açık tipler: Trans Palet (%50 Açık), 5x10 Kadraj Palet (%50 Açık), 10x10 Kadraj Palet (%50 Açık).'
                '</div>',
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                '<div style="color:#dc2626; font-size:12px; margin:2px 0 6px 0;">'
                '🔴 Standart dışı (%50 Açık) seçenekler: <b>Trans Palet (%50 Açık)</b>, <b>5x10 Kadraj Palet (%50 Açık)</b>, <b>10x10 Kadraj Palet (%50 Açık)</b> '
                '(müşteri isterse listeden seçilebilir).'
                '</div>',
                unsafe_allow_html=True
            )

    c_en, c_boy, c_yuk, c_sil = st.columns([3, 3, 3, 1])
    with c_en:
        item['en'] = st.number_input("Giriş En (cm)", value=float(item['en']), step=1.0, key=f"en_{i}")
    with c_boy:
        item['boy'] = st.number_input("Giriş Boy (cm)", value=float(item['boy']), step=1.0, key=f"boy_{i}")
    with c_yuk:
        item['yukseklik'] = st.number_input("Giriş Yükseklik (cm)", value=float(item['yukseklik']), step=1.0, key=f"yuk_{i}")
    with c_sil:
        st.write("")
        st.write("")
        if len(st.session_state.sepet) > 1 and st.button("🗑️ Sil", key=f"sil_{i}"):
            st.session_state.sepet.pop(i)
            st.rerun()

    d1, d2, d3 = st.columns(3)
    with d1:
        item['en_destek_sayisi'] = st.number_input("En Destek Dikme Adedi", value=int(item.get('en_destek_sayisi', 0)), min_value=0, max_value=20, step=1, key=f"endest_{i}")
    with d2:
        item['boy_destek_sayisi'] = st.number_input("Boy Destek Dikme Adedi", value=int(item.get('boy_destek_sayisi', 0)), min_value=0, max_value=20, step=1, key=f"boydest_{i}")
    with d3:
        item['ust_destek_sayisi'] = st.number_input("Üst Kapak Destek Karkas Adedi", value=int(item.get('ust_destek_sayisi', 0)), min_value=0, max_value=20, step=1, key=f"ustdest_{i}")

    p1, p2 = st.columns(2)
    with p1:
        item['manuel_ayak_sayisi'] = st.number_input("Palet Ayak Sayısı (0 = Otomatik)", value=int(item.get('manuel_ayak_sayisi', 0)), min_value=0, max_value=30, step=1, key=f"mayak_{i}")
    with p2:
        item['manuel_takoz_sayisi'] = st.number_input("Takoz Sayısı (0 = Otomatik)", value=int(item.get('manuel_takoz_sayisi', 0)), min_value=0, max_value=200, step=1, key=f"mtakoz_{i}")

    kalinlik_acik = st.toggle(
        "⚙️ Manuel Kalınlık Ayarları (Sadece Hesaplama — Gizle/Göster)",
        value=bool(item.get('manuel_kalinlik_acik', False)),
        key=f"mkal_toggle_{i}"
    )
    item['manuel_kalinlik_acik'] = kalinlik_acik

    if kalinlik_acik:
        k_col1, k_col2, k_col3 = st.columns([2, 2, 1])
        with k_col1:
            item['palet_tahta_kal'] = st.number_input(
                "Palet Tahta Kalınlığı (cm)",
                value=float(item.get('palet_tahta_kal', 2.6)),
                min_value=0.5, max_value=10.0, step=0.1,
                key=f"ptkal_{i}"
            )
        with k_col2:
            item['karkas_kal'] = st.number_input(
                "Kapak Karkas Kalınlığı (cm)",
                value=float(item.get('karkas_kal', 2.1)),
                min_value=0.5, max_value=10.0, step=0.1,
                key=f"kkarkas_{i}"
            )
        with k_col3:
            st.write("")
            st.write("")
            if st.button("🙈 Gizle", key=f"mkal_gizle_{i}"):
                item['manuel_kalinlik_acik'] = False
                st.rerun()

    st.markdown("---")

if st.button("➕ Başka Bir Ürün Kalemi Ekle"):
    st.session_state.sepet.append({
        'urun_tipi': "Ahşap Destekli Kontrplak Sandık (KONTRPLAK_SANDIK)",
        'olcu_tipi': "İç Ölçü",
        'en': 110.0,
        'boy': 116.0,
        'yukseklik': 120.0,
        'palet_tipi': "Trans Palet (Tam Kapalı)",
        'kusak_tipi': "Palete kadar Standart Kuşak",
        'giris_yonu': "Boy",
        'kontra_kalinlik': 0.6,
        'doluluk_orani': 60.0,
        'en_destek_sayisi': 0,
        'boy_destek_sayisi': 0,
        'ust_destek_sayisi': 0,
        'manuel_ayak_sayisi': 0,
        'manuel_takoz_sayisi': 0,
        'manuel_kalinlik_acik': False,
        'palet_tahta_kal': 2.6,
        'karkas_kal': 2.1,
        'adet': 1
    })
    st.rerun()

if st.button("🚀 TÜM SEPETİ HESAPLA VE ÖZETİ ÇIKAR", type="primary", use_container_width=True):
    st.session_state.hesaplandi = True

if st.session_state.get("hesaplandi", False):
    toplam_ahsap_dm3 = 0.0
    toplam_plywood_dm3 = 0.0
    toplam_plywood_m2 = 0.0
    toplam_sac_kg = 0.0

    st.subheader("📊 Detaylı Üretim, Teknik Çizim ve Malzeme Özeti")

    for idx, u in enumerate(st.session_state.sepet):
        giris_en, giris_boy, giris_yuk = u['en'], u['boy'], u['yukseklik']
        adet, urun_tipi, olcu_tipi = u['adet'], u['urun_tipi'], u['olcu_tipi']
        palet_tipi = u['palet_tipi']
        giris_yonu = u.get('giris_yonu', "Boy")
        kusak_tipi = u.get('kusak_tipi', "Palete kadar Standart Kuşak")
        k_kal = u.get('kontra_kalinlik', 0.6)
        doluluk = u.get('doluluk_orani', 60.0)
        en_dest = int(u.get('en_destek_sayisi', 0))
        boy_dest = int(u.get('boy_destek_sayisi', 0))
        ust_dest = int(u.get('ust_destek_sayisi', 0))
        m_ayak = int(u.get('manuel_ayak_sayisi', 0))
        m_takoz = int(u.get('manuel_takoz_sayisi', 0))
        pt_kal = float(u.get('palet_tahta_kal', 2.6))
        kk_kal = float(u.get('karkas_kal', 2.1))

        res = malzeme_hesapla(
            giris_en, giris_boy, giris_yuk, adet, urun_tipi, olcu_tipi, palet_tipi, giris_yonu,
            k_kal, doluluk, en_dest, boy_dest, ust_dest,
            manuel_ayak_sayisi=m_ayak, manuel_takoz_sayisi=m_takoz,
            palet_tahta_kal=pt_kal, karkas_kal=kk_kal
        )
        en, boy, yukseklik = res["en"], res["boy"], res["yukseklik"]
        boy_sirasi, hat_sayisi = res["boy_sirasi"], res["hat_sayisi"]
        takoz_adedi = res["takoz_adedi"]
        palet_toplam_dm3 = res["palet_toplam_dm3"]
        karkas_toplam_dm3 = res["karkas_toplam_dm3"]
        kalem_ahsap = res["kalem_ahsap_dm3"]
        kalem_ply_dm3 = res["kalem_ply_dm3"]
        kalem_ply_m2 = res["kalem_ply_m2"]
        kalem_sac = res["kalem_sac_kg"]
        palet_yuk_cm = res["palet_yuk_cm"]
        palet_aciklama = res["palet_aciklama"]

        toplam_ahsap_dm3 += kalem_ahsap
        toplam_plywood_dm3 += kalem_ply_dm3
        toplam_plywood_m2 += kalem_ply_m2
        toplam_sac_kg += kalem_sac

        baslik_exp = f"📦 [{urun_tipi}] — {giris_en}x{giris_boy}x{giris_yuk} cm ({olcu_tipi}) — {adet} Adet"
        with st.expander(baslik_exp, expanded=(idx == 0)):
            if yari_acik_standart_disi_mi(urun_tipi, palet_tipi):
                st.markdown(
                    '<div style="color:#dc2626; font-weight:700; font-size:13px; margin-bottom:6px;">'
                    '🔴 Müşteri Özel Seçimi: Bu sandık türünde %50 Açık palet tipi standart dışı olarak işaretlenmiştir.'
                    '</div>',
                    unsafe_allow_html=True
                )
            st.write(f"- **Palet Tipi:** {palet_aciklama} | **Kuşak Tipi:** {kusak_tipi}")
            st.write(f"- **Manuel Destek:** En: {en_dest} | Boy: {boy_dest} | Üst Kapak: {ust_dest}")
            st.write(f"- **Ayak / Takoz:** Ayak: {boy_sirasi} ({'Manuel' if m_ayak > 0 else 'Otomatik'}) | Takoz: {takoz_adedi} ({'Manuel' if m_takoz > 0 else 'Otomatik'})")
            if olcu_tipi == "Dış Ölçü":
                st.info(f"💡 Dış ölçü: {giris_en:.1f} x {giris_boy:.1f} x {giris_yuk:.1f} cm | Net iç ölçü: {en:.1f} x {boy:.1f} x {yukseklik:.1f} cm")
            else:
                st.info(f"💡 Net iç ölçü: {en:.1f} x {boy:.1f} x {yukseklik:.1f} cm")

            c1, c2 = st.columns(2)
            with c1:
                st.write(f"- **Palet Ahşap Toplamı:** {palet_toplam_dm3 * adet:.2f} dm³")
                st.write(f"- **Takoz / Kadraj:** {takoz_adedi * adet} takoz" if takoz_adedi > 0 else f"- **Kadraj:** {giris_yonu} Yönlü")
            with c2:
                st.write(f"- **Karkas Ahşap Toplamı:** {karkas_toplam_dm3 * adet:.2f} dm³")
                st.write(f"- **Kontrplak Alanı:** {kalem_ply_m2:.2f} m² ({kalem_ply_dm3:.2f} dm³)")
                if kalem_sac > 0:
                    st.write(f"- **Galvaniz Sac:** {kalem_sac:.2f} kg")

            fig_2d = ciz_2b_teknik(en, boy, yukseklik, palet_yuk_cm, urun_tipi, olcu_tipi)
            st.pyplot(fig_2d)
            plt.close(fig_2d)

            m1, m2, m3 = st.columns(3)
            with m1:
                g_mod = st.radio("3B Görünüm Modu", ["Montajlı", "Katmanları Ayrılmış"], horizontal=True, key=f"gmod_{idx}")
            with m2:
                if "Palet (Sadece Palet)" not in urun_tipi:
                    g_kapsam = st.radio("3B Çizim Kapsamı", ["Tümü (Sandık + Palet)", "Sadece Sandık", "Sadece Palet"], horizontal=True, key=f"gkapsam_{idx}")
                else:
                    g_kapsam = "Sadece Palet"
                    st.write("**3B Çizim Kapsamı:** Sadece Palet")
            with m3:
                opak = st.slider("Panel Şeffaflığı (%)", 0, 90, 20, key=f"opak_{idx}")

            fig_3d, parca_trace_haritasi = ciz_3b_model(
                en=en, boy=boy, yuk=yukseklik,
                giris_en=giris_en, giris_boy=giris_boy, giris_yuk=giris_yuk,
                olcu_tipi=olcu_tipi, palet_tipi=palet_tipi, giris_yonu=giris_yonu,
                boy_sirasi=boy_sirasi, hat_sayisi=hat_sayisi, urun_tipi=urun_tipi,
                ayrik_mod=(g_mod == "Katmanları Ayrılmış"),
                panel_opaklik=opak / 100.0,
                gorunum_kapsami=g_kapsam,
                takoz_adedi=takoz_adedi,
                kontra_kalinlik=k_kal,
                kusak_tipi=kusak_tipi,
                en_destek_sayisi=en_dest,
                boy_destek_sayisi=boy_dest,
                ust_destek_sayisi=ust_dest,
                manuel_ayak_sayisi=m_ayak,
                manuel_takoz_sayisi=m_takoz
            )

            dinamik_id = f"p3d_{idx}_{g_mod}_{g_kapsam}_{opak}_{giris_yonu}_{kusak_tipi}_{en_dest}_{boy_dest}_{ust_dest}_{m_ayak}_{m_takoz}_{int(en)}_{int(boy)}_{int(yukseklik)}"
            goster_3b_ve_siklar(fig_3d, parca_trace_haritasi, div_id=dinamik_id, yukseklik=490)

    st.markdown("---")
    st.subheader("📋 GENEL ÜRETİM VE MALZEME ÖZETİ")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label="🌲 TOPLAM AHŞAP HACMİ", value=f"{toplam_ahsap_dm3 / 1000:.3f} m³", delta=f"{toplam_ahsap_dm3:.2f} dm³")
    with col2:
        st.metric(label="📦 TOPLAM KONTRPLAK", value=f"{toplam_plywood_dm3 / 1000:.3f} m³", delta=f"{toplam_plywood_m2:.2f} m²")
    with col3:
        st.metric(label="🔩 TOPLAM SAC (Y-PACK)", value=f"{toplam_sac_kg:.2f} kg")