#!/usr/bin/env python3
"""Konya Barosu ilan tahtası takibi.

Günde bir kez ilan tahtasının ilk sayfasını okur ve yalnızca işveren ilanlarını
(avukat ya da hukuk bürosunun eleman aradığı ilanları) bildirir. İş arayanların
ilanları ve gider ortağı ilanları hiçbir yerde gösterilmez, bilgileri saklanmaz.

Yapay zeka analizi (23 Aralık 2026'dan beri): İlanları kelime kuralları değil, bilgisayarda
yerel olarak çalışan bir dil modeli değerlendirir (Ayarlar.json'daki "yapay_zeka"; varsayılan
kurulum MLX ile Qwen3.6-27B). Model her yeni ilan için türü (işveren, iş arayan, gider ortağı),
işveren ilanlarında Ayarlar.json'daki profile göre uygunluğu (uygun, belki, uygun değil), tek
cümlelik gerekçeyi, kısa bir özeti ve ilandaki şartları verir. Model internete çıkmaz: ağırlıklar
diskteki Hugging Face önbelleğinden, sabitlenmiş sürümüyle ve çevrimdışı kipte yüklenir. Model
ayrı bir Python'da (ModelOrtami) alt süreç olarak çalışır; bu betiğin kendisi yine yalnızca
Python'un kendi kütüphanesini kullanır. Model bir ilanı değerlendiremezse o ilan görülmemiş
sayılır ve kontrol TEKRAR_DENEME_DK dakika sonra yeniden denenir; 05.00'ten HATA_BILDIRIM_SAAT
saat sonra hâlâ değerlendirilemeyen ilan kalırsa mesaj onlarsız gider, sayıları mesajda yazılır
ve ertesi gün yeniden denenir.

Betik macOS'ta ve Linux'ta çalışır. Sistemler arasındaki fark yalnızca zamanlayıcı
(macOS'ta launchd, Linux'ta systemd), masaüstü bildirimi ve Chrome'un yeridir.

Sayfa, sitenin herkese açık arayüzü üzerinden başsız (headless) Chrome ile açılır.
Betik ilan tahtasına yalnızca bakar: ilan vermez, ilan silmez, form göndermez.

Bildirim üç yere gider: masaüstü bildirimi (kısa), İşBulma'daki kayıt dosyası ve
Ayarlar.json'da numara varsa kullanıcının kendine WhatsApp mesajı.

WhatsApp mesajı (20 Aralık 2026'dan beri) WhatsApp uygulaması açılmadan, ekranda pencere
açmayan başsız (headless) bir Chrome'da WhatsApp Web üzerinden gönderilir. Chrome, ağ
portu açmadan bir boru (pipe) üzerinden yönetilir; tuş olayları doğrudan sayfaya gider.
Bu yüzden macOS'ta Erişilebilirlik ve Otomasyon izni gerekmez, bilgisayarın boşta kalması
beklenmez ve mesaj bilgisayar kullanılırken ya da ekran kilitliyken de kullanıcının işini
bölmeden gider.
WhatsApp Web oturumu bu klasördeki WhatsAppProfili adlı ayrı Chrome profilinde saklanır;
kullanıcının kendi Chrome'una dokunulmaz. Oturum ilk seferde (ya da telefondan "Bağlı
cihazlar" listesinden çıkarılırsa) bir kez, QR kodu telefonla okutularak kurulur
(--whatsapp-bagla). QR kodu ekranda açılan bir pencerede gösterilir; ekran yoksa (ekransız
Linux) ya da --terminal verilirse pencere açılmaz, QR kodu terminale çizilir. Oturum yokken
betik WhatsApp'ı saatte bir dener ve durumu günde bir kez masaüstü bildirimiyle haber verir.
Enter'dan sonra mesajın yazı kutusundan çıkıp sohbette saat simgesi olmadan (sunucuya
ulaşmış olarak) göründüğüne bakılır; mesaj kutuda duruyorsa gönderildi sayılmaz ve
yeniden denenir. Mesaj gittikten sonra sohbet okunmadı olarak işaretlenir, böylece
telefonda sohbetin yanında yeşil nokta görünür.

Hazır mesaj (23 Aralık 2026'dan beri): Ayarlar.json'da "hazir_mesaj" varsa mesajdaki her
işveren ilanının altına, ilanı verene gönderilecek hazır bir mesaj eklenir. İlanda cep
telefonu varsa bu bir wa.me bağlantısıdır: telefonda dokununca ilanı verenin sohbeti mesaj
yazı kutusunda hazır olarak açılır, gönder düğmesine kullanıcı kendisi basar. Cep telefonu
yoksa e-posta adresi ve aynı metin yazılır, kullanıcı elle gönderir. Aynı cep telefonuna ya
da e-postaya ikinci kez hazır mesaj verilmez; verilenler BaglantiVerilenler.json'da tutulur.
whatsapp_gonder() yalnızca Ayarlar.json'daki kendi numaraya gönderir, başka bir numara
verilirse Chrome'u hiç açmaz.

Otomatik başvuru (isteğe bağlı, varsayılan olarak kapalı): Ayarlar.json'da "otomatik_basvuru"
"hepsi" ya da "uygunlar" ise hazır mesaj, cep telefonu olan işveren ilanlarında ilanı verene
betik tarafından WhatsApp'tan gönderilir ("uygunlar": yalnızca modelin uygun ya da belki
dediği ilanlar). Her numaraya en fazla bir kez, yalnızca hafta içi BASVURU_SAATLERI arasında,
her başlatmada en fazla bir tane (yani aralarında en az 15 dakika) ve günde en fazla
GUNLUK_BASVURU_SINIRI mesaj gönderilir. Gönderilen her başvuru kullanıcıya kendi sohbetinde
bildirilir. Gönderilemeyen başvuru (numara WhatsApp'ta yoksa hemen, başka bir hatada
BASVURU_DENEME_SINIRI denemeden sonra) bırakılır ve kullanıcıya elle göndermesi için wa.me
bağlantısıyla bildirilir. basvuru_gonder() yalnızca bu sıradaki numaralara gönderir.

Zamanlama (16 Aralık 2026'da yeniden düzenlendi): macOS'ta launchd, Linux'ta systemd
zamanlayıcısı bu betiği saat 05.00'te, açılışta ve ayrıca her 15 dakikada bir başlatır.
Her başlatmada betik yalnızca yapılacak bir iş olup olmadığına bakar; yoksa bir saniyeden
kısa sürede çıkar.
- Günün kontrolü 05.00'ten sonra bir kez yapılır. Ağ yoksa (bilgisayar uykudan yeni uyanmışsa)
  Chrome hiç açılmaz, 15 dakika sonra yeniden bakılır. Sayfa okunamazsa TEKRAR_DENEME_DK
  dakika sonra yeniden denenir; böylece başarısız bir gün ertesi sabaha kalmaz.
- Gönderilmemiş WhatsApp mesajı varsa her başlatmada bir kez gönderilmeye çalışılır;
  gönderilemezse bir sonraki başlatmada yeniden denenir. Uzun süre açık kalan süreç
  olmadığı için betik güncellemeleri bir sonraki başlatmada kendiliğinden geçerli olur.
Bilgisayar birkaç gün kapalı kalsa da ilk sayfa yaklaşık dört günlük ilanı tuttuğu için
ilan kaçmaz.

Elle çalıştırma:            python3 BaroIlanTakibi.py --simdi
WhatsApp Web'i bağlama:     python3 BaroIlanTakibi.py --whatsapp-bagla
QR kodunu terminale çizme:  python3 BaroIlanTakibi.py --whatsapp-bagla --terminal
Kendine deneme mesajı:      python3 BaroIlanTakibi.py --whatsapp-dene
"""
import argparse
import fcntl
import hashlib
import html
import json
import os
import plistlib
import re
import select
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import traceback
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import quote

URL = "https://www.konyabarosu.org.tr/iletisim/ilantahtasi/"
MAC = sys.platform == "darwin"
LINUX = sys.platform.startswith("linux")
KONTROL_SAATI = 5
TEKRAR_DENEME_DK = 45   # sayfa okunamazsa bir sonraki deneme en erken bu kadar sonra
HATA_BILDIRIM_SAAT = 3  # kontrol 05.00'ten bu kadar saat sonra hâlâ yapılamadıysa haber verilir
EN_FAZLA_ILAN = 10

WHATSAPP_WEB = "https://web.whatsapp.com/"
SOHBET_SURESI_SN = 180     # WhatsApp Web'in açılıp sohbeti göstermesi için en fazla
GONDERIM_SURESI_SN = 90    # Enter'dan sonra mesajın sunucuya ulaşması için en fazla
BAGLA_SURESI_DK = 10       # QR kodunun okutulması için beklenen süre
ESITLEME_SURESI_DK = 10    # QR okutulduktan sonra ilk eşitlemeye tanınan ek süre
BAGLANDI_BEKLEME_SN = 60   # sohbet listesi göründükten sonra pencerenin açık kalacağı süre
OTURUM_YOK_BEKLEME_DK = 60  # oturum yokken WhatsApp bu kadar dakikada bir denenir
BASVURU_SAATLERI = (9, 18)   # otomatik başvuru hafta içi bu saatler arasında gönderilir
GUNLUK_BASVURU_SINIRI = 5    # bir günde gönderilecek en fazla otomatik başvuru
BASVURU_DENEME_SINIRI = 3    # gönderilemeyen başvuru bu kadar denemeden sonra bırakılır
BASVURU_KAPSAMLARI = ("hepsi", "uygunlar")
OTURUM_YOK = "WhatsApp Web oturumu açık değil (QR kodu bir kez telefonla okutulmalı)"
GITMEDI = "Enter'a basıldı ama mesaj gitmedi, WhatsApp Web'in yazı kutusunda duruyor"
NUMARA_YOK = "numara WhatsApp'ta kayıtlı değil"

KLASOR = Path(__file__).resolve().parent
DURUM = KLASOR / "Durum.json"
AYARLAR = KLASOR / "Ayarlar.json"
SON_MESAJ = KLASOR / "SonMesaj.txt"
KILIT = KLASOR / "Kilit"
BAGLANTI_VERILENLER = KLASOR / "BaglantiVerilenler.json"  # hazır mesaj verilen iletişimler
WHATSAPP_PROFILI = KLASOR / "WhatsAppProfili"  # yalnızca WhatsApp Web oturumu için ayrı profil
BAGLA_KOMUTU = f'python3 "{Path(__file__).resolve()}" --whatsapp-bagla'
MODEL_PYTHON = KLASOR / "ModelOrtami" / "bin" / "python"  # yapay_zeka.python verilmezse
MODEL_YUKLEME_SN = 600   # modelin yüklenip ilk yanıtı vermesi için en fazla
ILAN_ANALIZ_SN = 300     # bir ilanın değerlendirilmesi için en fazla (genellikle 1 dakika)

# ---------------------------------------------------------------- yapay zeka analizi
# İlanları yerel bir dil modeli değerlendirir. Model, Ayarlar.json'daki "yapay_zeka" ayarıyla
# seçilir; ayrı bir Python'da (varsayılan: bu klasördeki ModelOrtami) "--analiz" ile çalışan bu
# betiğin kendisi tarafından yüklenir. Ana süreç isteği alt sürecin standart girdisine yazar ve
# her ilanın yanıtını geldikçe okur; yanıtların denetimi ana süreçte yapılır. Böylece model
# takılırsa ya da çökerse o ana kadar değerlendirilen ilanlar kaybolmaz.
#
# Talimattaki {profil}, Ayarlar.json'daki "yapay_zeka.profil" metniyle değiştirilir. Profil
# kişisel bilgi içerdiği için betikte değil ayar dosyasında durur. Talimat 23 Aralık 2026'da
# Gemma 4 26B ve Qwen3.6-27B ile 14 kayıtlı işveren ilanı, ilan tahtasındaki 15 güncel ilan ve
# yanıltıcı ifadeli 10 uydurma ilan üzerinde denendi; iki model de türlerin hepsini doğru buldu.

TALIMAT = """Konya Barosu'nun ilan tahtasındaki ilanları inceliyorsun. Her ilan için yalnızca bir JSON nesnesi döndür, başka hiçbir şey yazma.

İlanları kimin için incelediğin:
{profil}

Konya'nın merkez ilçeleri Selçuklu, Meram ve Karatay'dır. Kulu, Ereğli, Akşehir, Beyşehir, Seydişehir, Ilgın, Cihanbeyli, Karapınar, Çumra gibi diğer ilçeler merkez dışındadır.

Alanlar:
- "tur": "Isveren" (avukat ya da hukuk bürosu eleman arıyor), "Aday" (bir kişi kendisi için iş ya da staj yeri arıyor) ya da "GiderOrtagi" (ofis paylaşımı, gider ortaklığı, kiralık oda, devren ofis).
- "uygunluk": yalnızca Isveren ilanlarında "uygun", "belki" ya da "uygun_degil"; diğer türlerde null. Kararı ilanın istediklerini yukarıdaki kişiyle karşılaştırarak ver:
  * Avukat ya da stajyer avukat arayan ilan hukuk fakültesi mezuniyeti ister. Kişi mezun değilse ve ilan öğrenci kabul ettiğini açıkça söylemiyorsa "uygun_degil".
  * Mezuniyet istemeyen işler (kâtip, sekreter, büro personeli, icra takip, çağrı merkezi, asistan gibi) "uygun". İlan deneyim istiyorsa, süresi yazsın yazmasın, "belki".
  * Kişinin yaşadığı yerin dışındaki işler en fazla "belki".
  * Cinsiyet şartı kararı etkilemez; yalnızca "sartlar" alanına yazılır.
- "gerekce": uygunluk kararının tek cümlelik Türkçe gerekçesi. Diğer türlerde null.
- "ozet": Isveren ilanlarında kimin ne aradığını en fazla 20 kelimeyle anlatan Türkçe özet. Diğer türlerde null.
- "sartlar": ilandaki şartların kısa listesi (deneyim, cinsiyet, ilçe, yarı zamanlı, HMGS gibi). Şart yoksa boş liste.

Yalnızca ilanda yazanı kullan: ilanda olmayan bir şartı, ilçeyi ya da çalışma biçimini ekleme ve varsayma.

Örnek çıktı: {"tur": "Isveren", "uygunluk": "uygun", "gerekce": "...", "ozet": "...", "sartlar": ["..."]}"""

TURLER = ("Isveren", "Aday", "GiderOrtagi")
UYGUNLUK_SIRASI = {"uygun": 0, "belki": 1, "uygun_degil": 2}
UYGUNLUK_ADI = {"uygun": "Sana uygun", "belki": "Belki uygun", "uygun_degil": "Sana uygun değil"}


def ilan_metni(ilan):
    return (f'İlanı veren: {ilan.get("veren", "")}\nBaşlık: {ilan.get("baslik", "")}\n'
            f'İlan detayı: {ilan.get("detay", "") or "(detay yok)"}')


def json_nesnesi_bul(ham):
    # Yanıttaki "tur" anahtarı taşıyan son JSON nesnesi alınır; çevresindeki kod bloğu
    # işaretleri ya da fazladan yazılar yok sayılır.
    cozucu, bulunan = json.JSONDecoder(), None
    for i, ch in enumerate(ham or ""):
        if ch == "{":
            try:
                nesne, _ = cozucu.raw_decode(ham[i:])
            except ValueError:
                continue
            if isinstance(nesne, dict) and "tur" in nesne:
                bulunan = nesne
    return bulunan


def analiz_dogrula(s):
    """Modelin yanıtını denetler; geçersizse None döner. İşveren dışındaki ilanlarda yalnızca
    tür tutulur: iş arayanların ve gider ortaklarının ilanlarından hiçbir bilgi saklanmaz."""
    if not isinstance(s, dict) or s.get("tur") not in TURLER:
        return None
    if s["tur"] != "Isveren":
        return {"tur": s["tur"]}
    if s.get("uygunluk") not in UYGUNLUK_SIRASI:
        return None
    yazi = lambda v: re.sub(r"\s+", " ", v).strip() if isinstance(v, str) else ""
    sartlar = s.get("sartlar") if isinstance(s.get("sartlar"), list) else []
    return {"tur": "Isveren", "uygunluk": s["uygunluk"], "gerekce": yazi(s.get("gerekce")),
            "ozet": yazi(s.get("ozet")), "sartlar": [yazi(x) for x in sartlar if yazi(x)][:8]}


def analiz_calistir():
    """--analiz: modelin Python'unda çalışır. İsteği (model, sürüm, talimat, ilanlar) standart
    girdiden okur ve her ilan için modelin ham yanıtını bir JSON satırı olarak standart çıktıya
    yazar. Model kütüphanesinin yazdıkları (yükleme çubuğu gibi) standart hataya gider."""
    cikti, sys.stdout = sys.stdout, sys.stderr
    istek = json.load(sys.stdin)
    from mlx_lm import generate, load
    from mlx_lm.sample_utils import make_sampler

    model, tokenizer = load(istek["model"], revision=istek.get("surum") or None)
    sampler = make_sampler(temp=0.0)  # aynı ilana her seferinde aynı yanıt
    cikti.write(json.dumps({"yuklendi": True}) + "\n")
    cikti.flush()
    for ilan in istek["ilanlar"]:
        mesajlar = [{"role": "system", "content": istek["talimat"]},
                    {"role": "user", "content": ilan_metni(ilan)}]
        # Düşünme kapalıdır: model doğrudan JSON yanıtını yazar.
        prompt = tokenizer.apply_chat_template(mesajlar, add_generation_prompt=True,
                                               enable_thinking=False)
        ham = generate(model, tokenizer, prompt=prompt, max_tokens=500, sampler=sampler)
        cikti.write(json.dumps({"anahtar": ilan["anahtar"], "ham": ham}, ensure_ascii=False)
                    + "\n")
        cikti.flush()
    return 0


def ilanlari_analiz_et(ilanlar, ayarlar):
    """İlanları yapay zekaya değerlendirtir ve (sonuçlar, hata) döndürür. Sonuçlar ilan anahtarından
    analize giden bir sözlüktür; değerlendirilemeyen ilan sözlükte yer almaz ve hata nedenini
    anlatır. Bütün ilanlar değerlendirildiyse hata None olur."""
    if not ilanlar:
        return {}, None
    yz = ayarlar.get("yapay_zeka") or {}
    profil, model = (yz.get("profil") or "").strip(), (yz.get("model") or "").strip()
    python = yz.get("python") or str(MODEL_PYTHON)
    if not (profil and model):
        return {}, "Ayarlar.json'daki yapay_zeka ayarı eksik (model ve profil gerekir)"
    if not os.access(python, os.X_OK):
        return {}, f"modelin Python'u bulunamadı ({python})"
    istek = {"model": model, "surum": yz.get("surum"), "talimat": TALIMAT.replace("{profil}", profil),
             "ilanlar": [{k: x.get(k, "") for k in ("anahtar", "veren", "baslik", "detay")}
                         for x in ilanlar]}
    # Model internete çıkmaz: ağırlıklar yalnızca diskteki önbellekten okunur.
    ortam = dict(os.environ, HF_HUB_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1",
                 TOKENIZERS_PARALLELISM="false")
    sonuclar, hata = {}, None
    with tempfile.TemporaryFile() as girdi, tempfile.TemporaryFile() as hatalar:
        girdi.write(json.dumps(istek, ensure_ascii=False).encode())
        girdi.seek(0)
        try:
            p = subprocess.Popen([python, "-I", "-B", str(Path(__file__).resolve()), "--analiz"],
                                 stdin=girdi, stdout=subprocess.PIPE, stderr=hatalar, env=ortam,
                                 start_new_session=True)
        except OSError as e:
            return {}, f"model başlatılamadı ({e})"
        tampon, bitis = b"", time.time() + MODEL_YUKLEME_SN
        try:
            while True:
                kalan = bitis - time.time()
                if kalan <= 0:
                    hata = "model zamanında yanıt vermedi"
                    break
                if not select.select([p.stdout], [], [], kalan)[0]:
                    continue
                parca = os.read(p.stdout.fileno(), 1 << 16)
                if not parca:
                    break  # alt süreç bitti ya da çöktü
                tampon += parca
                while b"\n" in tampon:
                    satir, _, tampon = tampon.partition(b"\n")
                    try:
                        v = json.loads(satir)
                    except ValueError:
                        continue
                    if not isinstance(v, dict):
                        continue
                    bitis = time.time() + ILAN_ANALIZ_SN
                    s = analiz_dogrula(json_nesnesi_bul(v.get("ham"))) if "anahtar" in v else None
                    if s:
                        sonuclar[v["anahtar"]] = s
            if hata is None:
                try:
                    p.wait(timeout=60)
                except subprocess.TimeoutExpired:
                    pass
                if p.returncode:
                    hatalar.seek(0)
                    son = [x for x in hatalar.read().decode("utf-8", "replace").splitlines()
                           if x.strip()]
                    hata = f"model hata verdi ({son[-1].strip()[:300] if son else p.returncode})"
        finally:
            # Model işini bitirmiş olsa da süreç grubunda kalan varsa kapatılır.
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except (PermissionError, ProcessLookupError):
                pass
            p.wait()
            p.stdout.close()
    eksik = sum(1 for x in ilanlar if x["anahtar"] not in sonuclar)
    if eksik and hata is None:
        hata = f"{eksik} ilanın yanıtı okunamadı"
    return sonuclar, hata

# ---------------------------------------------------------------- sayfayı okuma


def temiz(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def gizli_mi(oznitelikler):
    # Angular, gizlediği öğeye "ng-hide" sınıfını ekler; öznitelik adı değil sınıf kontrol edilir.
    m = re.search(r'class="([^"]*)"', oznitelikler)
    return bool(m) and re.search(r"\bng-hide\b", m.group(1)) is not None


def site_erisilebilir_mi():
    # Chrome'u açmadan önce sayfanın kendisine (yaklaşık 10 KB) tek bir istek atılır.
    # Bilgisayar uykudan yeni uyandığında ağ henüz hazır olmayabilir; bu durumda Chrome boşuna
    # açılmaz, bir sonraki başlatmada yeniden bakılır.
    try:
        istek = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(istek, timeout=15) as yanit:
            return yanit.status == 200
    except Exception:
        return False


def chrome_calistir(profil, sure_ms, zaman_asimi):
    # Chrome kendi alt süreçlerini açtığı için ayrı bir süreç grubunda başlatılır;
    # takılırsa grubun tamamı kapatılır, geride süreç kalmaz.
    #
    # Çıktı boru (pipe) yerine geçici bir dosyaya yazılır. Boru kullanıldığında Chrome
    # kapandıktan sonra boruyu açık tutan bir yardımcı süreç kalırsa okuma hiç bitmiyor
    # ve zaman aşımına düşülüyordu (15 Aralık 2026). Dosyada yalnızca Chrome'un ana
    # sürecinin bitmesi beklenir.
    chrome_denetle()
    with tempfile.TemporaryFile(mode="w+", encoding="utf-8", errors="replace") as cikti:
        p = subprocess.Popen(
            # Resimler ve Chrome'un arka plan hizmetleri kapalıdır: ilanlar yine okunur,
            # okuma daha kısa sürer ve daha az işlemci kullanır.
            [CHROME, "--headless=new", "--disable-gpu", "--no-first-run",
             "--blink-settings=imagesEnabled=false", "--disable-extensions", "--mute-audio",
             "--disable-background-networking", "--disable-component-update", "--disable-sync",
             "--no-default-browser-check", "--disable-breakpad",
             f"--user-data-dir={profil}", f"--virtual-time-budget={sure_ms}",
             "--dump-dom", URL],
            stdout=cikti, stderr=subprocess.DEVNULL, start_new_session=True,
        )
        try:
            p.wait(timeout=zaman_asimi)
        except subprocess.TimeoutExpired:
            pass
        finally:
            # Ana süreç bitmiş olsa da grupta kalan süreç varsa kapatılır. macOS, grubun
            # lideri bitmiş (zombi) ve grupta başka süreç kalmamışsa "Operation not
            # permitted" verir; 15 Aralık'taki çökme buydu. Bu durumda kapatılacak bir
            # şey kalmamıştır, hata yok sayılır.
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except (PermissionError, ProcessLookupError):
                pass
            try:
                p.wait(timeout=10)
            except subprocess.TimeoutExpired:
                pass
        cikti.seek(0)
        return cikti.read()


def sayfayi_al(deneme=2):
    for i in range(deneme):
        profil = tempfile.mkdtemp(prefix="BaroChrome")
        try:
            dom = chrome_calistir(profil, 20000 + i * 10000, 75 + i * 15)
        finally:
            shutil.rmtree(profil, ignore_errors=True)
        if 'ng-repeat="ilan in IlanListesi"' in dom and "fa-calendar" in dom:
            return dom
        if i + 1 < deneme:
            time.sleep(20)
    raise RuntimeError("ilan listesi okunamadı (site yanıt vermedi ya da sayfa değişmiş olabilir)")


def alan(blok, ad):
    m = re.search(re.escape(ad) + r"\s*</th>\s*<td([^>]*)>(.*?)</td>", blok, flags=re.S)
    if not m or gizli_mi(m.group(1)):
        return ""  # gizli (üye girişi gerektiren) alan okunmaz
    return temiz(m.group(2))


def ilanlari_ayir(dom):
    ilanlar = []
    for b in re.split(r'ng-repeat="ilan in IlanListesi"', dom)[1:]:
        bas = re.search(r'class="ng-binding">\s*<span[^>]*>.*?</span>(.*?)</div>', b, flags=re.S)
        tarih = re.search(r'fa-calendar"></i>&nbsp;([\d/]+)', b)
        uyari = re.search(r'<tr (ng-show="\(ilan\.ILAN_TURU_ID == 1[^"]*"[^>]*)>', b)
        uye_girisli = bool(uyari) and not gizli_mi(uyari.group(1))
        ust = temiz(bas.group(1)) if bas else ""
        veren, _, baslik = ust.partition(" / ")
        ilan = {
            "tarih": tarih.group(1).replace("/", ".") if tarih else "",
            "veren": veren.strip(),
            "baslik": baslik.strip(),
            "detay": "" if uye_girisli else alan(b, "İlan Detayı"),
            "telefon": "" if uye_girisli else alan(b, "Telefon"),
            "eposta": "" if uye_girisli else alan(b, "E-Posta"),
        }
        ilan["anahtar"] = hashlib.sha1(
            f'{ilan["tarih"]}|{ilan["veren"]}|{ilan["baslik"]}'.encode()).hexdigest()[:16]
        ilanlar.append(ilan)
    return ilanlar

# ---------------------------------------------------------------- hazır mesaj
# Hazır metin kişisel bilgi içerdiği için betikte değil Ayarlar.json'daki "hazir_mesaj"
# anahtarında durur; metindeki {ilan_basligi} ilanın başlığıyla değiştirilir. Anahtar yoksa
# hazır mesaj eklenmez ve ilan mesajı eskisi gibi oluşur.
#
# Bağlantı verilen ilanın cep telefonu da e-postası da BaglantiVerilenler.json'a yazılır;
# ikisinden biri sonraki bir ilanda yeniden görülürse o ilana hazır mesaj yerine kısa bir not
# konur. Böylece aynı büronun iki ilanından yalnızca ilkine hazır mesaj verilir. Kayıt ilanın
# anahtarıyla tutulur: WhatsApp mesajı gönderilemeyip ertesi günün mesajına yeniden giren ilan
# hazır mesajını kaybetmez.

# Türkiye cep telefonu: 5 ile başlayan 10 hane; önünde 0, 90 ya da +90 olabilir. Sabit hatlar
# ve eksik haneli numaralar eşleşmez.
CEP = re.compile(r"(?<![\d+])(?:\+?\s*90[\s.\-]*|0[\s.\-]*)?\(?\s*(5\d{2})\s*\)?[\s.\-]*"
                 r"(\d{3})[\s.\-]*(\d{2})[\s.\-]*(\d{2})(?!\d)")
EPOSTA = re.compile(r"[\w.+\-]+@[\w\-]+(?:\.[\w\-]+)+")


def iletisim_bul(ilan):
    """İlandaki cep telefonunu (90 ile başlayan 12 hane) ve e-postayı döndürür; önce ilgili
    alana, orada yoksa ilan detayına bakılır. Bulunamayan için boş metin döner."""
    cep = eposta = ""
    for metin in (ilan.get("telefon"), ilan.get("detay")):
        m = CEP.search(metin or "")
        if m:
            cep = "90" + "".join(m.groups())
            break
    for metin in (ilan.get("eposta"), ilan.get("detay")):
        m = EPOSTA.search(metin or "")
        if m:
            eposta = m.group(0).lower()
            break
    return cep, eposta


def hazir_metin(sablon, ilan):
    # Başlığın sonundaki nokta ve benzeri işaretler atılır, yoksa cümlenin ortasında kalırdı.
    baslik = re.sub(r"[\s.,;:!]+$", "", ilan.get("baslik") or "")
    return re.sub(r" {2,}", " ", sablon.replace("{ilan_basligi}", baslik)).strip()


def wa_baglantisi(cep, metin):
    # Metin tamamen kodlanır; nokta ve tire de kodlanır. WhatsApp bağlantının sonundaki noktayı
    # bağlantıya katmadığı için kodlanmasaydı metnin son noktası kaybolurdu.
    kod = quote(metin, safe="")
    for isaret, karsilik in ((".", "%2E"), ("-", "%2D"), ("_", "%5F"), ("~", "%7E")):
        kod = kod.replace(isaret, karsilik)
    return f"https://wa.me/{cep}?text={kod}"


def baglanti_kaydi_oku():
    kayit = oku_json(BAGLANTI_VERILENLER, {})
    kayit.setdefault("telefon", {})
    kayit.setdefault("eposta", {})
    return kayit


def basvuru_kapsaminda_mi(ilan, kapsam):
    if kapsam == "hepsi":
        return True
    return kapsam == "uygunlar" and uygunluk_sirasi(ilan) <= UYGUNLUK_SIRASI["belki"]


def hazir_mesaj_satirlari(ilan, sablon, kayit, kapsam, simdi):
    """İlanın altına konacak hazır mesaj satırlarını döndürür ve hazır mesaj verilen cep
    telefonunu ve e-postayı kayda ekler. Otomatik başvuru açıksa (kapsam) ve ilan kapsamdaysa
    cep telefonunun kaydına gönderilecek başvuru da eklenir. Kaydı diske main() yazar."""
    cep, eposta = iletisim_bul(ilan)
    hedefler = [(tur, deger) for tur, deger in (("telefon", cep), ("eposta", eposta)) if deger]
    if not hedefler:
        return ["Hazır mesaj yok: ilanda cep telefonu da e-posta da yok."]
    for tur, deger in hedefler:
        onceki = kayit[tur].get(deger)
        if onceki and onceki["anahtar"] != ilan["anahtar"]:
            ad = "numaraya" if tur == "telefon" else "e-postaya"
            return [f'Hazır mesaj yok: bu {ad} {onceki["tarih"]} tarihinde '
                    f'"{onceki["baslik"]}" ilanı için zaten verildi.']
    for tur, deger in hedefler:
        kayit[tur].setdefault(deger, {"anahtar": ilan["anahtar"], "tarih": f"{simdi:%d.%m.%Y}",
                                      "veren": ilan["veren"], "baslik": ilan["baslik"]})
    metin = hazir_metin(sablon, ilan)
    if cep and basvuru_kapsaminda_mi(ilan, kapsam):
        b = kayit["telefon"][cep].setdefault("basvuru", {"durum": "bekliyor", "deneme": 0,
                                                        "metin": metin})
        if b["durum"] == "bekliyor":
            bas, son = BASVURU_SAATLERI
            return [f"Otomatik başvuru: hazır mesaj hafta içi {bas:02d}.00-{son:02d}.00 arasında "
                    "bu numaraya WhatsApp'tan gönderilecek; gönderilince haber verilecek."]
        if b["durum"] == "gonderildi":
            return [f'Otomatik başvuru gönderildi ({b.get("zaman", "")}).']
        # Bırakılan ya da iptal edilen başvuru: bağlantı elle gönderim için verilir.
    if cep:
        return ["Hazır mesaj (dokun, sohbet mesajla açılır; gönder'e sen bas):",
                wa_baglantisi(cep, metin)]
    return [f"Hazır mesaj (cep telefonu yok, e-postayla elle gönder): {eposta}", metin]

# ---------------------------------------------------------------- mesaj


def uygunluk_sirasi(ilan):
    return UYGUNLUK_SIRASI.get((ilan.get("analiz") or {}).get("uygunluk"), len(UYGUNLUK_SIRASI))


def mesaj_olustur(liste, eksik, kacirma, simdi, hazir=None):
    # hazir verilirse (hazır metin, bağlantı kaydı, otomatik başvuru kapsamı) her ilanın
    # altına hazır mesaj eklenir.
    # eksik: yapay zekanın değerlendiremediği yeni ilan sayısı.
    satirlar = [f"*Konya Barosu ilan tahtası, {simdi:%d.%m.%Y}*"]
    if not liste:
        satirlar.append("Bugün yeni işveren ilanı yok.")
    else:
        liste = sorted(liste, key=uygunluk_sirasi)
        satirlar.append(f"Yeni işveren ilanı: {len(liste)}")
        for n, x in enumerate(liste[:EN_FAZLA_ILAN], 1):
            satirlar.append("")
            satirlar.append(f'{n}) *{x["veren"]}*: {x["baslik"]} ({x["tarih"]})')
            a = x.get("analiz")
            if a:
                satirlar.append(" ".join(v for v in (f'Durum: {UYGUNLUK_ADI[a["uygunluk"]]}.',
                                                     a.get("gerekce")) if v))
                if a.get("ozet"):
                    satirlar.append(f'Özet: {a["ozet"]}')
                if a.get("sartlar"):
                    satirlar.append("Şartlar: " + ", ".join(a["sartlar"]))
            elif x.get("detay"):
                # Yapay zeka analizinden önce kaydedilmiş ilan: ilan metni kısaltılarak yazılır.
                d = x["detay"]
                satirlar.append(d if len(d) <= 220 else d[:217].rstrip() + "...")
            iletisim = " / ".join(v for v in (x["telefon"], x["eposta"]) if v)
            if iletisim:
                satirlar.append(f"İletişim: {iletisim}")
            if hazir:
                satirlar += hazir_mesaj_satirlari(x, *hazir, simdi)
        kalan = liste[EN_FAZLA_ILAN:]
        if kalan and hazir:
            # Her ilana hazır mesaj verilebilsin diye ilk EN_FAZLA_ILAN ilandan sonrakiler de
            # ayrıntısız olarak yazılır.
            satirlar.append(f"\nDiğer {len(kalan)} ilan (ayrıntıları ilan tahtasında):")
            for n, x in enumerate(kalan, EN_FAZLA_ILAN + 1):
                satirlar.append("")
                satirlar.append(f'{n}) *{x["veren"]}*: {x["baslik"]} ({x["tarih"]})')
                satirlar += hazir_mesaj_satirlari(x, *hazir, simdi)
        elif kalan:
            satirlar.append(f"\nVe {len(kalan)} ilan daha; ilan tahtasına bakılmalı.")
    if eksik:
        satirlar.append(f"\nNot: {eksik} yeni ilan yapay zekayla değerlendirilemedi; yarın "
                        "yeniden denenecek. O zamana kadar ilan tahtasına elle bakılabilir.")
    if kacirma:
        satirlar.append("\nUyarı: Son kontrolden beri 15'ten fazla ilan gelmiş olabilir; "
                        "ilan tahtasının 2. sayfasına elle bakılmalı.")
    satirlar.append(f"\nİlan tahtası: {URL}")
    return "\n".join(satirlar)

# ---------------------------------------------------------------- bildirim kanalları


def osascript(betik, zaman_asimi=60):
    try:
        r = subprocess.run(["osascript", "-e", betik], capture_output=True, text=True,
                           timeout=zaman_asimi)
        return r.returncode, r.stdout.strip(), r.stderr.strip()
    except subprocess.TimeoutExpired:
        return 1, "", "zaman aşımı"


def bildirim(baslik, mesaj):
    # macOS'ta Mac bildirimi, Linux'ta masaüstü bildirimi (notify-send) gösterilir. Ekran ya da
    # bildirim servisi yoksa (örneğin ekransız bir Linux'ta) bildirim sessizce atlanır; aynı
    # bilgi günlükte ve WhatsApp mesajında zaten bulunur.
    if MAC:
        guvenli = lambda s: s.replace("\\", "").replace('"', "'")
        osascript(f'display notification "{guvenli(mesaj)}" with title "{guvenli(baslik)}"')
    elif shutil.which("notify-send"):
        try:
            subprocess.run(["notify-send", "--app-name=Baro ilan tahtası", baslik, mesaj],
                           capture_output=True, timeout=15)
        except (OSError, subprocess.TimeoutExpired):
            pass

# ---------------------------------------------------------------- Chrome denetimi


def chrome_bul():
    # CHROME_YOLU ortam değişkeni verilmişse o kullanılır. Yoksa macOS'ta uygulamanın içindeki
    # çalıştırılabilir dosya, Linux'ta PATH'teki ya da bilinen yerlerdeki Google Chrome veya
    # Chromium aranır. Hiçbiri bulunamazsa ilk aday döner; Chrome açılmadan önce
    # chrome_denetle() anlaşılır bir hata verir.
    if os.environ.get("CHROME_YOLU"):
        return os.environ["CHROME_YOLU"]
    if MAC:
        adaylar = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                   "/Applications/Chromium.app/Contents/MacOS/Chromium"]
    else:
        adaylar = [shutil.which(ad) for ad in ("google-chrome", "google-chrome-stable",
                                               "chromium", "chromium-browser")]
        adaylar = [a for a in adaylar if a] + ["/usr/bin/google-chrome", "/usr/bin/chromium",
                                               "/usr/bin/chromium-browser", "/snap/bin/chromium"]
    return next((a for a in adaylar if os.access(a, os.X_OK)), adaylar[0])


CHROME = chrome_bul()


def chrome_denetle():
    if not os.access(CHROME, os.X_OK):
        raise FileNotFoundError(f"Google Chrome ya da Chromium bulunamadı ({CHROME}); kurun ya "
                                "da CHROME_YOLU ortam değişkeniyle tam yolunu verin")


def chrome_surumu():
    try:
        if MAC:
            with open(Path(CHROME).parents[1] / "Info.plist", "rb") as f:
                return plistlib.load(f)["CFBundleShortVersionString"].split(".")[0]
        r = subprocess.run([CHROME, "--version"], capture_output=True, text=True, timeout=30)
        m = re.search(r"(\d+)\.\d+", r.stdout)
        if m:
            return m.group(1)
    except (OSError, KeyError, ValueError, plistlib.InvalidFileException,
            subprocess.TimeoutExpired):
        pass
    return "150"


def chrome_kullanici_araci():
    # Başsız Chrome kendini "HeadlessChrome" olarak tanıtır; WhatsApp Web'e normal Chrome
    # gibi görünmesi için tarayıcı kimliği sürüm numarasıyla birlikte elle verilir. Görünür
    # pencerede de aynı kimlik kullanılır, böylece bağlanan cihaz her iki kipte aynı görünür.
    # Kimlik bağlanan cihazın adını belirlediği için macOS'taki metin değiştirilmemelidir.
    sistem = "Macintosh; Intel Mac OS X 10_15_7" if MAC else "X11; Linux x86_64"
    return (f"Mozilla/5.0 ({sistem}) AppleWebKit/537.36 "
            f"(KHTML, like Gecko) Chrome/{chrome_surumu()}.0.0.0 Safari/537.36")


class Chrome:
    """Chrome'u DevTools protokolüyle, ağ portu açmadan iki boru (pipe) üzerinden yönetir.

    --remote-debugging-pipe ile Chrome komutları 3 numaralı dosya tanıtıcısından okur,
    yanıtları 4 numaralıya yazar; her ileti NUL karakteriyle biten bir JSON'dur. Port
    açılmadığı için bilgisayardaki başka bir program bu Chrome'a, dolayısıyla WhatsApp oturumuna
    bağlanamaz. Yalnızca Python'un kendi kütüphanesi kullanılır, ek paket gerekmez.
    Tuş ve fare olayları işletim sistemine değil doğrudan sayfaya gider; bu yüzden
    Erişilebilirlik izni gerekmez ve kullanıcının o an yazdığı yere hiçbir şey karışmaz.
    """

    def __init__(self, profil, gorunur=False, adres="about:blank"):
        chrome_denetle()
        profil.mkdir(mode=0o700, exist_ok=True)
        os.chmod(profil, 0o700)  # oturum bilgileri yalnızca bu kullanıcı tarafından okunur
        cr_oku, biz_yaz = os.pipe()
        biz_oku, cr_yaz = os.pipe()
        # Chrome'un uçları 3 ve 4 numaraya taşınacağı için önce 10'dan büyük numaralara
        # alınır; aksi halde os.pipe()'ın verdiği numara 3 ya da 4 olursa çakışırdı.
        yuksek = []
        for f in (cr_oku, cr_yaz):
            h = fcntl.fcntl(f, fcntl.F_DUPFD, 10)
            os.set_inheritable(h, False)
            os.close(f)
            yuksek.append(h)
        # macOS'ta anahtar zinciri, Linux'ta GNOME/KDE anahtarlığı sorulmaz; ikisi de ekranda
        # parola penceresi açabilirdi.
        anahtarlik = "--use-mock-keychain" if MAC else "--password-store=basic"
        arg = [CHROME, "--remote-debugging-pipe", f"--user-data-dir={profil}",
               "--no-first-run", "--no-default-browser-check", anahtarlik,
               "--deny-permission-prompts", "--disable-extensions", "--disable-sync",
               "--disable-blink-features=AutomationControlled", "--disable-breakpad",
               f"--user-agent={chrome_kullanici_araci()}"]
        if gorunur:
            arg += ["--window-size=1100,820", f"--app={adres}"]
        else:
            arg += ["--headless=new", "--window-size=1280,900", "--mute-audio", adres]
        eylemler = [(os.POSIX_SPAWN_OPEN, 0, os.devnull, os.O_RDONLY, 0),
                    (os.POSIX_SPAWN_OPEN, 1, os.devnull, os.O_WRONLY, 0),
                    (os.POSIX_SPAWN_OPEN, 2, os.devnull, os.O_WRONLY, 0),
                    (os.POSIX_SPAWN_DUP2, yuksek[0], 3),
                    (os.POSIX_SPAWN_DUP2, yuksek[1], 4)]
        try:
            # Ayrı süreç grubunda başlatılır; kapanışta grubun tamamı kapatılır, geride
            # Chrome süreci kalmaz.
            self.pid = os.posix_spawn(CHROME, arg, dict(os.environ), file_actions=eylemler,
                                      setpgroup=0)
        except OSError:
            for f in (biz_yaz, biz_oku):
                os.close(f)
            raise
        finally:
            for h in yuksek:
                os.close(h)
        self.yaz, self.oku = biz_yaz, biz_oku
        self.tampon = b""
        self.no = 0
        self.oturum = None

    def _ileti_oku(self, bitis):
        while b"\0" not in self.tampon:
            kalan = bitis - time.time()
            if kalan <= 0:
                raise TimeoutError("Chrome yanıt vermedi")
            if select.select([self.oku], [], [], kalan)[0]:
                parca = os.read(self.oku, 1 << 20)
                if not parca:
                    raise ConnectionError("Chrome kapandı")
                self.tampon += parca
        ham, _, self.tampon = self.tampon.partition(b"\0")
        return json.loads(ham)

    def komut(self, yontem, params=None, sayfaya=True, sure=30):
        self.no += 1
        ileti = {"id": self.no, "method": yontem, "params": params or {}}
        if sayfaya and self.oturum:
            ileti["sessionId"] = self.oturum
        veri = json.dumps(ileti).encode() + b"\0"
        while veri:
            veri = veri[os.write(self.yaz, veri):]
        bitis = time.time() + sure
        while True:
            yanit = self._ileti_oku(bitis)
            if yanit.get("id") == self.no:
                if "error" in yanit:
                    raise RuntimeError(f'{yontem}: {yanit["error"].get("message")}')
                return yanit.get("result", {})

    def sayfaya_baglan(self):
        bitis = time.time() + 20
        while True:
            hedefler = self.komut("Target.getTargets", sayfaya=False)["targetInfos"]
            sayfa = next((h for h in hedefler if h["type"] == "page"), None)
            if sayfa:
                break
            if time.time() > bitis:
                raise RuntimeError("Chrome'da sayfa açılmadı")
            time.sleep(0.5)
        self.oturum = self.komut("Target.attachToTarget",
                                 {"targetId": sayfa["targetId"], "flatten": True},
                                 sayfaya=False)["sessionId"]
        # Başsız pencere odakta sayılır; WhatsApp Web yazı kutusunu buna göre etkin tutar.
        self.komut("Emulation.setFocusEmulationEnabled", {"enabled": True})

    def js(self, ifade, sure=30):
        r = self.komut("Runtime.evaluate", {"expression": ifade, "returnByValue": True,
                                            "awaitPromise": True}, sure=sure)
        if "exceptionDetails" in r:
            raise RuntimeError(f'sayfa betiği hata verdi: {r["exceptionDetails"].get("text")}')
        return r.get("result", {}).get("value")

    def tus(self, ad, kod, metin=""):
        for tur in ("keyDown", "keyUp"):
            p = {"type": tur, "key": ad, "code": ad, "windowsVirtualKeyCode": kod,
                 "nativeVirtualKeyCode": kod}
            if tur == "keyDown" and metin:
                p["text"] = metin
            self.komut("Input.dispatchKeyEvent", p)

    def tikla(self, nokta, dugme="left"):
        x, y = nokta["x"], nokta["y"]
        self.komut("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": x, "y": y})
        for tur in ("mousePressed", "mouseReleased"):
            self.komut("Input.dispatchMouseEvent", {"type": tur, "x": x, "y": y,
                                                    "button": dugme, "clickCount": 1})

    def kapat(self):
        # Önce Chrome'dan kendisini kapatması istenir (profil düzgün kaydedilsin diye);
        # kapanmazsa süreç grubu zorla kapatılır.
        try:
            self.komut("Browser.close", sayfaya=False, sure=10)
        except Exception:
            pass
        bitis = time.time() + 15
        while time.time() < bitis:
            try:
                if os.waitpid(self.pid, os.WNOHANG)[0]:
                    break
            except ChildProcessError:
                break
            time.sleep(0.2)
        try:
            os.killpg(self.pid, signal.SIGKILL)
        except (PermissionError, ProcessLookupError):
            pass  # grupta kapatılacak süreç kalmamış
        try:
            os.waitpid(self.pid, 0)
        except ChildProcessError:
            pass
        for f in (self.yaz, self.oku):
            try:
                os.close(f)
            except OSError:
                pass

# ---------------------------------------------------------------- WhatsApp Web

# Sayfanın o anki durumunu tek seferde okur. Seçiciler WhatsApp Web'in yıllardır değişmeyen
# kimliklerine dayanır (#main, #pane-side, footer'daki yazı kutusu, gönderilen mesajlarda
# "true_" ile başlayan data-id, bekleyen mesajdaki saat simgesi msg-time).
DURUM_JS = r"""(() => {
  const q = s => document.querySelector(s);
  const yazi = e => e ? (e.innerText || '').replace(/[‎‏]/g, '').trim() : '';
  const kutu = q('#main footer [contenteditable="true"]')
            || q('footer [contenteditable="true"][role="textbox"]');
  const giden = [...document.querySelectorAll('#main [data-id^="true_"], #main .message-out')];
  const son = giden[giden.length - 1];
  const sonKimlik = son ? ((son.closest('[data-id]') || son).getAttribute('data-id') || '') : '';
  const pencere = q('[role="dialog"]') || q('[data-animate-modal-popup="true"]');
  const baslik = q('#main header span[dir="auto"][title]') || q('#main header span[dir="auto"]');
  let durum = 'yukleniyor';
  if (location.pathname.startsWith('/login') || q('[data-ref] canvas') || q('canvas[data-ref]')) {
    durum = 'giris';
  } else if (kutu) {
    durum = 'sohbet';
  } else if (q('#pane-side') || q('#side')) {
    durum = 'liste';
  }
  return {
    durum,
    kutu: kutu ? yazi(kutu) : null,
    son_giden: son ? yazi(son).slice(0, 600) : '',
    son_kimlik: sonKimlik,
    bekliyor: son ? !!son.querySelector('[data-icon="msg-time"], [aria-label*="Beklemede"], '
                                        + '[aria-label*="Pending"]') : false,
    pencere: yazi(pencere).slice(0, 200),
    baslik: baslik ? (baslik.getAttribute('title') || yazi(baslik)) : ''
  };
})()"""

KUTUYA_ODAKLAN_JS = r"""(() => {
  const k = document.querySelector('#main footer [contenteditable="true"]')
         || document.querySelector('footer [contenteditable="true"][role="textbox"]');
  if (!k) return false;
  k.focus();
  const s = getSelection();
  s.selectAllChildren(k);
  s.collapseToEnd();
  return true;
})()"""

GONDER_DUGMESI_JS = r"""(() => {
  const i = document.querySelector('#main footer [data-icon="wds-ic-send-filled"], '
                                   + '#main footer [data-icon="send"]');
  const b = (i && i.closest('button, [role="button"]'))
         || document.querySelector('#main footer button[aria-label="Gönder"], '
                                   + '#main footer button[aria-label="Send"]');
  if (!b) return null;
  const r = b.getBoundingClientRect();
  return r.width ? {x: r.x + r.width / 2, y: r.y + r.height / 2} : null;
})()"""

# Sohbet listesinde açık sohbetin satırı: önce seçili satır, bulunamazsa başlığı aynı olan.
SOHBET_SATIRI_JS = r"""((baslik) => {
  let e = document.querySelector('#pane-side [aria-selected="true"]');
  if (!e && baslik) {
    e = [...document.querySelectorAll('#pane-side span[title]')]
          .find(s => s.getAttribute('title') === baslik);
  }
  if (!e) return null;
  e.scrollIntoView({block: 'center'});
  const r = e.getBoundingClientRect();
  return r.width ? {x: r.x + r.width / 2, y: r.y + r.height / 2} : null;
})(%s)"""

# Açılan menüde adı birebir eşleşen öğe. Yalnızca tam adla aranır; böylece aynı menüdeki
# "Sohbeti sil" gibi öğelere yanlışlıkla basılamaz.
MENU_OGESI_JS = r"""((adlar) => {
  const ad = e => (e.innerText || '').replace(/[‎‏]/g, '').trim();
  const adaylar = [...document.querySelectorAll('li, [role="menuitem"], [role="button"]')]
                    .filter(e => e.offsetParent !== null && adlar.includes(ad(e)));
  const e = adaylar[adaylar.length - 1];
  if (!e) return null;
  const r = e.getBoundingClientRect();
  return r.width ? {x: r.x + r.width / 2, y: r.y + r.height / 2} : null;
})(%s)"""

OTURUM_ACIK_KALSIN_JS = r"""(() => {
  const k = document.querySelector('#auto-logout-toggle');
  if (k && !k.checked) { k.click(); return 'isaretlendi'; }
  return k ? 'zaten' : 'yok';
})()"""


def sade(s):
    # WhatsApp kalın yazı yıldızlarını biçime çevirir; karşılaştırma yıldızsız ve tek
    # boşluklu metin üzerinde yapılır.
    return re.sub(r"\s+", " ", (s or "").replace("*", "")).strip()


def okunmadi_isaretle(c, baslik):
    """Açık sohbeti okunmadı olarak işaretler ve kapatır.

    Kendi gönderdiğin mesaj WhatsApp'ta okunmuş sayıldığı için ne bildirim gelir ne de
    sayı çıkar. Okunmadı işareti sayesinde telefonda sohbetin yanında yeşil nokta görünür.
    İşaret, sohbet listesinde sağ tıklanınca açılan menüden konur; ardından sohbet Esc ile
    kapatılır. Mesaj zaten gitmiş olduğundan buradaki bir hata yalnızca günlüğe yazılır,
    mesaj yeniden gönderilmez.
    """
    try:
        satir = c.js(SOHBET_SATIRI_JS % json.dumps(baslik))
        if not satir:
            gunluk("Sohbet okunmadı olarak işaretlenemedi (sohbet listede bulunamadı); "
                   "mesaj yine de gönderildi")
            return
        c.tikla(satir, "right")
        time.sleep(1.5)
        oge = c.js(MENU_OGESI_JS % json.dumps(
            ["Okunmadı olarak işaretle", "Mark as unread", "Mark as Unread"], ensure_ascii=False))
        if not oge:
            c.tus("Escape", 27)
            gunluk("Sohbet okunmadı olarak işaretlenemedi (menüde öğe bulunamadı); "
                   "mesaj yine de gönderildi")
            return
        c.tikla(oge)
        time.sleep(2)
        c.tus("Escape", 27)  # sohbet açık kalırsa işaret kalkabilir
    except Exception as e:
        gunluk(f"Sohbet okunmadı olarak işaretlenemedi ({e}); mesaj yine de gönderildi")

# QR kodu kutusundaki tuvalden (canvas) kare ızgarasını okur. WhatsApp Web QR kodunu iki düz
# renkle ve kenar boşluğu olmadan çizer; sol üstteki konum işaretinin üst kenarı 7 kare
# genişliğinde olduğundan kare boyu oradan, kare sayısı da QR'ın genişliğinden bulunur.
# Bu yolla okunan ızgaranın WhatsApp'ın QR verisiyle birebir aynı olduğu 20 Aralık 2026'da
# macOS'un kendi QR okuyucusuyla doğrulandı.
QR_JS = r"""(() => {
  const kap = document.querySelector('[data-ref]');
  const c = kap && kap.querySelector('canvas');
  if (!c || !c.width) return null;
  const w = c.width, h = c.height;
  const p = c.getContext('2d').getImageData(0, 0, w, h).data;
  const koyu = (x, y) => { const i = (y * w + x) * 4;
                           return p[i + 3] > 128 && p[i] + p[i + 1] + p[i + 2] < 384; };
  let x0 = w, y0 = h, x1 = -1, y1 = -1;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (koyu(x, y)) {
    if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
  if (x1 < 0) return null;
  let k = 0;
  while (x0 + k <= x1 && koyu(x0 + k, y0)) k++;
  const n = Math.round((x1 - x0 + 1) / (k / 7));
  if (n < 21 || n % 4 !== 1) return null;
  const mx = (x1 - x0 + 1) / n, my = (y1 - y0 + 1) / n, satirlar = [];
  for (let i = 0; i < n; i++) {
    let s = '';
    for (let j = 0; j < n; j++)
      s += koyu(Math.floor(x0 + (j + 0.5) * mx), Math.floor(y0 + (i + 0.5) * my)) ? '1' : '0';
    satirlar.push(s);
  }
  return {ref: kap.getAttribute('data-ref'), satirlar};
})()"""


def qr_ciz(satirlar, kenar=4):
    """QR kodunu terminale yarım blok karakterleriyle çizer: her karakter iki kare satırını
    gösterir, böylece QR kare görünür ve 80 sütunluk bir terminale sığar. Renkler açıkça
    verilir (beyaz zemin, siyah kare); koyu temalı terminallerde de QR ters dönmez."""
    genislik = len(satirlar) + 2 * kenar
    bos = "0" * genislik
    izgara = ([bos] * kenar + ["0" * kenar + s + "0" * kenar for s in satirlar]
              + [bos] * kenar)
    if len(izgara) % 2:
        izgara.append(bos)
    karakter = {("1", "1"): "\u2588", ("1", "0"): "\u2580",
                ("0", "1"): "\u2584", ("0", "0"): " "}
    cikti = []
    for i in range(0, len(izgara), 2):
        cizgi = "".join(karakter[u, a] for u, a in zip(izgara[i], izgara[i + 1]))
        cikti.append("\033[30;107m" + cizgi + "\033[0m")
    return "\n".join(cikti)


def whatsapp_gonder(numara, metin):
    """Mesajı kullanıcının kendi numarasına gönderir. Başarılıysa None, değilse nedenini
    döndürür. Mesaj yalnızca Ayarlar.json'daki kendi numaraya gönderilir; başka bir numara
    verilirse Chrome hiç açılmaz. İlanı verenlere giden başvurular basvuru_gonder() ile gider.
    """
    kendi = re.sub(r"\D", "", str(oku_json(AYARLAR, {}).get("whatsapp_numara") or ""))
    if not kendi or re.sub(r"\D", "", str(numara)) != kendi:
        return ("gönderim durduruldu: numara Ayarlar.json'daki kendi numaran değil "
                "(ilanı verenlere yalnızca otomatik başvuru sırasındaki mesajlar gider)")
    return whatsapp_web_gonder(kendi, metin, okunmadi=True)


def basvuru_gonder(cep, metin):
    """Otomatik başvuruyu ilanı verene gönderir. Yalnızca otomatik_basvuru açıkken ve numara
    BaglantiVerilenler.json'da gönderilmeyi bekleyen bir başvuruya aitse gönderir; aksi halde
    Chrome hiç açılmaz. Başarılıysa None, değilse nedenini döndürür."""
    if oku_json(AYARLAR, {}).get("otomatik_basvuru") not in BASVURU_KAPSAMLARI:
        return "gönderim durduruldu: otomatik başvuru Ayarlar.json'da kapalı"
    b = baglanti_kaydi_oku()["telefon"].get(cep, {}).get("basvuru") or {}
    if (not re.fullmatch(r"905\d{9}", cep) or b.get("durum") != "bekliyor"
            or b.get("metin") != metin):
        return "gönderim durduruldu: numara gönderilmeyi bekleyen bir başvuruya ait değil"
    # İlanı verenin sohbeti okunmadı olarak işaretlenmez; o işaret yalnızca kendi sohbet içindir.
    return whatsapp_web_gonder(cep, metin, okunmadi=False)


def whatsapp_web_gonder(numara, metin, okunmadi):
    """Mesajı başsız Chrome'da WhatsApp Web üzerinden verilen numaraya gönderir. Doğrudan
    çağrılmaz; whatsapp_gonder() ve basvuru_gonder() numarayı denetledikten sonra çağırır.

    Ekranda pencere açılmaz, WhatsApp uygulaması açılmaz, kullanıcının işi bölünmez.
    Başarılıysa None, değilse nedenini döndürür. Mesaj, WhatsApp Web'in yazı kutusundan
    çıkıp sohbette saat simgesi olmadan görününce gönderilmiş sayılır.
    """
    url = f"{WHATSAPP_WEB}send?phone={numara}&text={quote(metin, safe='')}"
    ilk_satir = sade(metin.splitlines()[0])
    try:
        c = Chrome(WHATSAPP_PROFILI)
    except OSError as e:
        return f"Chrome başlatılamadı ({e})"
    try:
        c.sayfaya_baglan()
        c.komut("Page.navigate", {"url": url})
        # 1) Sohbetin açılması ve mesajın yazı kutusuna gelmesi beklenir.
        bitis = time.time() + SOHBET_SURESI_SN
        d, giris_sayisi = {}, 0
        while True:
            time.sleep(2)
            d = c.js(DURUM_JS) or {}
            giris_sayisi = giris_sayisi + 1 if d.get("durum") == "giris" else 0
            if giris_sayisi >= 2:  # yükleme sırasındaki bir anlık görüntüye güvenilmez
                return OTURUM_YOK
            if d.get("durum") == "sohbet" and ilk_satir in sade(d.get("kutu")):
                break
            # Numara WhatsApp'ta yoksa WhatsApp Web bunu bir pencerede söyler; beklemeye gerek yok.
            if re.search(r"geçersiz|invalid", d.get("pencere") or "", re.I):
                return f"{NUMARA_YOK} ({d['pencere']})"
            if time.time() > bitis:
                if d.get("pencere"):
                    return f"sohbet açılmadı, WhatsApp Web şunu gösterdi: {d['pencere']}"
                if d.get("durum") == "sohbet":
                    return "sohbet açıldı ama mesaj yazı kutusuna gelmedi"
                return f"WhatsApp Web {SOHBET_SURESI_SN} saniyede sohbeti açamadı"
        onceki_kimlik = d.get("son_kimlik", "")
        baslik = d.get("baslik", "")
        time.sleep(1)

        # 2) Enter'a basılır. Tuş doğrudan sayfaya gider, ekrana ya da klavyeye dokunmaz.
        c.js(KUTUYA_ODAKLAN_JS)
        c.tus("Enter", 13, "\r")
        gonderme_zamani = time.time()
        dugmeye_basildi = False
        bitis = gonderme_zamani + GONDERIM_SURESI_SN
        while time.time() < bitis:
            time.sleep(1.5)
            d = c.js(DURUM_JS) or {}
            if ilk_satir in sade(d.get("kutu")):
                # Mesaj hâlâ yazı kutusunda. Enter işe yaramadıysa bir kez Gönder düğmesine basılır.
                if not dugmeye_basildi and time.time() - gonderme_zamani > 5:
                    nokta = c.js(GONDER_DUGMESI_JS)
                    if nokta:
                        c.tikla(nokta)
                    dugmeye_basildi = True
                continue
            yeni = ilk_satir in sade(d.get("son_giden")) and (
                not onceki_kimlik or d.get("son_kimlik") != onceki_kimlik)
            if yeni and not d.get("bekliyor"):
                break  # mesaj sohbette ve sunucuya ulaşmış
        else:
            if ilk_satir in sade(d.get("kutu")):
                return GITMEDI
            if ilk_satir in sade(d.get("son_giden")):
                # Mesaj WhatsApp Web'in kuyruğunda; Chrome bir sonraki açılışında gönderir.
                # Yeniden gönderilmez, yoksa aynı mesaj iki kez gidebilir.
                gunluk("Mesaj sohbete düştü ama saat simgesi kalkmadı (sunucuya ulaşması "
                       "gecikiyor); gönderildi sayıldı")
            else:
                gunluk("Gönderim doğrulanamadı (yazı kutusu boşaldı ama mesaj sohbette "
                       "görülemedi); gönderildi sayıldı")
                time.sleep(10)
        if okunmadi:
            okunmadi_isaretle(c, baslik)
            time.sleep(3)  # işaretin sunucuya ulaşması beklenir
        else:
            time.sleep(5)  # mesajın kuyruktan sunucuya ulaşması için kısa bir süre
        return None
    except (ConnectionError, TimeoutError, RuntimeError, OSError) as e:
        return f"WhatsApp Web ile gönderim yarıda kaldı ({e})"
    finally:
        c.kapat()


def whatsapp_bagla(terminal=False):
    """WhatsApp Web'i QR koduyla bir kez bağlar. Başarılıysa True döner.

    QR kodu ekranda açılan bir Chrome penceresinde gösterilir. terminal True ise (ekransız
    Linux'ta kendiliğinden) pencere açılmaz; QR kodu başsız Chrome'dan okunup terminale
    çizilir ve WhatsApp onu yeniledikçe yenisi alta çizilir. İki durumda da betiğin ayrı
    Chrome profili (WhatsAppProfili) kullanılır, kullanıcının kendi Chrome'una dokunulmaz.
    Telefonla QR kodu okutulunca betik bunu görür, ilk eşitleme bitip sohbet listesi
    görünene kadar bekler ve Chrome'u kendisi kapatır.

    İlk eşitleme yarıda kesilirse WhatsApp bu cihazın oturumunu birkaç dakika içinde kapatır
    (20 Aralık 2026'da yaşandı). Bu yüzden Chrome eşitleme sürerken kapatılmaz; Chrome ile
    kurulan sayfa oturumu düşerse (örneğin sayfa yeniden yüklenirse) sayfaya yeniden bağlanılır.
    """
    if terminal:
        print("WhatsApp Web arka planda açılıyor; QR kodu birazdan aşağıya çizilecek.\n"
              "Telefonda: WhatsApp > Ayarlar > Bağlı cihazlar > Cihaz bağla, sonra QR kodunu "
              "doğrudan bu ekrandan okut. QR kodu yaklaşık 20 saniyede bir yenilenir ve yenisi "
              "alta çizilir; her zaman en alttakini okut.", flush=True)
        kapatma, bitince = "Komutu durdurma", "komut kendiliğinden biter"
    else:
        print("WhatsApp Web için bir Chrome penceresi açılıyor.\n"
              "Telefonda: WhatsApp > Ayarlar > Bağlı cihazlar > Cihaz bağla, sonra penceredeki "
              "QR kodunu okut.", flush=True)
        kapatma, bitince = "Pencereyi kapatma", "pencere kendiliğinden kapanır"
    print(f"QR kodu {BAGLA_SURESI_DK} dakika beklenir. Okuttuktan sonra sohbetler eşitlenir: "
          f"{kapatma.lower()}, telefonda WhatsApp açık kalsın. Eşitleme bitince {bitince}.",
          flush=True)
    try:
        c = Chrome(WHATSAPP_PROFILI, gorunur=not terminal, adres=WHATSAPP_WEB)
    except OSError as e:
        print(f"Chrome başlatılamadı: {e}")
        return False
    try:
        c.sayfaya_baglan()
        if not terminal:
            c.komut("Page.bringToFront")
        bitis = time.time() + BAGLA_SURESI_DK * 60
        qr_goruldu = okutuldu = False
        son_qr = None
        while time.time() < bitis:
            time.sleep(2)
            try:
                d = c.js(DURUM_JS) or {}
            except RuntimeError:
                # Sayfa oturumu düştü. Sayfa hâlâ açıksa yeniden bağlanılır. macOS'ta pencere
                # kapatılınca Chrome çalışmaya devam eder ama sayfa kalmaz; o zaman
                # sayfaya_baglan RuntimeError verir. Linux'ta Chrome kapanır ve aşağıdaki
                # ConnectionError gelir.
                try:
                    c.sayfaya_baglan()
                except RuntimeError:
                    print(("WhatsApp Web sayfası kapandı" if terminal else "Pencere kapatıldı")
                          + "; bağlantı tamamlanmadı. Komut yeniden çalıştırılabilir.")
                    return False
                continue
            durum = d.get("durum")
            if durum == "giris":
                if okutuldu:
                    print("Eşitleme tamamlanamadı ve WhatsApp oturumu kapattı; QR kodu yeniden "
                          "gösteriliyor, bir kez daha okutabilirsin.", flush=True)
                    okutuldu = False
                    son_qr = None
                elif not qr_goruldu and not terminal:
                    print("QR kodu ekranda; telefonla okutabilirsin.", flush=True)
                qr_goruldu = True
                c.js(OTURUM_ACIK_KALSIN_JS)  # kapalıysa oturum Chrome kapanınca silinirdi
                if terminal:
                    qr = c.js(QR_JS)
                    if qr and qr.get("ref") != son_qr:
                        son_qr = qr["ref"]
                        print(f"\nQR kodu ({datetime.now():%H:%M:%S}):\n{qr_ciz(qr['satirlar'])}",
                              flush=True)
            elif durum == "yukleniyor" and qr_goruldu and not okutuldu:
                okutuldu = True
                print(f"QR kodu okutuldu, sohbetler eşitleniyor. {kapatma}.", flush=True)
                bitis = max(bitis, time.time() + ESITLEME_SURESI_DK * 60)
            elif durum in ("liste", "sohbet"):
                print(f"WhatsApp Web bağlandı. Eşitlemenin oturması için {BAGLANDI_BEKLEME_SN} "
                      f"saniye bekleniyor, ardından {bitince.replace('kendiliğinden ', '')}.",
                      flush=True)
                time.sleep(BAGLANDI_BEKLEME_SN)
                return True
        print("Süre içinde bağlantı kurulmadı; komut yeniden çalıştırılabilir.")
        return False
    except ConnectionError:
        print("Chrome beklenmedik şekilde kapandı; bağlantı kurulmadı." if terminal
              else "Pencere kapatıldı; bağlantı kurulmadı.")
        return False
    except (TimeoutError, RuntimeError, OSError) as e:
        print(f"Bağlama yarıda kaldı: {e}")
        return False
    finally:
        c.kapat()


def kayda_ekle(ayarlar, mesaj):
    # Yeni işveren ilanları İşBulma klasöründeki kayıt dosyasına da eklenir.
    yol = ayarlar.get("kayit_dosyasi")
    if not yol:
        return
    try:
        p = Path(yol)
        if not p.exists():
            p.write_text("# Konya Barosu İlan Tahtası: Yeni İşveren İlanları\n\n"
                         "Bu dosyaya, BaroIlanTakibi betiğinin her gün bulduğu yeni işveren "
                         "ilanları otomatik olarak eklenir. İş arayanların ilanları eklenmez.\n",
                         encoding="utf-8")
        with p.open("a", encoding="utf-8") as f:
            f.write("\n" + mesaj.replace("*", "") + "\n")
    except OSError as e:
        print(f"Kayıt dosyasına yazılamadı: {e}", file=sys.stderr)

# ---------------------------------------------------------------- akış


def kontrol_zamani_mi(durum, simdi):
    # Son kontrol, en son geçilen kontrol saati eşiğinden önce yapıldıysa kontrol zamanı gelmiştir.
    # Böylece bilgisayar uykudan sabah uyansa bile kaçırılan kontrol yapılır, aynı eşik için
    # iki kez yapılmaz.
    esik = simdi.replace(hour=KONTROL_SAATI, minute=0, second=0, microsecond=0)
    if simdi < esik:
        esik -= timedelta(days=1)
    son = durum.get("son_kontrol_zamani")
    return son is None or datetime.fromisoformat(son) < esik


def oku_json(yol, varsayilan):
    try:
        return json.loads(yol.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return varsayilan


def json_yaz(yol, veri):
    # Önce geçici dosyaya yazılıp sonra yerine konur; yazma sırasında bilgisayar uyusa ya da
    # süreç kapansa bile dosya yarım kalmaz.
    gecici = yol.with_name(yol.name + ".yaziliyor")
    gecici.write_text(json.dumps(veri, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(gecici, yol)


def kaydet(durum):
    json_yaz(DURUM, durum)


def gunluk(metin):
    print(f"{datetime.now():%d.%m.%Y %H:%M} {metin}", flush=True)


def gunde_bir_kez(durum, anahtar, simdi):
    # Betik her 15 dakikada bir başladığı için aynı uyarının günlüğü ve bildirimleri
    # doldurmaması gerekir: verilen anahtar için yalnızca günün ilk seferinde True döner.
    bugun = simdi.date().isoformat()
    if durum.get(anahtar) == bugun:
        return False
    durum[anahtar] = bugun
    kaydet(durum)
    return True


def bekleyen_whatsapp(durum, ayarlar, simdi):
    numara = ayarlar.get("whatsapp_numara")
    bekleyen = durum.get("whatsapp_bekleyen")
    if not (numara and bekleyen):
        return
    # Oturum yoksa Chrome her 15 dakikada bir boşuna açılmaz; OTURUM_YOK_BEKLEME_DK dakika
    # beklenir. --whatsapp-bagla bu beklemeyi kaldırır.
    beklet = durum.get("whatsapp_beklet")
    if beklet and simdi < datetime.fromisoformat(beklet):
        return
    # Mesaj kaybolmaz: gönderilemezse bekleyen olarak kalır, ertesi günün kontrolü
    # gönderilmemiş ilanları yeni mesaja da ekler.
    hata = whatsapp_gonder(numara, bekleyen["metin"])
    if hata:
        # Mesaj bekleyen olarak kalır ve bir sonraki başlatmada yeniden denenir. Aynı hata
        # günlüğe ve masaüstü bildirimine günde bir kez yazılır.
        if hata == OTURUM_YOK:
            sonraki = datetime.now() + timedelta(minutes=OTURUM_YOK_BEKLEME_DK)
            durum["whatsapp_beklet"] = sonraki.isoformat(timespec="seconds")
            kaydet(durum)
        if gunde_bir_kez(durum, "son_whatsapp_hatasi", simdi):
            if hata == OTURUM_YOK:
                gunluk(f"WhatsApp mesajı gönderilemedi: {hata}. Bağlamak için: {BAGLA_KOMUTU} "
                       "(o zamana kadar saatte bir yeniden denenecek)")
                bildirim("Baro ilan tahtası", "WhatsApp mesajı gönderilemedi: WhatsApp Web "
                         "oturumu kapalı. Terminalde betiği --whatsapp-bagla ile çalıştırıp QR "
                         "kodunu telefonla bir kez okut; mesaj ondan sonra kendiliğinden gider.")
            else:
                gunluk(f"WhatsApp mesajı gönderilemedi: {hata} (15 dakikada bir yeniden denenecek)")
                bildirim("Baro ilan tahtası", f"WhatsApp mesajı gönderilemedi: {hata}. "
                         "15 dakikada bir yeniden denenecek.")
        return
    for k in bekleyen["anahtarlar"]:
        if k in durum["gorulen"]:
            durum["gorulen"][k]["gonderildi"] = True
    durum.pop("whatsapp_bekleyen")  # buraya yalnızca mesaj gerçekten gönderildiyse gelinir
    durum.pop("son_whatsapp_hatasi", None)
    durum.pop("whatsapp_beklet", None)
    kaydet(durum)
    gunluk("WhatsApp mesajı gönderildi")


def kendine_not_ekle(durum, metin):
    # Kendi sohbetine gidecek kısa bir notu bekleyen mesaja ekler; bekleyen mesaj yoksa yeni bir
    # mesaj olarak bekletir. Not bekleyen_whatsapp() ile gönderilir.
    bekleyen = durum.get("whatsapp_bekleyen")
    if bekleyen:
        bekleyen["metin"] += "\n\n" + metin
    else:
        durum["whatsapp_bekleyen"] = {"metin": metin, "anahtarlar": []}


def basvurulari_gonder(durum, ayarlar, simdi):
    """Sırada bekleyen otomatik başvurulardan en eskisini gönderir (her başlatmada en fazla bir
    tane). Yalnızca otomatik başvuru açıksa, hafta içi BASVURU_SAATLERI arasında ve günlük sınır
    dolmamışsa çalışır. Otomatik başvuru kapatılmışsa sırada bekleyenler iptal edilir ve
    kullanıcıya elle göndermesi için bağlantılarıyla bildirilir."""
    kayit = baglanti_kaydi_oku()
    sira = sorted(((cep, k) for cep, k in kayit["telefon"].items()
                   if (k.get("basvuru") or {}).get("durum") == "bekliyor"),
                  key=lambda x: x[1]["tarih"][6:] + x[1]["tarih"][3:5] + x[1]["tarih"][:2])
    if not sira:
        return
    if ayarlar.get("otomatik_basvuru") not in BASVURU_KAPSAMLARI:
        satirlar = ["*Otomatik başvuru kapatıldığı için şu başvurular gönderilmedi*",
                    "Elle göndermek için bağlantıya dokun:"]
        for cep, k in sira:
            k["basvuru"]["durum"] = "iptal"
            satirlar += ["", f'*{k["veren"]}*: {k["baslik"]}',
                         wa_baglantisi(cep, k["basvuru"]["metin"])]
        json_yaz(BAGLANTI_VERILENLER, kayit)
        kendine_not_ekle(durum, "\n".join(satirlar))
        kaydet(durum)
        gunluk(f"otomatik başvuru kapalı: sıradaki {len(sira)} başvuru iptal edildi")
        bekleyen_whatsapp(durum, ayarlar, simdi)
        return
    bas, son = BASVURU_SAATLERI
    if simdi.weekday() >= 5 or not bas <= simdi.hour < son:
        return
    bugun = simdi.date().isoformat()
    gunluk_sayi = durum.get("basvuru_sayisi", {})
    if gunluk_sayi.get("tarih") != bugun:
        gunluk_sayi = {"tarih": bugun, "sayi": 0}
    if gunluk_sayi["sayi"] >= GUNLUK_BASVURU_SINIRI:
        return
    beklet = durum.get("whatsapp_beklet")  # WhatsApp Web oturumu yokken boşuna denenmez
    if beklet and simdi < datetime.fromisoformat(beklet):
        return
    cep, k = sira[0]
    b = k["basvuru"]
    hata = basvuru_gonder(cep, b["metin"])
    saat = f"{datetime.now():%d.%m.%Y %H:%M}"
    if hata is None:
        b.update(durum="gonderildi", zaman=saat)
        gunluk_sayi["sayi"] += 1
        durum["basvuru_sayisi"] = gunluk_sayi
        json_yaz(BAGLANTI_VERILENLER, kayit)
        kendine_not_ekle(durum, f'*Otomatik başvuru gönderildi ({saat})*\n'
                                f'*{k["veren"]}*: {k["baslik"]}')
        kaydet(durum)
        gunluk(f'otomatik başvuru gönderildi: {k["veren"]} ({k["baslik"]})')
        bildirim("Baro ilan tahtası", f'Otomatik başvuru gönderildi: {k["veren"]}')
        bekleyen_whatsapp(durum, ayarlar, simdi)
        return
    if hata == OTURUM_YOK:
        return  # başvuru sırada kalır; oturum bekleyen_whatsapp() ile bildirilir
    b["deneme"] = b.get("deneme", 0) + 1
    b["son_hata"] = hata
    if hata.startswith(NUMARA_YOK) or b["deneme"] >= BASVURU_DENEME_SINIRI:
        b["durum"] = "birakildi"
        json_yaz(BAGLANTI_VERILENLER, kayit)
        kendine_not_ekle(durum, f'*Otomatik başvuru gönderilemedi* ({hata})\n'
                                f'*{k["veren"]}*: {k["baslik"]}\n'
                                f'Elle göndermek için dokun: {wa_baglantisi(cep, b["metin"])}')
        kaydet(durum)
        gunluk(f'otomatik başvuru bırakıldı: {k["veren"]} ({hata})')
        bekleyen_whatsapp(durum, ayarlar, simdi)
        return
    json_yaz(BAGLANTI_VERILENLER, kayit)
    gunluk(f'otomatik başvuru gönderilemedi, yeniden denenecek: {k["veren"]} ({hata})')


def arka_plan_isleri(durum, ayarlar, simdi):
    # Her başlatmada: önce kendi sohbetine bekleyen mesaj, sonra sıradaki otomatik başvuru.
    bekleyen_whatsapp(durum, ayarlar, simdi)
    basvurulari_gonder(durum, ayarlar, simdi)


def tekrar_denenebilir_mi(durum, simdi):
    # Sayfa okunamadıysa bir sonraki Chrome denemesi en erken TEKRAR_DENEME_DK dakika sonra
    # yapılır; site uzun süre yanıt vermezse Chrome her 15 dakikada bir açılmaz.
    son = durum.get("son_basarisiz_deneme")
    return son is None or simdi - datetime.fromisoformat(son) >= timedelta(minutes=TEKRAR_DENEME_DK)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--simdi", action="store_true", help="saati beklemeden hemen kontrol et")
    p.add_argument("--whatsapp-bagla", action="store_true",
                   help="WhatsApp Web'i ekranda açılan pencerede QR koduyla bir kez bağla")
    p.add_argument("--whatsapp-dene", action="store_true",
                   help="WhatsApp Web üzerinden kendine kısa bir deneme mesajı gönder")
    p.add_argument("--terminal", action="store_true",
                   help="--whatsapp-bagla ile: pencere açmadan QR kodunu terminale çiz "
                        "(ekransız Linux'ta kendiliğinden seçilir)")
    # İç kullanım: ilanları modele değerlendirtir; betiğin kendisi tarafından modelin
    # Python'unda başlatılır (ilanlari_analiz_et).
    p.add_argument("--analiz", action="store_true", help=argparse.SUPPRESS)
    a = p.parse_args()
    if a.analiz:
        return analiz_calistir()  # kilit alınmaz: kilidi bu süreci başlatan ana süreç tutar
    if a.terminal and not a.whatsapp_bagla:
        p.error("--terminal yalnızca --whatsapp-bagla ile kullanılır")
    if not (MAC or LINUX):
        print("Bu betik yalnızca macOS ve Linux'ta çalışır.")
        return 1
    elle = a.simdi or a.whatsapp_bagla or a.whatsapp_dene

    # Aynı anda yalnızca bir kopya çalışır (örneğin elle --simdi ile launchd çakışırsa).
    # WhatsApp profilini de aynı anda yalnızca bir Chrome kullanabildiği için bu önemlidir.
    kilit = open(KILIT, "w")
    try:
        fcntl.flock(kilit, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        if elle:
            print("Betik şu an arka planda çalışıyor (büyük ihtimalle ilan tahtasını okuyor ya da "
                  "WhatsApp mesajını gönderiyor). Birkaç dakika sonra yeniden dene.")
        return 0

    simdi = datetime.now()
    durum = oku_json(DURUM, {"gorulen": {}})
    ayarlar = oku_json(AYARLAR, {})
    whatsapp_acik = bool(ayarlar.get("whatsapp_numara"))

    if a.whatsapp_bagla:
        ekran_yok = LINUX and not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"))
        try:
            bagli = whatsapp_bagla(terminal=a.terminal or ekran_yok)
        except KeyboardInterrupt:
            print("\nDurduruldu; bağlantı kurulmadı.")
            return 1
        if not bagli:
            return 1
        durum.pop("whatsapp_beklet", None)
        durum.pop("son_whatsapp_hatasi", None)
        kaydet(durum)
        gunluk("WhatsApp Web bağlandı")
        if durum.get("whatsapp_bekleyen") and whatsapp_acik:
            print("Gönderilmeyi bekleyen ilan mesajı şimdi arka planda gönderiliyor...", flush=True)
            bekleyen_whatsapp(durum, ayarlar, simdi)
        return 0
    if a.whatsapp_dene:
        if not whatsapp_acik:
            print("Ayarlar.json'da whatsapp_numara yok.")
            return 1
        print("Deneme mesajı arka planda gönderiliyor (yaklaşık bir dakika sürer)...", flush=True)
        hata = whatsapp_gonder(ayarlar["whatsapp_numara"],
                               f"*Baro ilan takibi: deneme mesajı ({simdi:%d.%m.%Y %H:%M})*\n"
                               "Bu mesaj, ilan mesajlarının WhatsApp uygulaması açılmadan, arka "
                               "planda WhatsApp Web üzerinden gittiğini doğrulamak için gönderildi.")
        print(f"Deneme mesajı gönderilemedi: {hata}" if hata else "Deneme mesajı gönderildi.")
        return 1 if hata else 0

    if not a.simdi and not kontrol_zamani_mi(durum, simdi):
        arka_plan_isleri(durum, ayarlar, simdi)  # gönderilmemiş mesaj varsa
        return 0
    if not a.simdi and not tekrar_denenebilir_mi(durum, simdi):
        arka_plan_isleri(durum, ayarlar, simdi)
        return 0

    if not site_erisilebilir_mi():
        # Çoğunlukla bilgisayar uykudan yeni uyanmıştır ve ağ henüz yoktur. Chrome açılmaz,
        # bildirim gösterilmez; 15 dakika sonra yeniden bakılır.
        if a.simdi:
            print("İlan tahtasına ulaşılamadı: internet bağlantısını kontrol et.")
            return 1
        if gunde_bir_kez(durum, "son_ag_gunlugu", simdi):
            gunluk("ilan tahtasına ulaşılamadı (ağ yok ya da site kapalı), 15 dakikada bir yeniden bakılacak")
        arka_plan_isleri(durum, ayarlar, simdi)
        return 0

    try:
        ilanlar = ilanlari_ayir(sayfayi_al())
    except Exception as e:
        gunluk(f"HATA: {e} ({TEKRAR_DENEME_DK} dakika sonra yeniden denenecek)\n"
               + traceback.format_exc().rstrip())
        durum["son_basarisiz_deneme"] = simdi.isoformat(timespec="seconds")
        kaydet(durum)
        # İlk başarısızlıkta haber verilmez, çünkü bir sonraki deneme çoğunlukla başarılı olur.
        # Kontrol saatinden HATA_BILDIRIM_SAAT saat sonra hâlâ yapılamadıysa günde bir kez bildirilir.
        esik = simdi.replace(hour=KONTROL_SAATI, minute=0, second=0, microsecond=0)
        if a.simdi or (simdi - esik >= timedelta(hours=HATA_BILDIRIM_SAAT)
                       and gunde_bir_kez(durum, "son_hata_bildirimi", simdi)):
            bildirim("Baro ilan tahtası", f"Bugünkü kontrol henüz yapılamadı: {e}. "
                     f"{TEKRAR_DENEME_DK} dakikada bir kendiliğinden yeniden denenecek.")
        arka_plan_isleri(durum, ayarlar, simdi)
        return 1

    gorulen = durum["gorulen"]
    yeniler = [x for x in ilanlar if x["anahtar"] not in gorulen]
    kacirma = bool(gorulen) and len(yeniler) == len(ilanlar)
    analiz, analiz_hatasi = ilanlari_analiz_et(yeniler, ayarlar)
    for x in yeniler:
        s = analiz.get(x["anahtar"])
        if not s:
            continue  # değerlendirilemeyen ilan görülmemiş sayılır, sonra yeniden denenir
        if s["tur"] == "Isveren":
            gorulen[x["anahtar"]] = dict(x, tur="Isveren", analiz=s, gonderildi=False,
                                         kayda_yazildi=False)
        else:
            # İş arama ve gider ortağı ilanlarında kişisel bilgi saklanmaz.
            gorulen[x["anahtar"]] = {"tarih": x["tarih"], "tur": s["tur"]}
    eksik = len(yeniler) - sum(1 for x in yeniler if x["anahtar"] in analiz)
    if eksik:
        gunluk(f"yapay zeka {eksik} ilanı değerlendiremedi: {analiz_hatasi}")
        # Değerlendirilen ilanlar kaydedilir; kontrol TEKRAR_DENEME_DK dakika sonra yalnızca
        # kalanlar için yeniden denenir. Kontrol saatinden HATA_BILDIRIM_SAAT saat sonra hâlâ
        # kalan varsa mesaj onlarsız gönderilir ve kalanlar ertesi gün yeniden denenir.
        esik = simdi.replace(hour=KONTROL_SAATI, minute=0, second=0, microsecond=0)
        if not (a.simdi or simdi - esik >= timedelta(hours=HATA_BILDIRIM_SAAT)):
            durum["son_basarisiz_deneme"] = simdi.isoformat(timespec="seconds")
            kaydet(durum)
            arka_plan_isleri(durum, ayarlar, simdi)
            return 1
    durum.pop("son_basarisiz_deneme", None)

    isveren = [v for v in gorulen.values() if v["tur"] == "Isveren"]
    bekleyen = [v for v in isveren if not v.get("gonderildi")]
    sablon = (ayarlar.get("hazir_mesaj") or "").strip()
    kapsam = ayarlar.get("otomatik_basvuru")
    kapsam = kapsam if kapsam in BASVURU_KAPSAMLARI else None
    hazir = (sablon, baglanti_kaydi_oku(), kapsam) if sablon else None
    mesaj = mesaj_olustur(bekleyen, eksik, kacirma, simdi, hazir)
    SON_MESAJ.write_text(mesaj, encoding="utf-8")

    kayda_girecek = [v for v in isveren if not v.get("kayda_yazildi")]
    if kayda_girecek:
        kayda_ekle(ayarlar, mesaj_olustur(kayda_girecek, eksik, kacirma, simdi, hazir))
        for v in kayda_girecek:
            v["kayda_yazildi"] = True
    if hazir:
        # Durum.json'dan önce yazılır: mesaj bekleyen olarak kaydedildiyse içindeki hazır
        # mesajlar da kayıtta bulunur.
        json_yaz(BAGLANTI_VERILENLER, hazir[1])

    uygun = sum(1 for x in bekleyen if uygunluk_sirasi(x) <= UYGUNLUK_SIRASI["belki"])
    if bekleyen:
        kisa = f"{len(bekleyen)} yeni işveren ilanı"
        kisa += f", {uygun} tanesi sana uygun olabilir." if uygun else "."
    else:
        kisa = "Bugün yeni işveren ilanı yok."
    if eksik:
        kisa += f" {eksik} ilan yapay zekayla değerlendirilemedi."
    if kacirma:
        kisa += " Sayfa 2'ye de bakılmalı."
    if whatsapp_acik:
        kisa += " Ayrıntılar WhatsApp'ta."
    bildirim("Baro ilan tahtası", kisa)

    if whatsapp_acik:
        durum["whatsapp_bekleyen"] = {"metin": mesaj, "anahtarlar": [v["anahtar"] for v in bekleyen]}
    else:
        for v in bekleyen:
            v["gonderildi"] = True
    durum["son_kontrol_zamani"] = simdi.isoformat(timespec="seconds")
    durum.pop("son_gonderim_tarihi", None)
    durum.pop("son_kontrol", None)
    kaydet(durum)
    gunluk(f"kontrol tamam: sayfada {len(ilanlar)} ilan, {len(yeniler)} yeni, "
           f"{len(bekleyen)} işveren ilanı bildirildi")

    arka_plan_isleri(durum, ayarlar, simdi)
    return 0


if __name__ == "__main__":
    sys.exit(main())
