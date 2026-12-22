import json
import math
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
        'en': 110.0,
        'boy': 116.0,
        'yukseklik': 120.0,
        'palet_tipi': "Trans Palet (Tam Kapalı)",
        'giris_yonu': "Boy",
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
    "5x10 Kadraj Palet",
    "10x10 Kadraj Palet"
]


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


def kutu_mesh(x0, y0, z0, dx, dy, dz, color, opacity, name, parca_no=None, ciz_kenar=True, kenar_renk="#291d12"):
    x = [x0, x0 + dx, x0 + dx, x0, x0, x0 + dx, x0 + dx, x0]
    y = [y0, y0, y0 + dy, y0 + dy, y0, y0, y0 + dy, y0 + dy]
    z = [z0, z0, z0, z0, z0 + dz, z0 + dz, z0 + dz, z0 + dz]
    i = [7, 0, 0, 0, 4, 4, 6, 6, 4, 0, 3, 2]
    j = [3, 4, 1, 2, 5, 6, 5, 2, 0, 1, 2, 3]
    k = [0, 7, 2, 3, 6, 7, 2, 3, 5, 5, 6, 7]

    traces = [
        go.Mesh3d(
            x=x, y=y, z=z, i=i, j=j, k=k,
            color=color, opacity=opacity, name=name,
            meta=parca_no,
            flatshading=True, showlegend=False
        )
    ]

    if ciz_kenar:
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
        traces.append(
            go.Scatter3d(
                x=kx, y=ky, z=kz,
                mode="lines",
                line=dict(color=kenar_renk, width=2.0),
                showlegend=False,
                hoverinfo="skip"
            )
        )
    return traces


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
            line=dict(color="#dc2626", width=3.5, dash="dash"),
            name="Net Dış Ölçü Zarfı",
            showlegend=False,
            hoverinfo="skip"
        )
    ]


def olcu_oku_izleri(dis_en, dis_boy, en_ust_z, dis_yuk_etiket, ofset):
    # En alt noktadan (z=0) en üst noktaya (z=en_ust_z) yükseklik oku
    # Çizim dışına taşırılmış net En, Boy ve Yükseklik okları
    olcu_ofset = ofset * 1.45
    z_ok_x = dis_en + olcu_ofset
    z_ok_y = dis_boy + olcu_ofset * 0.35

    en_ok_y = -olcu_ofset
    en_ok_z = 0.0

    boy_ok_x = -olcu_ofset
    boy_ok_z = 0.0

    # Yardımcı uzatma çizgileri (kesikli ince çizgi ile sınır noktasına bağlar)
    uzatma_x = [
        0.0, 0.0, None,
        dis_en, dis_en, None,
        0.0, boy_ok_x, None,
        dis_en, dis_en, None,
        dis_en, z_ok_x, None,
        dis_en, z_ok_x, None,
    ]
    uzatma_y = [
        0.0, en_ok_y, None,
        0.0, en_ok_y, None,
        0.0, 0.0, None,
        dis_boy, dis_boy, None,
        0.0, z_ok_y, None,
        0.0, z_ok_y, None,
    ]
    uzatma_z = [
        0.0, 0.0, None,
        0.0, 0.0, None,
        0.0, 0.0, None,
        0.0, 0.0, None,
        0.0, 0.0, None,
        en_ust_z, en_ust_z, None,
    ]

    cizgi_x = [
        0.0, dis_en, None,
        boy_ok_x, boy_ok_x, None,
        z_ok_x, z_ok_x, None,
    ]
    cizgi_y = [
        en_ok_y, en_ok_y, None,
        0.0, dis_boy, None,
        z_ok_y, z_ok_y, None,
    ]
    cizgi_z = [
        en_ok_z, en_ok_z, None,
        boy_ok_z, boy_ok_z, None,
        0.0, en_ust_z, None,
    ]

    ok_baslik_x = [0.0, dis_en, boy_ok_x, boy_ok_x, z_ok_x, z_ok_x]
    ok_baslik_y = [en_ok_y, en_ok_y, 0.0, dis_boy, z_ok_y, z_ok_y]
    ok_baslik_z = [en_ok_z, en_ok_z, boy_ok_z, boy_ok_z, 0.0, en_ust_z]

    return [
        go.Scatter3d(
            x=uzatma_x, y=uzatma_y, z=uzatma_z,
            mode="lines",
            line=dict(color="#dc2626", width=1.5, dash="dot"),
            showlegend=False,
            hoverinfo="skip"
        ),
        go.Scatter3d(
            x=cizgi_x, y=cizgi_y, z=cizgi_z,
            mode="lines",
            line=dict(color="#b91c1c", width=3.5),
            name="Dış Ölçü Oku",
            showlegend=False,
            hoverinfo="skip"
        ),
        go.Scatter3d(
            x=ok_baslik_x, y=ok_baslik_y, z=ok_baslik_z,
            mode="markers",
            marker=dict(size=6, symbol="diamond", color="#b91c1c"),
            showlegend=False,
            hoverinfo="skip"
        ),
        go.Scatter3d(
            x=[dis_en * 0.5, boy_ok_x - olcu_ofset * 0.65, z_ok_x + olcu_ofset * 0.65],
            y=[en_ok_y - olcu_ofset * 0.65, dis_boy * 0.5, z_ok_y],
            z=[en_ok_z, boy_ok_z, en_ust_z * 0.5],
            mode="text",
            text=[
                f"◄── Dış En Ölçü: {dis_en:.1f} cm ──►",
                f"Dış Boy Ölçü: {dis_boy:.1f} cm",
                f"Dış Yükseklik: {dis_yuk_etiket:.1f} cm"
            ],
            textfont=dict(size=12, color="#b91c1c"),
            name="Dış Ölçü Etiketi",
            showlegend=False,
            hoverinfo="skip"
        )
    ]


def ciz_3b_model(en, boy, yuk, giris_en, giris_boy, giris_yuk, olcu_tipi,
                 palet_tipi, giris_yonu, boy_sirasi, hat_sayisi, urun_tipi,
                 ayrik_mod=False, panel_opaklik=0.20):
    fig3d = go.Figure()

    if olcu_tipi == "Dış Ölçü":
        dis_en = giris_en
        dis_boy = giris_boy
        dis_yuk = giris_yuk
        ciz_en = giris_en
        ciz_boy = giris_boy
        ciz_yuk = max(giris_yuk - 15.2, 10.0) if "Palet (Sadece Palet)" not in urun_tipi else giris_yuk
    else:
        dis_en = en + 5.0
        dis_boy = boy + 5.0
        dis_yuk = yuk + 15.2 if "Palet (Sadece Palet)" not in urun_tipi else yuk
        ciz_en = en
        ciz_boy = boy
        ciz_yuk = yuk

    gap1 = 8.0 if ayrik_mod else 0.0
    gap2 = 16.0 if ayrik_mod else 0.0
    gap3 = 24.0 if ayrik_mod else 0.0
    gap4 = 32.0 if ayrik_mod else 0.0

    ahsap_ton = "#c89d66"
    koyu_ahsap = "#a4743d"

    ok_etiketleri = {}
    dis_ofset = max(min(ciz_en, ciz_boy) * 0.12, 12.0)

    def ok_ekle(no, ad, px, py, pz, ox, oy, oz):
        if no not in ok_etiketleri:
            ok_etiketleri[no] = (ad, px, py, pz, ox, oy, oz)

    # 1: ALT KIZAK
    alt_kal = 2.3
    alt_en = 10.0
    if hat_sayisi > 1:
        y_pos_alt = [i * max((ciz_boy - alt_en) / (hat_sayisi - 1), 0.0) for i in range(hat_sayisi)]
    else:
        y_pos_alt = [0.0]

    for y_p in y_pos_alt:
        for tr in kutu_mesh(0.0, y_p, 0.0, ciz_en, alt_en, alt_kal, koyu_ahsap, 0.95, "1: Alt Kızak", parca_no="1"):
            fig3d.add_trace(tr)
    ok_ekle(
        "1", "Alt Kızak",
        0.0, y_pos_alt[0] + alt_en * 0.5, alt_kal * 0.5,
        -dis_ofset, y_pos_alt[0] + alt_en * 0.5, alt_kal * 0.5
    )

    # 2: TAKOZ / KADRAJ
    z_takoz = alt_kal + gap1
    if boy_sirasi > 1:
        x_pos_takoz = [j * max((ciz_en - 10.0) / (boy_sirasi - 1), 0.0) for j in range(boy_sirasi)]
    else:
        x_pos_takoz = [0.0]

    if "Kadraj" in palet_tipi:
        kad_kal = 5.0 if "5x10" in palet_tipi else 10.0
        for y_p in y_pos_alt:
            if giris_yonu == "Boy":
                y_kad = y_p + (alt_en - kad_kal) / 2.0
                for tr in kutu_mesh(0.0, y_kad, z_takoz, ciz_en, kad_kal, kad_kal, ahsap_ton, 0.94, "2: Kadraj", parca_no="2"):
                    fig3d.add_trace(tr)
            else:
                for x_p in x_pos_takoz:
                    for tr in kutu_mesh(x_p, y_p, z_takoz, 10.0, ciz_boy, kad_kal, ahsap_ton, 0.94, "2: Kadraj", parca_no="2"):
                        fig3d.add_trace(tr)
        ara_yuk = kad_kal
        ok_ekle(
            "2", "Kadraj Kiriş",
            0.0, y_pos_alt[0] + alt_en * 0.5, z_takoz + ara_yuk * 0.5,
            -dis_ofset, y_pos_alt[0] + alt_en * 0.5, z_takoz + ara_yuk * 0.5
        )
    else:
        for y_p in y_pos_alt:
            for x_p in x_pos_takoz:
                for tr in kutu_mesh(x_p, y_p, z_takoz, 10.0, 10.0, 10.0, ahsap_ton, 0.94, "2: Takoz", parca_no="2"):
                    fig3d.add_trace(tr)
        ara_yuk = 10.0
        ok_ekle(
            "2", "Takoz (10x10x10)",
            0.0, y_pos_alt[0] + 5.0, z_takoz + 5.0,
            -dis_ofset, y_pos_alt[0] + 5.0, z_takoz + 5.0
        )

    # 3: PALET ARA TAHTA
    z_ara = z_takoz + ara_yuk + gap2
    ara_kal = 2.6
    for x_p in x_pos_takoz:
        for tr in kutu_mesh(x_p, 0.0, z_ara, 10.0, ciz_boy, ara_kal, koyu_ahsap, 0.94, "3: Palet Ara Tahta", parca_no="3"):
            fig3d.add_trace(tr)
    ok_ekle(
        "3", "Palet Ara Tahta",
        x_pos_takoz[0] + 5.0, 0.0, z_ara + ara_kal * 0.5,
        x_pos_takoz[0] + 5.0, -dis_ofset, z_ara + ara_kal * 0.5
    )

    # 4: PALET ÜST TAHTA
    z_ust = z_ara + ara_kal + gap3
    ust_kal = 2.6
    ust_adet = max(math.ceil(ciz_en / 10.0), 1)
    for u_idx in range(ust_adet):
        x_u = u_idx * (ciz_en / ust_adet) if "%50 Açık" in palet_tipi else u_idx * 10.0
        gen_u = min(6.5 if "%50 Açık" in palet_tipi else 10.0, max(ciz_en - x_u, 1.0))
        for tr in kutu_mesh(x_u, 0.0, z_ust, gen_u, ciz_boy, ust_kal, ahsap_ton, 0.94, "4: Palet Üst Tahta", parca_no="4"):
            fig3d.add_trace(tr)
    ok_ekle(
        "4", "Palet Üst Tahta",
        ciz_en, ciz_boy * 0.5, z_ust + ust_kal * 0.5,
        ciz_en + dis_ofset, ciz_boy * 0.5, z_ust + ust_kal * 0.5
    )

    palet_son_z = z_ust + ust_kal
    k_kal = 2.1
    en_ust_z = palet_son_z

    if "Palet (Sadece Palet)" not in urun_tipi:
        z_sandik = palet_son_z + gap4
        k_en = min(10.0, max(ciz_en / 5.0, 2.5))

        # 5: EN YATAY KUŞAK
        for z_k in [z_sandik, z_sandik + max(ciz_yuk - k_en, 0.0)]:
            for tr in kutu_mesh(0.0, 0.0, z_k, ciz_en, k_kal, k_en, koyu_ahsap, 0.95, "5: En Yatay Kuşak", parca_no="5"):
                fig3d.add_trace(tr)
            for tr in kutu_mesh(0.0, max(ciz_boy - k_kal, 0.0), z_k, ciz_en, k_kal, k_en, koyu_ahsap, 0.95, "5: En Yatay Kuşak", parca_no="5"):
                fig3d.add_trace(tr)
        ok_ekle(
            "5", "En Yatay Kuşak",
            ciz_en * 0.5, 0.0, z_sandik + k_en * 0.5,
            ciz_en * 0.5, -dis_ofset, z_sandik + k_en * 0.5
        )

        # 6: BOY YATAY KUŞAK
        for z_k in [z_sandik, z_sandik + max(ciz_yuk - k_en, 0.0)]:
            for tr in kutu_mesh(0.0, 0.0, z_k, k_kal, ciz_boy, k_en, ahsap_ton, 0.95, "6: Boy Yatay Kuşak", parca_no="6"):
                fig3d.add_trace(tr)
            for tr in kutu_mesh(max(ciz_en - k_kal, 0.0), 0.0, z_k, k_kal, ciz_boy, k_en, ahsap_ton, 0.95, "6: Boy Yatay Kuşak", parca_no="6"):
                fig3d.add_trace(tr)
        ok_ekle(
            "6", "Boy Yatay Kuşak",
            0.0, ciz_boy * 0.5, z_sandik + k_en * 0.5,
            -dis_ofset, ciz_boy * 0.5, z_sandik + k_en * 0.5
        )

        # 7: EN DİKEY KUŞAK
        for cx in [0.0, max(ciz_en - k_en, 0.0)]:
            for cy in [0.0, max(ciz_boy - k_kal, 0.0)]:
                for tr in kutu_mesh(cx, cy, z_sandik, k_en, k_kal, ciz_yuk, koyu_ahsap, 0.95, "7: En Dikey Kuşak", parca_no="7"):
                    fig3d.add_trace(tr)
        ok_ekle(
            "7", "En Dikey Kuşak",
            0.0, 0.0, z_sandik + ciz_yuk * 0.35,
            -dis_ofset, -dis_ofset * 0.7, z_sandik + ciz_yuk * 0.35
        )

        # 8: BOY DİKEY KUŞAK
        for cx in [0.0, max(ciz_en - k_kal, 0.0)]:
            for cy in [0.0, max(ciz_boy - k_en, 0.0)]:
                for tr in kutu_mesh(cx, cy, z_sandik, k_kal, k_en, ciz_yuk, ahsap_ton, 0.95, "8: Boy Dikey Kuşak", parca_no="8"):
                    fig3d.add_trace(tr)
        ok_ekle(
            "8", "Boy Dikey Kuşak",
            0.0, ciz_boy, z_sandik + ciz_yuk * 0.65,
            -dis_ofset, ciz_boy + dis_ofset * 0.5, z_sandik + ciz_yuk * 0.65
        )

        # 9: ÜST KAPAK KENAR KUŞAĞI
        z_ust_k = z_sandik + ciz_yuk
        for tr in kutu_mesh(0.0, 0.0, z_ust_k, ciz_en, k_en, k_kal, koyu_ahsap, 0.96, "9: Kapak Kuşağı", parca_no="9"):
            fig3d.add_trace(tr)
        for tr in kutu_mesh(0.0, max(ciz_boy - k_en, 0.0), z_ust_k, ciz_en, k_en, k_kal, koyu_ahsap, 0.96, "9: Kapak Kuşağı", parca_no="9"):
            fig3d.add_trace(tr)
        for tr in kutu_mesh(0.0, 0.0, z_ust_k, k_en, ciz_boy, k_kal, koyu_ahsap, 0.96, "9: Kapak Kuşağı", parca_no="9"):
            fig3d.add_trace(tr)
        for tr in kutu_mesh(max(ciz_en - k_en, 0.0), 0.0, z_ust_k, k_en, ciz_boy, k_kal, koyu_ahsap, 0.96, "9: Kapak Kuşağı", parca_no="9"):
            fig3d.add_trace(tr)
        ok_ekle(
            "9", "Üst Kapak Kenar Kuşağı",
            ciz_en, ciz_boy * 0.5, z_ust_k + k_kal * 0.5,
            ciz_en + dis_ofset, ciz_boy * 0.5, z_ust_k + k_kal * 0.5
        )
        en_ust_z = max(en_ust_z, z_ust_k + k_kal)

        # 10: PANEL / KAPAK veya KAFES ÇITA
        if "KAFES" in urun_tipi:
            orta_z = z_sandik + ciz_yuk * 0.5 - k_en * 0.5
            for tr in kutu_mesh(0.0, 0.0, orta_z, ciz_en, k_kal, k_en, ahsap_ton, 0.9, "10: Kafes Çıta", parca_no="10"):
                fig3d.add_trace(tr)
            for tr in kutu_mesh(0.0, max(ciz_boy - k_kal, 0.0), orta_z, ciz_en, k_kal, k_en, ahsap_ton, 0.9, "10: Kafes Çıta", parca_no="10"):
                fig3d.add_trace(tr)
            ok_ekle(
                "10", "Kafes Ara Çıta",
                ciz_en * 0.5, 0.0, orta_z + k_en * 0.5,
                ciz_en * 0.5, -dis_ofset, orta_z + k_en * 0.5
            )
        else:
            t_pan = 0.6 if ("KONTRPLAK" in urun_tipi or "Y_PACK" in urun_tipi) else 1.8
            en_ust_z = max(en_ust_z, z_sandik + ciz_yuk + t_pan)
            if panel_opaklik > 0:
                for tr in kutu_mesh(0.0, 0.0, z_sandik, ciz_en, t_pan, ciz_yuk, ahsap_ton, panel_opaklik, "10: Panel", parca_no="10", ciz_kenar=False):
                    fig3d.add_trace(tr)
                for tr in kutu_mesh(0.0, max(ciz_boy - t_pan, 0.0), z_sandik, ciz_en, t_pan, ciz_yuk, ahsap_ton, panel_opaklik, "10: Panel", parca_no="10", ciz_kenar=False):
                    fig3d.add_trace(tr)
                for tr in kutu_mesh(0.0, 0.0, z_sandik, t_pan, ciz_boy, ciz_yuk, ahsap_ton, panel_opaklik, "10: Panel", parca_no="10", ciz_kenar=False):
                    fig3d.add_trace(tr)
                for tr in kutu_mesh(max(ciz_en - t_pan, 0.0), 0.0, z_sandik, t_pan, ciz_boy, ciz_yuk, ahsap_ton, panel_opaklik, "10: Panel", parca_no="10", ciz_kenar=False):
                    fig3d.add_trace(tr)
                for tr in kutu_mesh(0.0, 0.0, z_sandik + ciz_yuk, ciz_en, ciz_boy, t_pan, ahsap_ton, min(panel_opaklik + 0.1, 0.9), "10: Panel", parca_no="10", ciz_kenar=False):
                    fig3d.add_trace(tr)
            ok_ekle(
                "10", "Panel / Üst Kapak",
                ciz_en * 0.5, ciz_boy * 0.5, z_sandik + ciz_yuk + t_pan * 0.5,
                ciz_en * 0.5, ciz_boy * 0.5, z_sandik + ciz_yuk + dis_ofset
            )

    zarf_yuk = en_ust_z if not ayrik_mod else dis_yuk
    dis_yuk_gercek = en_ust_z if olcu_tipi != "Dış Ölçü" else max(dis_yuk, en_ust_z)

    for z_tr in dis_zarf_cizgileri(0.0, 0.0, 0.0, dis_en, dis_boy, zarf_yuk):
        fig3d.add_trace(z_tr)

    for ok_tr in olcu_oku_izleri(dis_en, dis_boy, zarf_yuk, dis_yuk_gercek, dis_ofset):
        fig3d.add_trace(ok_tr)

    for no, (ad, px, py, pz, ox, oy, oz) in sorted(ok_etiketleri.items(), key=lambda x: int(x[0])):
        fig3d.add_trace(
            go.Scatter3d(
                x=[px, ox], y=[py, oy], z=[pz, oz],
                mode="lines",
                line=dict(color="#111827", width=2.2),
                name=f"Ok {no}",
                showlegend=False,
                hoverinfo="skip"
            )
        )
        fig3d.add_trace(
            go.Scatter3d(
                x=[ox], y=[oy], z=[oz],
                mode="markers+text",
                marker=dict(size=16, color="#111827"),
                text=[no],
                textposition="middle center",
                textfont=dict(size=11, color="#ffffff"),
                customdata=[no],
                hovertemplate=f"<b>{no} - {ad}</b><extra></extra>",
                name=f"{no} - {ad}",
                showlegend=False
            )
        )

    baslik = (
        f"[{olcu_tipi.upper()}]  |  "
        f"Dış Ölçü: {dis_en:.1f} x {dis_boy:.1f} x {dis_yuk_gercek:.1f} cm  |  "
        f"Net İç Ölçü: {en:.1f} x {boy:.1f} x {yuk:.1f} cm"
    )

    eksen_sade = dict(
        title=dict(text=""),
        showticklabels=False,
        showgrid=False,
        zeroline=False,
        showbackground=False,
        showspikes=False
    )

    fig3d.update_layout(
        title=dict(text=baslik, font=dict(size=13)),
        scene=dict(
            xaxis=eksen_sade,
            yaxis=eksen_sade,
            zaxis=eksen_sade,
            aspectmode="data",
            camera=dict(eye=dict(x=1.55, y=1.55, z=1.20))
        ),
        margin=dict(l=0, r=0, t=40, b=0),
        height=490
    )

    parca_rehberi = {no: ad for no, (ad, _, _, _, _, _, _) in sorted(ok_etiketleri.items(), key=lambda x: int(x[0]))}
    return fig3d, parca_rehberi


def goster_3b_ve_siklar(fig3d, parca_rehberi, div_id="plotly_3b_view", yukseklik=490):
    fig_json = json.dumps(fig3d.to_plotly_json())

    sik_html = "".join([
        f'<span data-no="{no}" '
        f'style="display:inline-flex; align-items:center; gap:5px; padding:4px 10px; '
        f'margin:3px 5px 3px 0; border-radius:999px; border:1px solid #d1d5db; '
        f'background:#f9fafb; color:#111827; font-size:12px; font-weight:600; cursor:pointer; user-select:none;">'
        f'<span style="background:#111827; color:#ffffff; border-radius:50%; width:18px; height:18px; '
        f'display:inline-flex; align-items:center; justify-content:center; font-size:11px;">{no}</span>'
        f'<span>{ad}</span></span>'
        for no, ad in sorted(parca_rehberi.items(), key=lambda x: int(x[0]))
    ])

    html_kod = f"""
    <div style="font-family: sans-serif; width:100%;">
      <div id="{div_id}" style="width:100%; height:{yukseklik}px;"></div>
      <div style="margin-top:6px; padding:8px 10px; border-top:1px dashed #d1d5db;">
        <div style="display:flex; align-items:center; gap:8px; font-size:12px; color:#b91c1c; font-weight:700; margin-bottom:6px;">
          <span style="display:inline-block; width:18px; border-top:3px dashed #dc2626;"></span>
          <span>Net Dış Ölçü Zarfı</span>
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
        const el = document.getElementById("{div_id}");
        if (!el) return;

        const meshIndices = [];
        const meshOriginalColors = [];
        spec.data.forEach((tr, idx) => {{
          if (tr.type === "mesh3d") {{
            meshIndices.push(idx);
            meshOriginalColors.push(tr.color || "#c89d66");
          }}
        }});

        let gdRef = null;
        let activeNo = null;

        function sikStillendir(targetNo) {{
          document.querySelectorAll("#{div_id}_siklar [data-no]").forEach(chip => {{
            const isMatch = targetNo !== null && chip.getAttribute("data-no") === String(targetNo);
            chip.style.background = isMatch ? "#fef2f2" : "#f9fafb";
            chip.style.borderColor = isMatch ? "#dc2626" : "#d1d5db";
            chip.style.color = isMatch ? "#b91c1c" : "#111827";
            const badge = chip.firstElementChild;
            if (badge) badge.style.background = isMatch ? "#dc2626" : "#111827";
          }});
        }}

        function vurguYap(targetNo) {{
          if (activeNo === targetNo) return;
          activeNo = targetNo;
          sikStillendir(targetNo);
          if (!gdRef || !meshIndices.length) return;

          const updatedColors = meshIndices.map((traceIdx, i) => {{
            const trMeta = spec.data[traceIdx].meta;
            return String(trMeta) === String(targetNo) ? "#dc2626" : meshOriginalColors[i];
          }});
          Plotly.restyle(gdRef, {{color: updatedColors}}, meshIndices);
        }}

        function vurguKaldir() {{
          if (activeNo === null) return;
          activeNo = null;
          sikStillendir(null);
          if (!gdRef || !meshIndices.length) return;

          Plotly.restyle(gdRef, {{color: meshOriginalColors}}, meshIndices);
        }}

        function kur() {{
          if (typeof Plotly === "undefined") {{
            setTimeout(kur, 80);
            return;
          }}
          if (el.querySelector(".js-plotly-plot")) {{
            Plotly.purge(el);
          }}
          Plotly.newPlot(el, spec.data, spec.layout, {{
            responsive: true,
            displaylogo: false
          }}).then(function(gd) {{
            gdRef = gd;
            gd.on("plotly_hover", function(eventData) {{
              if (!eventData || !eventData.points || !eventData.points.length) return;
              const pt = eventData.points[0];
              const targetNo = pt.customdata ? String(pt.customdata) : (pt.data && pt.data.meta ? String(pt.data.meta) : null);
              if (targetNo) vurguYap(targetNo);
            }});
            gd.on("plotly_unhover", function() {{
              vurguKaldir();
            }});
          }});
        }}

        kur();

        document.querySelectorAll("#{div_id}_siklar [data-no]").forEach(chip => {{
          chip.addEventListener("mouseenter", function() {{
            vurguYap(this.getAttribute("data-no"));
          }});
          chip.addEventListener("mouseleave", function() {{
            vurguKaldir();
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
        item['urun_tipi'] = st.selectbox(
            "Ürün Tipi Seçin",
            urun_listesi,
            index=urun_listesi.index(item['urun_tipi']),
            key=f"utipi_{i}"
        )
    with c2:
        item['olcu_tipi'] = st.selectbox(
            "Ölçü Türü",
            ["İç Ölçü", "Dış Ölçü"],
            index=0 if item['olcu_tipi'] == "İç Ölçü" else 1,
            key=f"otip_{i}"
        )

    c3, c4, c5 = st.columns([2, 2, 1])
    with c3:
        item['palet_tipi'] = st.selectbox(
            "Palet / Takoz Yapısı",
            palet_tipleri,
            index=palet_tipleri.index(item['palet_tipi']),
            key=f"ptipi_{i}"
        )
    with c4:
        if "Kadraj" in item['palet_tipi']:
            item['giris_yonu'] = st.selectbox(
                "Palet Giriş Yönü",
                ["Boy", "En"],
                index=0 if item['giris_yonu'] == "Boy" else 1,
                key=f"gyon_{i}"
            )
        else:
            st.write("---")
            item['giris_yonu'] = "Boy"
    with c5:
        item['adet'] = st.number_input("Adet", value=item['adet'], min_value=1, step=1, key=f"adet_{i}")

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
    st.markdown("---")

if st.button("➕ Başka Bir Ürün Kalemi Ekle"):
    st.session_state.sepet.append({
        'urun_tipi': "Ahşap Destekli Kontrplak Sandık (KONTRPLAK_SANDIK)",
        'olcu_tipi': "İç Ölçü",
        'en': 110.0,
        'boy': 116.0,
        'yukseklik': 120.0,
        'palet_tipi': "Trans Palet (Tam Kapalı)",
        'giris_yonu': "Boy",
        'adet': 1
    })
    st.rerun()

if st.button("🚀 TÜM SEPETİ HESAPLA VE ÖZETİ ÇIKAR", type="primary", use_container_width=True):
    st.session_state.hesaplandi = True

if st.session_state.get("hesaplandi", False):
    toplam_ahsap_dm3 = 0
    toplam_plywood_dm3 = 0
    toplam_plywood_m2 = 0

    st.subheader("📊 Detaylı Üretim, Teknik Çizim ve Malzeme Özeti")

    for idx, u in enumerate(st.session_state.sepet):
        giris_en, giris_boy, giris_yuk = u['en'], u['boy'], u['yukseklik']
        adet, urun_tipi, olcu_tipi = u['adet'], u['urun_tipi'], u['olcu_tipi']
        palet_tipi, giris_yonu = u['palet_tipi'], u['giris_yonu']

        if olcu_tipi == "Dış Ölçü":
            en = giris_en - 5.0
            boy = giris_boy - 5.0
            yukseklik = giris_yuk - 10.0
        else:
            en, boy, yukseklik = giris_en, giris_boy, giris_yuk

        boy_sirasi = 3 if boy <= 170 else (4 if boy <= 208 else (5 if boy <= 461 else 6))
        hat_sayisi = 3 if (boy <= 170 and en <= 150) else 4

        ust_tahta_adet = math.ceil(en / 10.0)
        ust_tahta_vol = ust_tahta_adet * (boy * 10.0 * 2.6) / 1000.0
        ara_tahta_vol = boy_sirasi * (en * 10.0 * 2.6) / 1000.0
        alt_tahta_vol = hat_sayisi * (boy * 10.0 * 2.6) / 1000.0

        if "Kadraj" in palet_tipi:
            takoz_adedi = 0
            kadraj_kalinlik = 5.0 if "5x10" in palet_tipi else 10.0
            kadraj_uzunluk = boy if giris_yonu == "Boy" else en
            takoz_vol = (hat_sayisi * boy_sirasi) * (kadraj_uzunluk * kadraj_kalinlik * kadraj_kalinlik) / 1000.0
            palet_yuk_cm = kadraj_kalinlik + 5.2
            palet_aciklama = f"Kadraj Palet ({palet_tipi} - Giriş: {giris_yonu})"
        else:
            takoz_adedi = boy_sirasi * hat_sayisi
            takoz_vol = takoz_adedi * (10.0 * 10.0 * 10.0) / 1000.0
            palet_yuk_cm = 15.2
            palet_aciklama = f"Trans Palet ({palet_tipi})"

        palet_toplam_dm3 = ust_tahta_vol + ara_tahta_vol + alt_tahta_vol + takoz_vol

        if boy <= 170:
            boy_yatay_adet, boy_dikey_adet, en_yatay_adet, en_dikey_adet, kapak_yatay_adet, kapak_dikey_adet = 6, 6, 6, 4, 2, 3
        else:
            boy_yatay_adet = 6 if boy > 208 else 4
            boy_dikey_adet = boy_sirasi * 2
            en_yatay_adet = 6 if en > 150 else 4
            en_dikey_adet = 8 if boy > 400 else hat_sayisi * 2
            kapak_yatay_adet = 4 if boy > 300 else 3
            kapak_dikey_adet = boy_sirasi

        karkas_toplam_dm3 = (
            boy_yatay_adet * (boy * 10.0 * 2.1) / 1000.0 +
            boy_dikey_adet * (yukseklik * 10.0 * 2.1) / 1000.0 +
            en_yatay_adet * (en * 10.0 * 2.1) / 1000.0 +
            en_dikey_adet * (yukseklik * 10.0 * 2.1) / 1000.0 +
            kapak_yatay_adet * (boy * 10.0 * 2.1) / 1000.0 +
            kapak_dikey_adet * (en * 10.0 * 2.1) / 1000.0
        )

        kalem_ahsap = (palet_toplam_dm3 + karkas_toplam_dm3) * adet
        boy_m, en_m, yuk_m = boy / 100.0, en / 100.0, yukseklik / 100.0
        tekil_alan = (2.0 * (boy_m * yuk_m) + 2.0 * (en_m * yuk_m) + (boy_m * en_m))
        tekil_ply_dm3 = tekil_alan * 10000.0 * 0.6 / 1000.0

        kalem_ply_dm3 = tekil_ply_dm3 * adet
        kalem_ply_m2 = tekil_alan * adet

        toplam_ahsap_dm3 += kalem_ahsap
        toplam_plywood_dm3 += kalem_ply_dm3
        toplam_plywood_m2 += kalem_ply_m2

        baslik_exp = f"📦 [{urun_tipi}] — {giris_en}x{giris_boy}x{giris_yuk} cm ({olcu_tipi}) — {adet} Adet"
        with st.expander(baslik_exp, expanded=(idx == 0)):
            st.write(f"- **Palet Tipi:** {palet_aciklama}")
            if olcu_tipi == "Dış Ölçü":
                st.info(
                    f"💡 Dış ölçü: {giris_en:.1f} x {giris_boy:.1f} x {giris_yuk:.1f} cm "
                    f"| Net iç ölçü: {en:.1f} x {boy:.1f} x {yukseklik:.1f} cm"
                )
            else:
                st.info(f"💡 Net iç ölçü: {en:.1f} x {boy:.1f} x {yukseklik:.1f} cm")

            c1, c2 = st.columns(2)
            with c1:
                st.write(f"- **Palet Ahşap Toplamı:** {palet_toplam_dm3 * adet:.2f} dm³")
                if takoz_adedi > 0:
                    st.write(f"- **Takoz Adedi:** {takoz_adedi * adet} adet")
                else:
                    st.write(f"- **Kadraj:** {giris_yonu} Yönlü")
            with c2:
                st.write(f"- **Karkas Ahşap Toplamı:** {karkas_toplam_dm3 * adet:.2f} dm³")
                st.write(f"- **6mm Plywood Alanı:** {kalem_ply_m2:.2f} m² ({kalem_ply_dm3:.2f} dm³)")

            fig_2d = ciz_2b_teknik(en, boy, yukseklik, palet_yuk_cm, urun_tipi, olcu_tipi)
            st.pyplot(fig_2d)
            plt.close(fig_2d)

            m1, m2 = st.columns(2)
            with m1:
                g_mod = st.radio(
                    "3B Görünüm Modu",
                    ["Montajlı", "Katmanları Ayrılmış"],
                    horizontal=True,
                    key=f"gmod_{idx}"
                )
            with m2:
                opak = st.slider("Panel Şeffaflığı (%)", 0, 90, 20, key=f"opak_{idx}")

            fig_3d, parca_rehberi = ciz_3b_model(
                en=en, boy=boy, yuk=yukseklik,
                giris_en=giris_en, giris_boy=giris_boy, giris_yuk=giris_yuk,
                olcu_tipi=olcu_tipi, palet_tipi=palet_tipi, giris_yonu=giris_yonu,
                boy_sirasi=boy_sirasi, hat_sayisi=hat_sayisi, urun_tipi=urun_tipi,
                ayrik_mod=(g_mod == "Katmanları Ayrılmış"), panel_opaklik=opak / 100.0
            )

            dinamik_id = f"p3d_{idx}_{g_mod}_{opak}_{int(en)}_{int(boy)}_{int(yukseklik)}"
            goster_3b_ve_siklar(fig_3d, parca_rehberi, div_id=dinamik_id, yukseklik=490)

    st.markdown("---")
    st.subheader("📋 GENEL ÜRETİM VE MALZEME ÖZETİ")
    col1, col2 = st.columns(2)
    with col1:
        st.metric(
            label="🌲 TOPLAM AHŞAP HACMİ",
            value=f"{toplam_ahsap_dm3 / 1000:.3f} m³",
            delta=f"{toplam_ahsap_dm3:.2f} dm³"
        )
    with col2:
        st.metric(
            label="📦 TOPLAM 6mm PLYWOOD",
            value=f"{toplam_plywood_dm3 / 1000:.3f} m³",
            delta=f"{toplam_plywood_m2:.2f} m²"
        )