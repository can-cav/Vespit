
import tkinter as tk
from PIL import Image, ImageTk
import random
import time
import json
import os


# ---------------- AYARLAR ----------------

BOYUT = 150
KUS_ALANI = 125
ARKA_PLAN = "#DBE0DB"
AYAR_DOSYASI = "vespit_ayarlar.json"

pencere = tk.Tk()
pencere.title("Vespit")
pencere.overrideredirect(True)
pencere.attributes("-topmost", True)
pencere.configure(bg=ARKA_PLAN)
pencere.wm_attributes("-transparentcolor", ARKA_PLAN)


# ---------------- RESİMLER ----------------

resim_dosyalari = {
    "normal": "normal.png",
    "otur": "otur.png",
    "cute1": "cute1.png",
    "cute2": "cute2.png",
    "uyu": "uyu.png",
    "pirt": "pirt.png",
    "kanat_acik": "kanat_acik.png",
    "ziplama": "ziplama_seffaf.png",
    "kizgin": "kizgin_seffaf.png"
}

resimler = {}

for poz, dosya in resim_dosyalari.items():

    if not os.path.exists(dosya):
        raise FileNotFoundError(f"{dosya} dosyası bulunamadı!")

    resim = Image.open(dosya).convert("RGBA")

    # Şeffaf olmayan alanı bul.
    sinir = resim.getchannel("A").getbbox()

    if sinir:
        resim = resim.crop(sinir)

    # Görseli aynı alana sığdır.
    genislik, yukseklik = resim.size

    oran = min(
        KUS_ALANI / genislik,
        KUS_ALANI / yukseklik
    )

    yeni_genislik = max(1, int(genislik * oran))
    yeni_yukseklik = max(1, int(yukseklik * oran))

    resim = resim.resize(
        (yeni_genislik, yeni_yukseklik),
        Image.Resampling.LANCZOS
    )

    # 150x150 şeffaf tuval.
    tuval = Image.new(
        "RGBA",
        (BOYUT, BOYUT),
        (0, 0, 0, 0)
    )

    konum_x = (BOYUT - yeni_genislik) // 2
    konum_y = (BOYUT - yeni_yukseklik) // 2

    tuval.alpha_composite(resim, (konum_x, konum_y))

    resimler[poz] = ImageTk.PhotoImage(tuval)


# ---------------- KAYITLI KONUM ----------------

ekran_genislik = pencere.winfo_screenwidth()
ekran_yukseklik = pencere.winfo_screenheight()

x = ekran_genislik - BOYUT - 30
y = ekran_yukseklik - BOYUT - 80

if os.path.exists(AYAR_DOSYASI):
    try:
        with open(AYAR_DOSYASI, "r", encoding="utf-8") as dosya:
            ayarlar = json.load(dosya)

        x = int(ayarlar.get("x", x))
        y = int(ayarlar.get("y", y))

    except (ValueError, TypeError, OSError, json.JSONDecodeError):
        pass

x = max(0, min(x, ekran_genislik - BOYUT))
y = max(0, min(y, ekran_yukseklik - BOYUT))

pencere.geometry(f"{BOYUT}x{BOYUT}+{x}+{y}")


# ---------------- DEĞİŞKENLER ----------------

mevcut_poz = "normal"
onceki_poz = "normal"

uyuyor = False
duraklatildi = False
surukleniyor = False

animasyon_id = None
son_etkilesim = time.time()

tiklama_sayisi = 0
son_tiklama = 0

baslangic_x = 0
baslangic_y = 0
fare_baslangic_x = 0
fare_baslangic_y = 0


# ---------------- GÖRÜNTÜ ----------------

etiket = tk.Label(
    pencere,
    image=resimler["normal"],
    bg=ARKA_PLAN,
    borderwidth=0
)

etiket.place(x=0, y=0, width=BOYUT, height=BOYUT)


def poz_degistir(poz):
    global mevcut_poz

    mevcut_poz = poz
    etiket.configure(image=resimler[poz])


# ---------------- ANİMASYON KONTROLÜ ----------------

def animasyonu_iptal_et():
    global animasyon_id

    if animasyon_id is not None:
        try:
            pencere.after_cancel(animasyon_id)
        except tk.TclError:
            pass

        animasyon_id = None


# ---------------- GÖZ KIRPMA ----------------

def goz_kirp(geri_donus_poz=None):
    global animasyon_id, onceki_poz

    if uyuyor or duraklatildi or surukleniyor:
        return

    if mevcut_poz == "cute2":
        return

    animasyonu_iptal_et()

    onceki_poz = geri_donus_poz or mevcut_poz

    if onceki_poz in ("pirt", "uyu", "cute2", "kizgin"):
        onceki_poz = "cute1"

    poz_degistir("cute2")
    animasyon_id = pencere.after(450, goz_kirpma_bitir)


def goz_kirpma_bitir():
    global animasyon_id

    animasyon_id = None

    if not uyuyor and not duraklatildi:
        poz_degistir(onceki_poz)


# ---------------- PIRTLAMA VE ZIPLAMA ----------------

def pirt_yap():
    global animasyon_id

    if uyuyor or duraklatildi or surukleniyor:
        return

    animasyonu_iptal_et()

    poz_degistir("pirt")
    animasyon_id = pencere.after(1800, pirt_sonrasi)


def pirt_sonrasi():
    global animasyon_id

    animasyon_id = None

    if uyuyor or duraklatildi:
        return

    # Pırt sonrasında zıplasın.
    poz_degistir("ziplama")
    animasyon_id = pencere.after(650, ziplama_bitir)


def ziplama_bitir():
    global animasyon_id

    animasyon_id = None

    if not uyuyor and not duraklatildi:
        poz_degistir("cute1")


# ---------------- KANAT AÇMA VE ZIPLAMA ----------------

def kanat_animasyonu():
    global animasyon_id

    if uyuyor or duraklatildi or surukleniyor:
        return

    animasyonu_iptal_et()

    # Önce kanatlarını açsın.
    poz_degistir("kanat_acik")
    animasyon_id = pencere.after(500, kanat_ziplama)


def kanat_ziplama():
    global animasyon_id

    animasyon_id = None

    if uyuyor or duraklatildi:
        return

    # Ardından havaya zıplasın.
    poz_degistir("ziplama")
    animasyon_id = pencere.after(600, kanat_havada)


def kanat_havada():
    global animasyon_id

    animasyon_id = None

    if uyuyor or duraklatildi:
        return

    # Havada kanatlarını tekrar açsın.
    poz_degistir("kanat_acik")
    animasyon_id = pencere.after(450, yere_in)


def yere_in():
    global animasyon_id

    animasyon_id = None

    if not uyuyor and not duraklatildi:
        poz_degistir("cute1")


# ---------------- KIZGINLIK ----------------

def kizgin_yap():
    global animasyon_id, tiklama_sayisi

    if uyuyor or duraklatildi:
        return

    animasyonu_iptal_et()

    tiklama_sayisi = 0

    poz_degistir("kizgin")

    # 2 saniye sonra sakinleşsin.
    animasyon_id = pencere.after(2000, kizginlik_bitir)


def kizginlik_bitir():
    global animasyon_id

    animasyon_id = None

    if not uyuyor and not duraklatildi:
        poz_degistir("cute1")


# ---------------- RASTGELE DAVRANIŞLAR ----------------

def rastgele_davranis():

    if not duraklatildi and not uyuyor and not surukleniyor:

        if animasyon_id is None:

            secim = random.randint(1, 100)

            if secim <= 7:
                pirt_yap()

            elif secim <= 23:
                goz_kirp()

            elif secim <= 38:
                kanat_animasyonu()

            else:
                poz_degistir(random.choice([
                    "normal",
                    "otur",
                    "cute1"
                ]))

    pencere.after(random.randint(5000, 10000), rastgele_davranis)


# ---------------- UYKU ----------------

def uyku_kontrol():
    global uyuyor

    if not duraklatildi and not uyuyor:

        gecen_sure = time.time() - son_etkilesim

        if gecen_sure >= 60:
            uyuyor = True
            animasyonu_iptal_et()
            poz_degistir("uyu")

    pencere.after(1000, uyku_kontrol)


# ---------------- UYANMA ----------------

def uyandir():
    global uyuyor, son_etkilesim

    uyuyor = False
    son_etkilesim = time.time()

    if random.randint(1, 100) <= 25:
        pirt_yap()
    else:
        poz_degistir("cute1")


# ---------------- TIKLAMA ----------------

def tiklama():
    global son_etkilesim
    global tiklama_sayisi, son_tiklama

    if duraklatildi:
        return

    son_etkilesim = time.time()

    if uyuyor:
        animasyonu_iptal_et()
        tiklama_sayisi = 0
        uyandir()
        return

    # Kızgınken yeni tıklamalar animasyonu bozmasın.
    if mevcut_poz == "kizgin":
        return

    # Arka arkaya tıklamaları say.
    simdiki_zaman = time.time()

    if simdiki_zaman - son_tiklama <= 2.5:
        tiklama_sayisi += 1
    else:
        tiklama_sayisi = 1

    son_tiklama = simdiki_zaman

    if tiklama_sayisi >= 5:
        kizgin_yap()
        return

    animasyonu_iptal_et()

    if mevcut_poz == "pirt":
        poz_degistir("cute1")
        return

    tepki = random.randint(1, 100)

    if tepki <= 30:
        goz_kirp()

    elif tepki <= 45:
        kanat_animasyonu()

    else:
        poz_degistir(random.choice([
            "normal",
            "otur",
            "cute1"
        ]))


# ---------------- SÜRÜKLEME ----------------

def fareyi_baslat(event):
    global baslangic_x, baslangic_y
    global fare_baslangic_x, fare_baslangic_y
    global surukleniyor

    if duraklatildi:
        return

    animasyonu_iptal_et()

    if mevcut_poz in ("pirt", "ziplama", "kanat_acik", "cute2", "kizgin"):
        poz_degistir("cute1")

    surukleniyor = True

    fare_baslangic_x = event.x_root
    fare_baslangic_y = event.y_root

    baslangic_x = pencere.winfo_x()
    baslangic_y = pencere.winfo_y()


def fareyi_surukle(event):

    if not surukleniyor or duraklatildi:
        return

    yeni_x = baslangic_x + event.x_root - fare_baslangic_x
    yeni_y = baslangic_y + event.y_root - fare_baslangic_y

    pencere.geometry(f"+{yeni_x}+{yeni_y}")


def fareyi_birak(event):
    global surukleniyor, son_etkilesim

    if not surukleniyor:
        return

    hareket_x = abs(event.x_root - fare_baslangic_x)
    hareket_y = abs(event.y_root - fare_baslangic_y)

    surukleniyor = False
    son_etkilesim = time.time()

    if duraklatildi:
        return

    if hareket_x > 5 or hareket_y > 5:

        if uyuyor:
            uyandir()
        else:
            poz_degistir("cute1")

        ayarlari_kaydet()

    else:
        tiklama()


# ---------------- AYARLARI KAYDET ----------------

def ayarlari_kaydet():

    ayarlar = {
        "x": pencere.winfo_x(),
        "y": pencere.winfo_y()
    }

    try:
        with open(AYAR_DOSYASI, "w", encoding="utf-8") as dosya:
            json.dump(ayarlar, dosya)

    except OSError:
        pass


# ---------------- DURAKLAT / DEVAM ----------------

def duraklat():
    global duraklatildi, son_etkilesim

    duraklatildi = not duraklatildi

    if duraklatildi:

        animasyonu_iptal_et()

        if mevcut_poz in ("cute2", "pirt", "ziplama", "kanat_acik", "kizgin"):
            poz_degistir("uyu" if uyuyor else "cute1")

    else:
        son_etkilesim = time.time()

        if uyuyor:
            poz_degistir("uyu")
        else:
            poz_degistir("cute1")


# ---------------- ÇIKIŞ ----------------

def cikis():
    ayarlari_kaydet()
    pencere.destroy()


# ---------------- SAĞ TIK MENÜSÜ ----------------

def menu_ac(event):

    menu = tk.Menu(pencere, tearoff=0)

    if duraklatildi:
        menu.add_command(
            label="Devam Et",
            command=duraklat
        )
    else:
        menu.add_command(
            label="Duraklat",
            command=duraklat
        )

    menu.add_separator()

    menu.add_command(
        label="Çıkış",
        command=cikis
    )

    try:
        menu.tk_popup(event.x_root, event.y_root)
    finally:
        menu.grab_release()


# ---------------- FARE OLAYLARI ----------------

etiket.bind("<ButtonPress-1>", fareyi_baslat)
etiket.bind("<B1-Motion>", fareyi_surukle)
etiket.bind("<ButtonRelease-1>", fareyi_birak)
etiket.bind("<Button-3>", menu_ac)


# ---------------- PROGRAMI BAŞLAT ----------------

rastgele_davranis()
uyku_kontrol()

pencere.mainloop()
