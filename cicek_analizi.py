AYKIRI_CARPAN = 2.5
RAPOR_DOSYASI = "cicek_raporu.txt"


def gecerli_secim_al(min_deger, max_deger):
    while True:
        secim = input(f"Seçim yapınız ({min_deger}-{max_deger}): ").strip()
        if secim.isdigit():
            sayi = int(secim)
            if min_deger <= sayi <= max_deger:
                return sayi
        print("Hatalı giriş! Lütfen menüdeki aralığa uygun bir sayı girin.")


def cicek_verisi_oku(dosya_adi="satislar.txt"):
    kayitlar = []
    hatali_satirlar = []

    try:
        with open(dosya_adi, "r", encoding="utf-8") as dosya:
            for satir_no, satir in enumerate(dosya, start=1):
                temiz = satir.strip()
                if not temiz:
                    continue

                parcalar = [p.strip() for p in temiz.split(",")]
                if len(parcalar) != 4:
                    hatali_satirlar.append((satir_no, temiz, "Eksik veya fazla alan"))
                    continue

                tarih, cicek_adi, adet_str, fiyat_str = parcalar
                if not tarih or not cicek_adi:
                    hatali_satirlar.append((satir_no, temiz, "Boş tarih veya çiçek adı"))
                    continue

                try:
                    adet = int(adet_str)
                    birim_fiyat = float(fiyat_str)
                except ValueError:
                    hatali_satirlar.append((satir_no, temiz, "Sayısal olmayan adet/fiyat"))
                    continue

                if adet <= 0 or birim_fiyat <= 0:
                    hatali_satirlar.append((satir_no, temiz, "0 veya negatif değer"))
                    continue

                tutar = adet * birim_fiyat
                kayitlar.append({
                    "tarih": tarih,
                    "cicek": cicek_adi,
                    "adet": adet,
                    "birim_fiyat": birim_fiyat,
                    "tutar": tutar,
                })
    except FileNotFoundError:
        print(f"Hata: '{dosya_adi}' dosyası bulunamadı.")
        return [], []

    return kayitlar, hatali_satirlar


def ciroya_gore_sirala_sortsuz(cicek_listesi):
    kopya = [list(item) for item in cicek_listesi]
    n = len(kopya)

    for i in range(n):
        en_yuksek_idx = i
        for j in range(i + 1, n):
            if kopya[j][2] > kopya[en_yuksek_idx][2]:
                en_yuksek_idx = j
        kopya[i], kopya[en_yuksek_idx] = kopya[en_yuksek_idx], kopya[i]

    return kopya


def cicek_analizi_hesapla(kayitlar, aykiri_carpan=AYKIRI_CARPAN):
    toplam_ciro = 0.0
    en_yuksek = kayitlar[0]
    en_dusuk = kayitlar[0]
    cicek_ozet = {}

    for k in kayitlar:
        tutar = k["tutar"]
        toplam_ciro += tutar

        if tutar > en_yuksek["tutar"]:
            en_yuksek = k
        if tutar < en_dusuk["tutar"]:
            en_dusuk = k

        cicek = k["cicek"]
        if cicek not in cicek_ozet:
            cicek_ozet[cicek] = [0, 0.0]
        cicek_ozet[cicek][0] += k["adet"]
        cicek_ozet[cicek][1] += tutar

    ortalama_satis = toplam_ciro / len(kayitlar)
    esik = ortalama_satis * aykiri_carpan
    aykiri_satislar = [k for k in kayitlar if k["tutar"] > esik]

    sirali_cicekler = [[cicek, adet, ciro] for cicek, (adet, ciro) in cicek_ozet.items()]
    sirali_cicekler = ciroya_gore_sirala_sortsuz(sirali_cicekler)

    en_cok_ciro_cicek = sirali_cicekler[0] if sirali_cicekler else ["-", 0, 0.0]

    return {
        "kayit_sayisi": len(kayitlar),
        "toplam_ciro": toplam_ciro,
        "ortalama_satis": ortalama_satis,
        "en_yuksek": en_yuksek,
        "en_dusuk": en_dusuk,
        "en_cok_ciro_cicek": en_cok_ciro_cicek,
        "sirali_cicekler": sirali_cicekler,
        "aykiri_esik": esik,
        "aykiri_satislar": aykiri_satislar,
    }


def cicek_raporu_olustur(analiz, hatali_satirlar):
    max_ciro = analiz["sirali_cicekler"][0][2] if analiz["sirali_cicekler"] else 1.0
    if max_ciro <= 0:
        max_ciro = 1.0

    satirlar = [
        "=== ÇİÇEKÇİ SATIŞ ANALİZ RAPORU (2026) ===",
        f"Geçerli Satış Kaydı  : {analiz['kayit_sayisi']}",
        f"Atlanan Hatalı Satır : {len(hatali_satirlar)}",
        f"Toplam Çiçek Cirosu  : {analiz['toplam_ciro']:.2f} TL",
        f"Ortalama Satış Tutarı : {analiz['ortalama_satis']:.2f} TL",
        f"En Yüksek Satış      : {analiz['en_yuksek']['cicek']} ({analiz['en_yuksek']['tutar']:.2f} TL)",
        f"En Düşük Satış       : {analiz['en_dusuk']['cicek']} ({analiz['en_dusuk']['tutar']:.2f} TL)",
        f"En Çok Ciro Yapan    : {analiz['en_cok_ciro_cicek'][0]} ({analiz['en_cok_ciro_cicek'][2]:.2f} TL)",
        "",
        "--- Çiçek Bazlı Özet (Ciroya Göre Sıralı) ---",
    ]

    for cicek, adet, ciro in analiz["sirali_cicekler"]:
        yildiz_sayisi = max(1, int((ciro / max_ciro) * 25))
        grafik = "*" * yildiz_sayisi
        satirlar.append(f"{cicek:<20} | Adet: {adet:<3} | Ciro: {ciro:>9.2f} TL | {grafik}")

    satirlar.append("")
    satirlar.append(f"--- Aykırı Yüksek Satışlar (Eşik: {analiz['aykiri_esik']:.2f} TL) ---")
    if not analiz["aykiri_satislar"]:
        satirlar.append("Bu eşik değerin üzerinde aykırı çiçek satışı bulunamadı.")
    else:
        for k in analiz["aykiri_satislar"]:
            satirlar.append(f"{k['tarih']} | {k['cicek']} | {k['tutar']:.2f} TL")

    if hatali_satirlar:
        satirlar.append("")
        satirlar.append("--- Atlanan hatalı satırlar ---")
        for s_no, icerik, neden in hatali_satirlar:
            satirlar.append(f"Satır {s_no}: {icerik} -> {neden}")

    return "\n".join(satirlar)


def rapor_dosyasina_kaydet(metin, dosya_adi=RAPOR_DOSYASI):
    with open(dosya_adi, "w", encoding="utf-8") as dosya:
        dosya.write(metin + "\n")


def tek_cicek_raporu_goster(kayitlar):
    aranan = input("Raporunu görmek istediğiniz çiçek adı: ").strip().lower()
    eslesenler = [k for k in kayitlar if k["cicek"].lower() == aranan]

    if not eslesenler:
        print("Bu çiçek türü için kayıt bulunamadı.")
        return

    toplam_adet = sum(k["adet"] for k in eslesenler)
    toplam_ciro = sum(k["tutar"] for k in eslesenler)
    print(f"\n--- {eslesenler[0]['cicek']} Satış Raporu ---")
    print(f"İşlem Sayısı : {len(eslesenler)}")
    print(f"Toplam Adet  : {toplam_adet}")
    print(f"Toplam Ciro  : {toplam_ciro:.2f} TL")


def main():
    kayitlar, hatali_satirlar = cicek_verisi_oku("satislar.txt")
    if not kayitlar:
        print("Analiz edilecek geçerli çiçek satışı bulunamadı. Çıkılıyor.")
        return

    analiz = cicek_analizi_hesapla(kayitlar)

    while True:
        print("\n=== ÇİÇEKÇİ ANALİZ MENÜSÜ ===")
        print("1 - Tam raporu ekranda göster ve cicek_raporu.txt'ye kaydet")
        print("2 - Tek çiçek türü için rapor sorgula")
        print("3 - Kayıtlı cicek_raporu.txt içeriğini oku")
        print("4 - Çıkış")

        secim = gecerli_secim_al(1, 4)

        if secim == 1:
            rapor = cicek_raporu_olustur(analiz, hatali_satirlar)
            print("\n" + rapor)
            rapor_dosyasina_kaydet(rapor, RAPOR_DOSYASI)
            print(f"\nRapor '{RAPOR_DOSYASI}' dosyasına kaydedildi.")
        elif secim == 2:
            tek_cicek_raporu_goster(kayitlar)
        elif secim == 3:
            try:
                with open(RAPOR_DOSYASI, "r", encoding="utf-8") as f:
                    print("\n" + f.read())
            except FileNotFoundError:
                print(f"Henüz '{RAPOR_DOSYASI}' oluşturulmamış. Önce 1'i seçin.")
        elif secim == 4:
            print("Çiçekçi analiz sisteminden çıkılıyor.")
            break


if __name__ == "__main__":
    main()







 









                
                





    
        
