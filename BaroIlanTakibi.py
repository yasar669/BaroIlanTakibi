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

Kişiye özel başvuru mesajı (23 Aralık 2026'dan beri): Cep telefonu ya da e-postası olan her
işveren ilanı için model, kullanıcının hazır mesajını ve profilini temel alarak o ilana göre
uyarlanmış bir başvuru mesajı da yazar (MESAJ_TALIMATI). Mesaj ilanı vereni ikna etmeye çalışır
ve büroda çalışıp çalışamayacağını sorar. Denetimden geçmeyen mesaj, nedeni söylenerek modele
yeniden yazdırılır; MESAJ_YAZMA_DENEMESI denemede de geçmezse (profilde olmayan bir sayı ya da
iddia, hazır mesajdaki adların eksik olması, sorunun olmaması, bağlantı, emoji, cinsiyet varsayan
hitap gibi) hazır mesaj olduğu gibi kullanılır. Ayarlar.json'da "yapay_zeka.kisisel_mesaj": false
ile kapatılabilir.

Kurulum (python3 BaroIlanTakibi.py --kur): macOS'ta ve Linux'ta tek komutla yapılır. Komut
sistemi denetler, ayar dosyasını birkaç soruyla oluşturur, uv ile ModelOrtami'yi kurar (uv
yoksa resmî sürümünü indirip özetini doğrular), modeli indirir ve dener, WhatsApp Web'i
bağlar ve zamanlayıcıyı (launchd ya da systemd) kurar. Yeniden çalıştırılırsa yapılmış
adımları atlar.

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
Enter'dan sonra mesajın yazı kutusundan çıkıp sohbette Gönderildi, İletildi ya da Okundu
işaretiyle göründüğüne bakılır; mesaj kutuda duruyorsa gönderildi sayılmaz ve yeniden
denenir. Kutudan çıktığı hâlde işaret görülemezse sonuç tahmin edilmez: sohbet yeniden açılıp
mesaja bakılır, oradaysa gönderildi sayılır, ayrı kontrollerde bulunamazsa yeniden gönderilir. Mesaj gittikten sonra sohbet okunmadı olarak işaretlenir, böylece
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
dediği ilanlar). Her numaraya en fazla bir kez, yalnızca hafta içi BASVURU_SAATLERI arasında ve
her başlatmada en fazla bir tane (yani aralarında en az 15 dakika) mesaj gönderilir; günlük sayı
sınırı yoktur. Gönderilen her başvuru kullanıcıya kendi sohbetinde bildirilir. Gönderilemeyen
başvuru (numara WhatsApp'ta yoksa hemen, başka bir hatada BASVURU_DENEME_SINIRI denemeden sonra)
bırakılır ve kullanıcıya elle göndermesi için wa.me bağlantısıyla bildirilir. basvuru_gonder()
yalnızca bu sıradaki numaralara gönderir.

E-postayla başvuru (24 Aralık 2026'dan beri, isteğe bağlı): Otomatik başvuru açıksa ve
--eposta-bagla ile bir Gmail adresi bağlandıysa, cep telefonu olmayan ama e-postası olan
işveren ilanlarına başvuru o adresten e-postayla gönderilir. Cep telefonu varsa yalnızca
WhatsApp kullanılır; numara WhatsApp'ta kayıtlı değilse ve ilanda e-posta da varsa başvuru
e-postaya çevrilir. Saatler ve "her adrese bir kez" kuralı WhatsApp ile ortaktır.
Gmail'e hesabın parolasıyla değil, Google'ın verdiği uygulama şifresiyle girilir; şifre
macOS'ta Anahtar Zinciri'nde, Linux'ta yalnızca kullanıcının okuyabildiği EpostaSifresi
dosyasında durur. E-posta mektup düzeninde gider: selam, paragraflar, kullanıcının telefonunun ve
adresinin yazdığı imza (eposta_metni). Klasörde Ozgecmis.pdf varsa e-postaya eklenir. Bağlantı gönderim sırasında
koparsa Gmail'in Gönderilmiş klasöründe o e-posta aranır; yoksa yeniden gönderilir.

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
Gmail'i bağlama:            python3 BaroIlanTakibi.py --eposta-bagla
Kurulum:                    python3 BaroIlanTakibi.py --kur
"""
import argparse
import fcntl
import getpass
import hashlib
import html
import imaplib
import io
import json
import os
import platform
import plistlib
import re
import select
import shutil
import signal
import smtplib
import ssl
import subprocess
import sys
import tarfile
import tempfile
import time
import traceback
import urllib.error
import urllib.request
from datetime import datetime, timedelta
from email.message import EmailMessage
from email.utils import formataddr, formatdate, make_msgid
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
BASVURU_DENEME_SINIRI = 8    # gönderilemeyen başvuru bu kadar denemeden sonra bırakılır
BASVURU_KAPSAMLARI = ("hepsi", "uygunlar")
OTURUM_YOK = "WhatsApp Web oturumu açık değil (QR kodu bir kez telefonla okutulmalı)"
GITMEDI = "Enter'a basıldı ama mesaj gitmedi, WhatsApp Web'in yazı kutusunda duruyor"
NUMARA_YOK = "numara WhatsApp'ta kayıtlı değil"

WHATSAPP_BELIRSIZ = "yazı kutusu boşaldı ama mesajın sunucuya ulaştığı görülemedi"
MESAJ_YUKLEME_SN = 40      # sohbet açıldıktan sonra eski mesajların görünmesi için en fazla
DOGRULAMA_SURESI_SN = 90   # gidip gitmediği bilinmeyen mesajın sohbette aranacağı süre
YOK_KONTROL_SAYISI = {"yok": 2, "bos": 4}  # mesajın gitmediğine bu kadar ayrı kontrolde karar verilir
BEKLEYEN_KONTROL_SINIRI = 8  # WhatsApp mesajı bu kadar kontrolde iletmezse gönderilemedi sayılır
EPOSTA_SUNUCUSU = ("smtp.gmail.com", 465)
EPOSTA_OKUMA_SUNUCUSU = ("imap.gmail.com", 993)  # yalnızca Gönderilmiş klasörüne bakmak için
EPOSTA_ANAHTARI = "BaroIlanTakibi-eposta"  # uygulama şifresinin Anahtar Zinciri'ndeki adı
EPOSTA_KONTROL_SN = 10       # gönderilenin Gönderilmiş klasörüne düşmesi için beklenen süre
EPOSTA_BEKLEME_DK = 60       # Gmail girişi reddedilirse bu kadar dakikada bir denenir
OZGECMIS_EN_BUYUK_MB = 10
EPOSTA_GIRIS_YOK = "Gmail girişi yapılamadı (uygulama şifresi yok ya da geçersiz)"
EPOSTA_AG_YOK = "Gmail sunucusuna bağlanılamadı"
EPOSTA_ADRES_YOK = "alıcının adresi reddedildi"
EPOSTA_BELIRSIZ = "bağlantı gönderim sırasında koptu; e-postanın gidip gitmediği belli değil"

KLASOR = Path(__file__).resolve().parent
DURUM = KLASOR / "Durum.json"
AYARLAR = KLASOR / "Ayarlar.json"
SON_MESAJ = KLASOR / "SonMesaj.txt"
KILIT = KLASOR / "Kilit"
BAGLANTI_VERILENLER = KLASOR / "BaglantiVerilenler.json"  # hazır mesaj verilen iletişimler
WHATSAPP_PROFILI = KLASOR / "WhatsAppProfili"  # yalnızca WhatsApp Web oturumu için ayrı profil
BAGLA_KOMUTU = f'python3 "{Path(__file__).resolve()}" --whatsapp-bagla'
OZGECMIS = KLASOR / "Ozgecmis.pdf"            # varsa başvuru e-postalarına eklenir
EPOSTA_SIFRE_DOSYASI = KLASOR / "EpostaSifresi"  # yalnızca Linux'ta kullanılır
EPOSTA_BAGLA_KOMUTU = f'python3 "{Path(__file__).resolve()}" --eposta-bagla'
MODEL_PYTHON = KLASOR / "ModelOrtami" / "bin" / "python"  # yapay_zeka.python verilmezse
MODEL_YUKLEME_SN = 600   # modelin yüklenip ilk yanıtı vermesi için en fazla
ILAN_ANALIZ_SN = 600     # bir ilanın değerlendirilip mesajının yazılması için en fazla
MESAJ_YAZMA_DENEMESI = 3  # denetimden geçmeyen başvuru mesajı en fazla kaç kez yazdırılır
MESAJ_EN_UZUN = 900      # yapay zekanın yazdığı başvuru mesajı için en fazla karakter

# Kurulum (--kur). Model ortamının paketleri 23 Aralık 2026'da bu sürümlerle denendi.
VARSAYILAN_MODEL = "mlx-community/Qwen3.6-27B-4bit"
VARSAYILAN_SURUM = "c000ac2c2057d94be3fa931000c31723aac53282"
MODEL_BOYUTU_GB = 16
MODEL_PYTHON_SURUMU = "3.12"
MLX_SURUMU = "0.33.0"
MLX_LM_SURUMU = "0.32.2"
# mlx-lm'nin modeli yüklemek için kullandığı paketler de denenmiş sürümlerine sabitlenir; yeni
# bir sürüm başka bir bilgisayardaki kurulumu bozmasın.
YARDIMCI_PAKETLER = ("transformers==5.27.1", "tokenizers==0.23.3", "huggingface-hub==2.8.0")
EN_AZ_BELLEK_GB = 24
LAUNCHD_ETIKETI = "local.baroilantakibi"
LAUNCH_AGENTS = Path.home() / "Library" / "LaunchAgents"
SYSTEMD_ADI = "baroilantakibi"
SYSTEMD_KLASORU = Path.home() / ".config" / "systemd" / "user"
UV_KOPYASI = KLASOR / "Araclar" / "uv"  # uv bilgisayarda yoksa kurulumun indirdiği kopya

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

# Başvuru mesajı talimatı. {profil} ana süreçte, {hazir_mesaj} (kullanıcının o ilanın başlığıyla
# doldurulmuş hazır mesajı) alt süreçte her ilan için yerine konur. Modelin yazdığı mesaj
# mesaj_dogrula() ile denetlenir; geçmezse nedeni söylenerek yeniden yazdırılır, yine olmazsa hazır
# mesaj olduğu gibi kullanılır.
MESAJ_TALIMATI = """Bir iş ilanına, aşağıdaki kişi adına ilanı verene {yol} gönderilecek bir başvuru mesajı yazıyorsun. Yalnızca mesajın metnini yaz; açıklama, başlık ya da tırnak ekleme.

Kişi:
{profil}

Kişinin kendi hazır mesajı:
{hazir_mesaj}

Kurallar:
- Mesajı hazır mesajı temel alarak bu ilana göre yaz. Hazır mesajdaki adları (kişinin adı, okulu, baro ve benzerleri) ve bilgileri aynen koru.
- Amaç ilanı vereni ikna etmektir: kişi hangi ilan olursa olsun bu büroda çalışmak istiyor. İkna övgüyle değil içtenlikle olur: okuyan, bunu bir öğrencinin {nasil} kendi eliyle yazdığını hissetmeli. Sade, sıcak ve kısa cümleler kur; ilandaki tek bir somut şeye değin (yapılacak iş, ilçe ya da aranan kişi gibi) ve kişinin bu işi neden istediğini günlük dille söyle.
- Kişiyi övme ve kalıp özgeçmiş dili kullanma: "sorumluluk bilincim", "hızlı öğrenme kabiliyetim", "öğrenmeye açık yapım", "değer katmak", "katkı sağlamak", "hedefliyorum", "büyük bir heves" gibi sözler yapay durur. "Pozisyon", "bünyenizde", "görev almak", "süreçler", "destekleyici", "bununla birlikte", "doğrultusunda" gibi resmî yazı sözcüklerini de kullanma. Dil şuna benzesin, ama bu cümleleri aynen kopyalama, ilana göre kendi cümleni kur: "Okurken bir yandan da büroda çalışıp işi yerinde öğrenmek istiyorum." "Dosya takibi, evrak, telefonlar, hangisinde ihtiyacınız varsa seve seve yaparım."
- Mesajda mutlaka açık bir soru olsun: büroda çalışıp çalışamayacağını sor (örneğin "Büronuzda çalışabilir miyim?").
- "Uygun değilim", "şartları karşılamıyorum", "maalesef" gibi kişiyi baştan eleyen ifadeler kullanma ve özür dileme.
- İlanın kişiye uygunluğu sana ilanla birlikte verilir:
  * "uygun" ya da "belki uygun" ise ilandaki işe başvurduğunu yaz ve bu işte çalışıp çalışamayacağını sor. Mezuniyetten ve avukatlık stajından söz etme.
  * "uygun değil" ise (örneğin avukat ya da stajyer avukat aranıyorsa) o unvana başvurma. Kişinin yukarıda yazan durumunu (örneğin öğrenci olduğunu) söylemen yeterlidir; "avukat olarak çalışamam", "staja başlayamıyorum", "henüz mezun olmadığımdan" gibi neyi yapamadığını anlatan cümle kurma. Bunun yerine aynı büroda dosya takibi, kâtiplik ya da asistanlık gibi bir işte yardımcı olmak istediğini anlat ve büroda çalışıp çalışamayacağını sor.
  * İlan deneyim istiyorsa ve kişinin deneyimi yukarıda yazmıyorsa deneyimi varmış gibi yazma; işi hızla öğrenmek istediğini söylemen yeterlidir.
- Kişi hakkında yalnızca yukarıda yazanları kullan. Kişinin nerede yaşadığını yazma. Tam ya da yarı zamanlı çalışabileceğini, deneyimini, becerilerini, kişilik özelliklerini ve bildiği programları uydurma; ilandaki bir şartı kişi karşılıyormuş gibi yazma.
- Kişinin bir konuya hâkim, bir işte yetkin ya da deneyimli olduğunu yazma; bunun yerine çalışma ve öğrenme isteğini anlat.
- Mesaja yalnızca "Merhaba," diye başla. İlanı verenin ya da büronun adını hiç yazma, "Sayın", "Bey" ya da "Hanım" deme; "büronuz" demen yeterlidir. Tamamı büyük harfle yazılmış ilan başlıklarını olağan yazımla yaz (örneğin "KATİP ARANIYOR" yerine "kâtip").
- Özgeçmişten, CV'den ya da belge göndermekten söz etme.
- Saygılı ama samimi Türkçe, "siz" diliyle; {bicim}. Emoji, bağlantı ve madde işareti kullanma."""
# Talimatın gönderim yoluna göre değişen yerleri.
MESAJ_BICIMI = {
    "telefon": {"{yol}": "WhatsApp'tan", "{nasil}": "telefonundan",
                "{bicim}": "tek paragraf, 4 ya da 5 kısa cümle, en fazla 400 karakter"},
    "eposta": {"{yol}": "e-postayla", "{nasil}": "bilgisayar başında özenle",
               "{bicim}": "aralarında boş satır olan iki kısa paragraf, toplam 5 ya da 6 cümle, en fazla "
                          "600 karakter. İlk paragrafta ilanı gördüğünü ve kişinin kim olduğunu, "
                          "ikincisinde neden bu büroda çalışmak istediğini ve hangi işlerde yardımcı "
                          "olabileceğini yaz, soruyla bitir. Telefon numarası, \"iyi çalışmalar\" gibi "
                          "bir kapanış ve imza yazma, bunlar sonradan eklenir"},
}

TURLER = ("Isveren", "Aday", "GiderOrtagi")
UYGUNLUK_SIRASI = {"uygun": 0, "belki": 1, "uygun_degil": 2}
UYGUNLUK_ADI = {"uygun": "Sana uygun", "belki": "Belki uygun", "uygun_degil": "Sana uygun değil"}
UYGUNLUK_MODELE = {"uygun": "uygun", "belki": "belki uygun", "uygun_degil": "uygun değil"}
EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F\u200D]")
# Kişi hakkında iddia taşıyan kalıplar (deneyim, beceri, yaşadığı yer, çalışabileceği saatler,
# kendini övme): kaynakta (hazır mesaj, profil, ilan) aynen geçmiyorsa mesaj reddedilir.
IDDIA = re.compile(r"\b(deneyimliyim|tecrübeliyim|deneyimim var|tecrübem var|çalıştım|"
                   r"çalışmaktayım|çalışıyorum|hakimim|hâkimim|sertifikam\w*|mezunuyum|"
                   r"yaşıyorum|yaşamaktayım|ikamet\w*|imk[aâ]nım\w*|müsaitim|"
                   r"becerileri?m\w*|yetkinlikleri?m\w*|prensipleri?m\w*|özellikleri?m\w*|"
                   r"hakimiyetim\w*|hâkimiyetim\w*|tecrübelerim\w*|deneyimlerim\w*)\b",
                   re.IGNORECASE)


def ilan_metni(ilan):
    return (f'İlanı veren: {ilan.get("veren", "")}\nBaşlık: {ilan.get("baslik", "")}\n'
            f'İlan detayı: {ilan.get("detay", "") or "(detay yok)"}')


def ozel_adlar(sablon):
    # Hazır mesajda cümle başında olmayan, büyük harfle başlayan kelimeler (kişinin adı, okulu,
    # baro gibi). Modelin yazdığı mesajda bunların hepsi geçmelidir.
    metin = sablon.replace("{ilan_basligi}", " ")
    adlar = []
    for m in re.finditer(r"[^\W\d_]+", metin):
        once = metin[:m.start()].rstrip()
        if once and once[-1] not in ".!?:" and m.group()[0].isupper() and m.group() not in adlar:
            adlar.append(m.group())
    return adlar


def buyuk_harfi_duzelt(metin):
    # Art arda tamamı büyük harfle yazılmış kelimeler (ilan başlıkları) olağan yazıma çevrilir:
    # "AVUKAT ARANIYOR" yerine "Avukat Aranıyor". Tek kelime (UYAP gibi) olduğu gibi kalır.
    def kelime(k):
        w = k.group(0)
        kucuk = w.replace("I", "ı").replace("İ", "i").lower()
        return w if w in KISALTMALAR else kucuk if w in ("VE", "İLE", "VEYA", "İÇİN") else w[0] + kucuk[1:]
    harf = "A-ZÇĞİÖŞÜ"
    return re.sub(rf"\b[{harf}]{{2,}}(?:[ /&–-]+[{harf}]{{2,}})+\b",
                  lambda k: re.sub(rf"[{harf}]+", kelime, k.group(0)), metin)


KISALTMALAR = {"UYAP", "CMK", "KVKK", "SGK"}

# Kişiyi baştan eleyen ifadeler: başvuru mesajı neyin yapılamadığını değil, ne istendiğini anlatır.
ELEYEN = re.compile(r"\buygun değilim|\bmaalesef\b|\bkarşıla(?:mıyorum|yamıyorum|mamaktayım)|"
                    r"\b(?:çalış|başla|yap|ol|başvur)[a-zçğıöşü]*(?:am[ıi]yorum|em[ıi]yorum|amam|emem)\b|"
                    r"\bmezun (?:olma|değil)[a-zçğıöşü]*", re.IGNORECASE)


# Mesajı yapay gösteren kalıp özgeçmiş sözleri.
KALIP = re.compile(r"\b(?:sorumluluk (?:bilinc|sahibi)|kabiliyet|yeteneğ|yeteneklerim|öğrenmeye (?:açık|hevesli)|"
                   r"açık yapım|değer kat|katkı (?:sağla|sun)|katkıda bulun|hedefliyor|motivasyon|özveri|disiplinli|"
                   r"büyük bir (?:heves|istek|öğrenme)|verimli bir şekilde|ekibinize|bünyeniz|görev al(?:mak|abil)|doğrultusunda|destekleyici)[a-zçğıöşü]*", re.IGNORECASE)


def mesaj_dogrula(ham, sablon, kaynak):
    """Modelin yazdığı başvuru mesajını denetler; (mesaj, None) ya da (None, neden) döndürür.
    kaynak, mesajın dayanabileceği metindir (hazır mesaj, profil ve ilan): mesajdaki her sayı ve
    kişi hakkındaki her iddia kaynakta geçmelidir."""
    m = re.sub(r"^```\w*\s*|\s*```$", "", (ham or "").strip()).strip().strip('"“”').strip()
    m = re.sub(r"\n{3,}", "\n\n", re.sub(r"[ \t]+", " ", m))
    # Model büyük harfli başlıkları çevirirken bazen "KATip" gibi yarım kalmış yazım üretir;
    # böyle kelimeler olağan yazıma ("Katip") çevrilir.
    m = re.sub(r"\b([A-ZÇĞİÖŞÜ])([A-ZÇĞİÖŞÜ]+)([a-zçğıöşü]+)\b",
               lambda k: k.group(1) + k.group(2).replace("I", "ı").replace("İ", "i").lower()
               + k.group(3), m)
    m = buyuk_harfi_duzelt(m)
    # Hitap yalnızca "Merhaba," olur; model yine de ilanı verenin adını yazarsa ad çıkarılır.
    m = re.sub(r"^(?:Merhaba|Sayın)\b(?![^,\n]*\bilan)[^,\n]{0,80},(?:\s*[Mm]erhaba,)?",
               "Merhaba,", m)
    # Hazır mesaj özgeçmişten söz etmiyorsa modelin eklediği özgeçmiş cümlesi çıkarılır.
    if not re.search(r"özgeçmiş|\bCV", sablon, re.IGNORECASE):
        m = re.sub(r"[^.!?\n]*\b(?:[Öö]zgeçmiş|CV)[^.!?\n]*[.!?]", "", m).strip()
    if not 80 <= len(m) <= MESAJ_EN_UZUN:
        return None, f"uzunluk {len(m)} karakter"
    if re.search(r"https?://|www\.|@", m):
        return None, "bağlantı ya da e-posta var"
    if EMOJI.search(m):
        return None, "emoji var"
    if m.endswith(sablon.split("{ilan_basligi}")[-1].strip()):
        return None, "hazır mesajın aynısı, bu ilana göre başka cümlelerle yazılmalı"
    if "?" not in m:
        return None, "büroda çalışıp çalışamayacağını sormuyor"
    eleyen = ELEYEN.search(m)
    if eleyen:
        return None, f"kişiyi baştan eleyen ifade ({eleyen.group(0)})"
    kalip = [x for x in dict.fromkeys(KALIP.findall(m)) if x.lower() not in sablon.lower()]
    if kalip:
        return None, f"yapay duran kalıp söz var ({', '.join(kalip)}), daha sade ve samimi yazılmalı"
    if re.search(r"\b(Bey|Hanım)\b", m):
        return None, "cinsiyet varsayan hitap var"
    if re.search(r"\bek(te|teki|tedir|li|lidir|imde|imdeki)\b", m, re.IGNORECASE):
        return None, "olmayan bir ekten söz ediyor"  # ek varsa eposta_metni() yazar
    sayi = next((s for s in re.findall(r"\d+", m) if s not in kaynak), None)
    if sayi:
        return None, f"kaynakta olmayan sayı ({sayi})"
    ad = next((a for a in ozel_adlar(sablon) if a not in m), None)
    if ad:
        return None, f"hazır mesajdaki \"{ad}\" mesajda yok"
    iddia = next((i for i in IDDIA.findall(m) if i.lower() not in kaynak.lower()), None)
    if iddia:
        return None, f"kaynakta olmayan iddia ({iddia})"
    return m, None


def mesaj_gerekli_mi(ilan, kayit):
    # İlanda cep telefonu ya da e-posta varsa ve bunlara daha önce başka bir ilan için hazır
    # mesaj verilmediyse ilan için başvuru mesajı yazılır.
    cep, eposta = iletisim_bul(ilan)
    hedefler = [(tur, deger) for tur, deger in (("telefon", cep), ("eposta", eposta)) if deger]
    return bool(hedefler) and not any(
        kayit[tur].get(deger) and kayit[tur][deger]["anahtar"] != ilan["anahtar"]
        for tur, deger in hedefler)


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
    """--analiz: modelin Python'unda çalışır. İsteği (model, sürüm, talimatlar, ilanlar) standart
    girdiden okur ve her ilan için modelin ham yanıtını bir JSON satırı olarak standart çıktıya
    yazar. İlanda hazır mesaj varsa ve model ilanı işveren ilanı bulduysa aynı satıra modelin
    yazdığı başvuru mesajı da eklenir. Model kütüphanesinin yazdıkları (yükleme çubuğu gibi)
    standart hataya gider."""
    cikti, sys.stdout = sys.stdout, sys.stderr
    istek = json.load(sys.stdin)
    from mlx_lm import generate, load
    from mlx_lm.sample_utils import make_sampler

    model, tokenizer = load(istek["model"], revision=istek.get("surum") or None)
    sampler = make_sampler(temp=0.0)  # aynı ilana her seferinde aynı yanıt
    cikti.write(json.dumps({"yuklendi": True}) + "\n")
    cikti.flush()

    def yanit(mesajlar, en_fazla):
        # Düşünme kapalıdır: model doğrudan yanıtı yazar.
        prompt = tokenizer.apply_chat_template(mesajlar, add_generation_prompt=True,
                                               enable_thinking=False)
        return generate(model, tokenizer, prompt=prompt, max_tokens=en_fazla, sampler=sampler)

    for ilan in istek["ilanlar"]:
        satir = {"anahtar": ilan["anahtar"], "ham": yanit(
            [{"role": "system", "content": istek["talimat"]},
             {"role": "user", "content": ilan_metni(ilan)}], 500)}
        s = analiz_dogrula(json_nesnesi_bul(satir["ham"]))
        if ilan.get("hazir") and istek.get("mesaj_talimati") and s and s["tur"] == "Isveren":
            talimat = istek["mesaj_talimati"]
            for yer, metin in MESAJ_BICIMI[ilan["kanal"]].items():
                talimat = talimat.replace(yer, metin)
            talimat = talimat.replace("{hazir_mesaj}", ilan["hazir"])
            kullanici = (ilan_metni(ilan) + f'\nBu ilanın kişiye uygunluğu: '
                         f'{UYGUNLUK_MODELE[s["uygunluk"]]}. {s["gerekce"]}')
            konusma = [{"role": "system", "content": talimat}, {"role": "user", "content": kullanici}]
            kaynak = "\n".join((ilan["hazir"], istek["profil"], ilan_metni(ilan)))
            # Denetimden geçmeyen mesaj, nedeni söylenerek modele yeniden yazdırılır.
            for deneme in range(MESAJ_YAZMA_DENEMESI):
                satir["mesaj_ham"] = yanit(konusma, 400)
                neden = mesaj_dogrula(satir["mesaj_ham"], istek["sablon"], kaynak)[1]
                if neden is None:
                    break
                satir.setdefault("mesaj_redleri", []).append(neden)
                konusma += [{"role": "assistant", "content": satir["mesaj_ham"]},
                            {"role": "user", "content": f"Bu mesaj kullanılamaz: {neden}. Bu sorunu "
                             "gidererek ve bütün kurallara uyarak mesajı baştan yaz. Yalnızca "
                             "mesajın metnini yaz."}]
        cikti.write(json.dumps(satir, ensure_ascii=False) + "\n")
        cikti.flush()
    return 0


def ilanlari_analiz_et(ilanlar, ayarlar):
    """İlanları yapay zekaya değerlendirtir ve (sonuçlar, hata) döndürür. Sonuçlar ilan anahtarından
    analize giden bir sözlüktür; değerlendirilemeyen ilan sözlükte yer almaz ve hata nedenini
    anlatır. Bütün ilanlar değerlendirildiyse hata None olur. Modelin yazdığı başvuru mesajı
    denetimden geçerse analizin "mesaj" alanına konur."""
    if not ilanlar:
        return {}, None
    yz = ayarlar.get("yapay_zeka") or {}
    profil, model = (yz.get("profil") or "").strip(), (yz.get("model") or "").strip()
    python = yz.get("python") or str(MODEL_PYTHON)
    if not (profil and model):
        return {}, "Ayarlar.json'daki yapay_zeka ayarı eksik (model ve profil gerekir)"
    if not os.access(python, os.X_OK):
        return {}, f"modelin Python'u bulunamadı ({python})"
    sablon = (ayarlar.get("hazir_mesaj") or "").strip()
    kayit = baglanti_kaydi_oku()
    hazir = {x["anahtar"]: hazir_metin(sablon, x) for x in ilanlar
             if sablon and yz.get("kisisel_mesaj", True) is not False and mesaj_gerekli_mi(x, kayit)}
    istek = {"model": model, "surum": yz.get("surum"), "talimat": TALIMAT.replace("{profil}", profil),
             "mesaj_talimati": MESAJ_TALIMATI.replace("{profil}", profil),
             "profil": profil, "sablon": sablon,
             "ilanlar": [dict({k: x.get(k, "") for k in ("anahtar", "veren", "baslik", "detay")},
                              hazir=hazir.get(x["anahtar"], ""),
                              kanal="telefon" if iletisim_bul(x)[0] else "eposta") for x in ilanlar]}
    metinler = {x["anahtar"]: ilan_metni(x) for x in ilanlar}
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
                    if not s:
                        continue
                    sonuclar[v["anahtar"]] = s
                    if s["tur"] == "Isveren" and v.get("mesaj_ham") and v["anahtar"] in hazir:
                        kaynak = "\n".join((hazir[v["anahtar"]], profil, metinler[v["anahtar"]]))
                        mesaj, neden = mesaj_dogrula(v["mesaj_ham"], sablon, kaynak)
                        redler = "; ".join(map(str, v.get("mesaj_redleri") or []))
                        if mesaj:
                            s["mesaj"] = mesaj
                            if redler:
                                gunluk(f"yapay zeka başvuru mesajını yeniden yazdı ({redler})")
                        else:
                            gunluk(f"yapay zekanın yazdığı başvuru mesajı denetimden geçmedi "
                                   f"({redler or neden}); hazır mesaj kullanılacak")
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
            # Büyük harfle yazılmış adreslerdeki "İ" ve yanlış yazılmış "ı" adreste "i"dir.
            eposta = m.group(0).replace("İ", "i").lower().replace("ı", "i")
            break
    return cep, eposta


def hazir_metin(sablon, ilan):
    # Başlığın sonundaki nokta ve benzeri işaretler atılır, yoksa cümlenin ortasında kalırdı.
    baslik = buyuk_harfi_duzelt(re.sub(r"[\s.,;:!]+$", "", ilan.get("baslik") or ""))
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


def eposta_gecerli_mi(adres):
    # Otomatik gönderim için adres sade ve eksiksiz olmalıdır; değilse kullanıcı elle gönderir.
    return bool(re.fullmatch(r"[a-z0-9._%+\-]+@[a-z0-9\-]+(?:\.[a-z0-9\-]+)*\.[a-z]{2,}",
                             adres or ""))


def cep_yaz(cep):
    # 905321234567 -> 0532 123 45 67
    return f"0{cep[2:5]} {cep[5:8]} {cep[8:10]} {cep[10:]}"


def hazir_mesaj_satirlari(ilan, sablon, kayit, kapsam, eposta_acik, simdi):
    """İlanın altına konacak hazır mesaj satırlarını döndürür ve hazır mesaj verilen cep
    telefonunu ve e-postayı kayda ekler. Otomatik başvuru açıksa (kapsam) ve ilan kapsamdaysa
    cep telefonunun, cep telefonu yoksa ve Gmail bağlıysa (eposta_acik) e-postanın kaydına
    gönderilecek başvuru da eklenir. Kaydı diske main() yazar."""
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
    # Yapay zekanın bu ilan için yazdığı mesaj; yoksa (yazılmadıysa ya da denetimden geçmediyse)
    # hazır mesaj olduğu gibi.
    metin = (ilan.get("analiz") or {}).get("mesaj") or hazir_metin(sablon, ilan)
    if (cep or (eposta_acik and eposta_gecerli_mi(eposta))) and basvuru_kapsaminda_mi(ilan, kapsam):
        tur, deger = ("telefon", cep) if cep else ("eposta", eposta)
        b = kayit[tur][deger].setdefault("basvuru", {"durum": "bekliyor", "deneme": 0,
                                                     "metin": metin})
        if b["durum"] == "bekliyor":
            bas, son = BASVURU_SAATLERI
            nereye = (f"*WHATSAPP* ile {cep_yaz(cep)} numarasına" if cep
                      else f"*E-POSTA* ile {eposta} adresine (ilanda cep telefonu yok)")
            return [f"Otomatik başvuru: {nereye}, hafta içi {bas:02d}.00-{son:02d}.00 arasında "
                    "gönderilecek; gönderilince haber verilecek."]
        if b["durum"] == "gonderildi":
            return [f'Otomatik başvuru {"*WHATSAPP*" if cep else "*E-POSTA*"} ile gönderildi '
                    f'({b.get("zaman", "")}).']
        # Bırakılan ya da iptal edilen başvuru: bağlantı elle gönderim için verilir.
    if cep:
        return ["Hazır mesaj (dokun, sohbet mesajla açılır; gönder'e sen bas):",
                wa_baglantisi(cep, metin)]
    return [f"Hazır mesaj (cep telefonu yok, e-postayla elle gönder): {eposta}", metin]

# ---------------------------------------------------------------- mesaj


def uygunluk_sirasi(ilan):
    return UYGUNLUK_SIRASI.get((ilan.get("analiz") or {}).get("uygunluk"), len(UYGUNLUK_SIRASI))


def mesaj_olustur(liste, eksik, kacirma, simdi, hazir=None):
    # hazir verilirse (hazır metin, bağlantı kaydı, otomatik başvuru kapsamı, Gmail'in bağlı
    # olup olmadığı) her ilanın altına hazır mesaj eklenir.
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

# Sayfanın o anki durumunu tek seferde okur: #main, #pane-side, footer'daki yazı kutusu ve
# data-id taşıyan son mesaj satırları. WhatsApp Web Aralık 2026'da mesaj kimliklerinin "true_"
# önekini ve simgelerin data-icon özniteliğini kaldırdı; bu yüzden bir mesajın gittiği, yalnızca
# gönderilen mesajlarda bulunan durum etiketinden (Gönderildi, İletildi, Okundu) anlaşılır.
DURUM_JS = r"""(() => {
  const q = s => document.querySelector(s);
  const yazi = e => e ? (e.innerText || '').replace(/[‎‏]/g, '').trim() : '';
  const kutu = q('#main footer [contenteditable="true"]')
            || q('footer [contenteditable="true"][role="textbox"]');
  const gitti = ['gönderildi', 'iletildi', 'teslim edildi', 'okundu', 'oynatıldı',
                 'sent', 'delivered', 'read', 'played'];
  const bekleyen = ['beklemede', 'bekliyor', 'pending'];
  const etiketler = e => [...e.querySelectorAll('[aria-label]')].map(
    x => x.getAttribute('aria-label').trim().toLocaleLowerCase('tr'));
  const mesajlar = [...document.querySelectorAll('#main [data-id]')].slice(-12).map(e => ({
    kimlik: e.getAttribute('data-id'),
    yazi: yazi(e).slice(0, 2000),
    gitti: etiketler(e).some(x => gitti.includes(x)),
    bekliyor: etiketler(e).some(x => bekleyen.includes(x))
  }));
  const panel = q('#main [data-testid="conversation-panel-messages"]');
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
    mesajlar,
    govde: (panel ? yazi(panel) : yazi(q('#main')).replace(yazi(q('#main footer')), '')).slice(-30000),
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
  const s = [...document.querySelectorAll('#main footer svg title')]
              .find(x => /ic-send/.test(x.textContent));
  const b = ((i || s) && (i || s).closest('button, [role="button"]'))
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


def yeni_mesaj_bul(d, baslangic, onceki_kimlikler):
    # Gönderilen mesajın sohbetteki satırı. Karşı taraf hemen otomatik yanıt vermiş olabileceği
    # için yalnızca son satıra değil, son satırların hepsine bakılır.
    return next((m for m in reversed(d.get("mesajlar") or [])
                 if m["kimlik"] not in onceki_kimlikler and baslangic in sade(m["yazi"])), None)


def mesaj_basi(metin):
    # Uzun mesajlar sohbette kısaltılarak gösterildiği için yalnızca başı karşılaştırılır.
    return sade(metin.splitlines()[0])[:120]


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
    hata = whatsapp_web_gonder(kendi, metin, okunmadi=True)
    if hata == WHATSAPP_BELIRSIZ and whatsapp_dogrula(kendi, metin) == "gitti":
        return None
    return hata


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
    kontrole_al("telefon", cep)
    # İlanı verenin sohbeti okunmadı olarak işaretlenmez; o işaret yalnızca kendi sohbet içindir.
    hata = whatsapp_web_gonder(cep, metin, okunmadi=False)
    if hata == WHATSAPP_BELIRSIZ and whatsapp_dogrula(cep, metin) == "gitti":
        return None
    return hata


def kontrole_al(tur, deger, **ek):
    # Gönderimden hemen önce diske "kontrol" yazılır. Bilgisayar tam gönderirken kapansa bile bir
    # sonraki başlatma mesajı yeniden göndermek yerine önce gidip gitmediğine bakar.
    kayit = baglanti_kaydi_oku()
    kayit[tur][deger]["basvuru"].update(durum="kontrol", kontrol_sayisi=0, **ek)
    json_yaz(BAGLANTI_VERILENLER, kayit)


def whatsapp_dogrula(numara, metin):
    """Sohbeti yeniden açıp mesajın orada olup olmadığına bakar; hiçbir şey yazmaz ve göndermez.
    "gitti", "bekliyor" (sohbette ama sunucuya ulaşmamış), "yok", "bos" (sohbette hiç mesaj
    görünmüyor) ya da bakılamadıysa None döndürür."""
    basi, d = mesaj_basi(metin), {}
    try:
        c = Chrome(WHATSAPP_PROFILI)
    except OSError:
        return None
    try:
        c.sayfaya_baglan()
        c.komut("Page.navigate", {"url": f"{WHATSAPP_WEB}send?phone={numara}"})
        bitis = time.time() + SOHBET_SURESI_SN
        while d.get("durum") != "sohbet":
            if time.time() > bitis:
                return None
            time.sleep(2)
            d = c.js(DURUM_JS) or {}
        bitis = time.time() + DOGRULAMA_SURESI_SN
        while time.time() < bitis:
            time.sleep(2)
            d = c.js(DURUM_JS) or {}
            m = yeni_mesaj_bul(d, basi, ())
            if m and m["gitti"]:
                return "gitti"
        if d.get("durum") != "sohbet":
            return None
        if m:
            return "bekliyor" if m["bekliyor"] else "gitti"
        # Sayfa yapısı değişip satırlar bulunamasa bile mesajın yazısı sohbette görünüyorsa mesaj
        # yeniden gönderilmez.
        if basi in sade(d.get("govde")):
            return "gitti"
        return "yok" if d.get("mesajlar") else "bos"
    except (ConnectionError, TimeoutError, RuntimeError, OSError):
        return None
    finally:
        c.kapat()


# ---------------------------------------------------------------- e-posta


def eposta_ayari(ayarlar):
    # --eposta-bagla ile bağlanan Gmail adresi; bağlı değilse None.
    e = ayarlar.get("eposta")
    return e if isinstance(e, dict) and eposta_gecerli_mi(e.get("gonderen")) else None


def eposta_sifresi_oku(adres):
    if MAC:
        r = subprocess.run(["/usr/bin/security", "find-generic-password", "-a", adres, "-s",
                            EPOSTA_ANAHTARI, "-w"], capture_output=True, text=True)
        return r.stdout.strip() if r.returncode == 0 else ""
    try:
        return EPOSTA_SIFRE_DOSYASI.read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def eposta_sifresi_yaz(adres, sifre):
    if MAC:
        # Şifre komut satırında görünmesin diye security'ye standart girdiden verilir.
        komut = f'add-generic-password -U -a "{adres}" -s "{EPOSTA_ANAHTARI}" -w "{sifre}"\n'
        subprocess.run(["/usr/bin/security", "-i"], input=komut, capture_output=True, text=True)
        if eposta_sifresi_oku(adres) != sifre:
            raise RuntimeError("uygulama şifresi Anahtar Zinciri'ne yazılamadı")
        return
    gecici = EPOSTA_SIFRE_DOSYASI.with_name("EpostaSifresi.yeni")
    gecici.unlink(missing_ok=True)
    with os.fdopen(os.open(gecici, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as f:
        f.write(sifre)
    os.replace(gecici, EPOSTA_SIFRE_DOSYASI)


def eposta_metni(metin, ayarlar, ek_var):
    """Başvuru mesajını e-posta düzenine getirir: ayrı satırda selam, paragraflar, nasıl
    ulaşılacağı, kapanış ve telefonla e-postanın yazdığı imza. Özgeçmiş ekliyse ekte olduğu yazılır."""
    ayar, cep = eposta_ayari(ayarlar) or {}, numara_duzelt(ayarlar.get("whatsapp_numara"))
    govde = re.sub(r"^\s*Merhaba(?:lar)?\s*[,.!]\s*", "", metin.strip())
    govde = re.sub(r"\s*\b(?:İyi (?:çalışmalar|günler)|Saygılarımla|Saygılar|Kolay gelsin)\b[^.!?\n]*[.!,]?\s*$",
                   "", govde)
    if ek_var:
        govde = re.sub(r"[^.!?\n]*\b[Öö]zgeçmiş[^.!?\n]*[.!?]", "", govde).strip()
    govde = {"i": "İ", "ı": "I"}.get(govde[:1], govde[:1].upper()) + govde[1:]
    if "\n\n" not in govde:
        # Tek paragraflık mesajda tanıtım (ilk iki cümle) ayrı paragraf olur. "3. sınıf" ve "Av."
        # cümle sonu sayılmaz.
        cumleler = re.split(r"(?<=[.!?])(?<!\bAv\.)\s+(?=[A-ZÇĞİÖŞÜ])", govde)
        if len(cumleler) > 3:
            govde = " ".join(cumleler[:2]) + "\n\n" + " ".join(cumleler[2:])
    ulasim = ("Bana aşağıdaki numaradan ya da bu e-postayı yanıtlayarak ulaşabilirsiniz." if cep
              else "Bana bu e-postayı yanıtlayarak ulaşabilirsiniz.")
    imza = [ayar.get("ad"), cep and f"Telefon: {cep_yaz(cep)}",
            ayar.get("gonderen") and f"E-posta: {ayar['gonderen']}"]
    return "\n\n".join(["Merhaba,", govde, ("Özgeçmişimi ekte bulabilirsiniz. " if ek_var else "") + ulasim,
                        "İyi çalışmalar dilerim.", "\n".join(x for x in imza if x)]).strip()


def eposta_kimligi(ayar):
    return make_msgid(domain=ayar["gonderen"].split("@")[1])


def eposta_dogrula(ayar, sifre, kimlik):
    """E-postanın Gmail'in Gönderilmiş klasöründe olup olmadığına bakar: "gitti", "yok" ya da
    bakılamadıysa None. Klasör salt okunur açılır ve yalnızca bu kimlik aranır."""
    s = None
    try:
        s = imaplib.IMAP4_SSL(*EPOSTA_OKUMA_SUNUCUSU, ssl_context=ssl.create_default_context(),
                              timeout=60)
        s.login(ayar["gonderen"], sifre)
        klasor = next((re.search(rb'"[^"]*" ("?.+"?)$', x).group(1) for x in s.list()[1]
                       if x and rb"\Sent" in x), None)
        if not klasor or s.select(klasor.decode("ascii"), readonly=True)[0] != "OK":
            return None
        durum, sonuc = s.search(None, "HEADER", "Message-ID", f'"{kimlik}"')
        return None if durum != "OK" else "gitti" if sonuc and sonuc[0] else "yok"
    except (imaplib.IMAP4.error, OSError, AttributeError):
        return None
    finally:
        if s is not None:
            try:
                s.logout()
            except (imaplib.IMAP4.error, OSError):
                pass


def eposta_yolla(ayar, sifre, alici, konu, metin, ek=None, kimlik=None):
    """E-postayı Gmail'in SMTP sunucusundan gönderir. Sunucu kabul ettiyse None, değilse
    nedenini döndürür. Doğrudan çağrılmaz: eposta_basvuru_gonder() ve eposta_bagla() alıcıyı
    denetledikten sonra çağırır."""
    m = EmailMessage()
    m["From"] = formataddr((ayar.get("ad") or "", ayar["gonderen"]))
    m["To"] = alici
    m["Subject"] = re.sub(r"\s+", " ", konu).strip()[:150]
    m["Date"] = formatdate(localtime=True)
    m["Message-ID"] = kimlik or eposta_kimligi(ayar)
    m.set_content(metin)
    if ek:
        m.add_attachment(ek, maintype="application", subtype="pdf", filename="Ozgecmis.pdf")
    s = None
    try:
        try:
            s = smtplib.SMTP_SSL(*EPOSTA_SUNUCUSU, timeout=60, context=ssl.create_default_context())
            s.login(ayar["gonderen"], sifre)
        except smtplib.SMTPAuthenticationError as e:
            # 5xx kesin ret, 4xx Gmail'in geçici reddidir.
            return EPOSTA_GIRIS_YOK if e.smtp_code >= 500 else f"{EPOSTA_AG_YOK} ({e.smtp_code})"
        except (smtplib.SMTPException, OSError) as e:
            return f"{EPOSTA_AG_YOK} ({e})"
        try:
            s.send_message(m)
        except smtplib.SMTPRecipientsRefused as e:
            kod = next(iter(e.recipients.values()))[0]
            return EPOSTA_ADRES_YOK if kod >= 500 else f"alıcının sunucusu şu an kabul etmiyor ({kod})"
        except smtplib.SMTPResponseException as e:
            return f"Gmail e-postayı kabul etmedi ({e.smtp_code})"
        except (smtplib.SMTPException, OSError):
            return EPOSTA_BELIRSIZ
        return None
    finally:
        if s is not None:
            s.close()


def eposta_basvuru_gonder(adres, metin, baslik):
    """Otomatik başvuruyu ilanı verene e-postayla gönderir. Yalnızca otomatik_basvuru açıkken
    ve adres BaglantiVerilenler.json'da gönderilmeyi bekleyen bir başvuruya aitse gönderir.
    (gönderilen metin, None) ya da (None, neden) döndürür."""
    ayarlar = oku_json(AYARLAR, {})
    if ayarlar.get("otomatik_basvuru") not in BASVURU_KAPSAMLARI:
        return None, "gönderim durduruldu: otomatik başvuru Ayarlar.json'da kapalı"
    b = baglanti_kaydi_oku()["eposta"].get(adres, {}).get("basvuru") or {}
    if not eposta_gecerli_mi(adres) or b.get("durum") != "bekliyor" or b.get("metin") != metin:
        return None, "gönderim durduruldu: adres gönderilmeyi bekleyen bir başvuruya ait değil"
    ayar = eposta_ayari(ayarlar)
    sifre = eposta_sifresi_oku(ayar["gonderen"]) if ayar else ""
    if not sifre:
        return None, EPOSTA_GIRIS_YOK
    try:
        ek = OZGECMIS.read_bytes() if OZGECMIS.exists() else None
    except OSError as e:
        return None, f"özgeçmiş okunamadı ({e})"
    govde = eposta_metni(metin, ayarlar, bool(ek))
    giden, kimlik = govde + ("\n(Ek: özgeçmiş)" if ek else ""), eposta_kimligi(ayar)
    kontrole_al("eposta", adres, kimlik=kimlik, giden=giden)
    konu = "İş başvurusu: " + buyuk_harfi_duzelt(" ".join(baslik.split())).rstrip(". ")
    hata = eposta_yolla(ayar, sifre, adres, konu, govde, ek, kimlik)
    if hata == EPOSTA_BELIRSIZ:
        time.sleep(EPOSTA_KONTROL_SN)
        if eposta_dogrula(ayar, sifre, kimlik) == "gitti":
            hata = None
    return (None, hata) if hata else (giden, None)


def ozgecmis_al(yol):
    # Özgeçmiş betiğin klasörüne kopyalanır: macOS arka planda Masaüstü ve Belgeler'i okutmaz.
    kaynak = Path(yol.strip().strip("'\"").replace("\\ ", " ")).expanduser()
    veri = kaynak.read_bytes()
    if not veri.startswith(b"%PDF"):
        raise ValueError("dosya PDF değil")
    if len(veri) > OZGECMIS_EN_BUYUK_MB * 2 ** 20:
        raise ValueError(f"dosya {OZGECMIS_EN_BUYUK_MB} MB'den büyük")
    OZGECMIS.write_bytes(veri)


def eposta_bagla(ayarlar):
    """Gmail adresini bağlar: uygulama şifresini sorar, kullanıcının kendisine bir deneme
    e-postası göndererek dener ve ancak başarılıysa kaydeder. Başarılıysa True döner."""
    onceki = ayarlar.get("eposta") if isinstance(ayarlar.get("eposta"), dict) else {}
    print("Cep telefonu olmayan ilanlara başvurular bu Gmail adresinden e-postayla gönderilecek.\n"
          "Bunun için hesabın parolası değil, Google'ın verdiği 16 harflik uygulama şifresi gerekir:\n"
          "   1. Hesapta 2 Adımlı Doğrulama açık olmalı: https://myaccount.google.com/security\n"
          "   2. Şifreyi oluştur: https://myaccount.google.com/apppasswords\n")
    var = onceki.get("gonderen", "")
    adres = sor("Gmail adresin" + (f" [{var}]" if var else "") + ": ", var).lower()
    if not eposta_gecerli_mi(adres):
        print("Adres anlaşılamadı; komutu yeniden çalıştır.")
        return False
    var = onceki.get("ad", "")
    ad = sor("E-postada gönderen olarak görünecek ad soyad" + (f" [{var}]" if var else "") + ": ", var)
    if OZGECMIS.exists():
        print("Özgeçmiş zaten var (Ozgecmis.pdf), e-postalara eklenecek.")
    yol = sor("Özgeçmişinin PDF'i (dosyayı bu pencereye sürükle; "
              + ("değiştirmeyeceksen" if OZGECMIS.exists() else "eklemeyeceksen") + " boş bırak): ")
    if yol:
        try:
            ozgecmis_al(yol)
        except (OSError, ValueError) as e:
            print(f"Özgeçmiş alınamadı: {e}. Komutu yeniden çalıştır.")
            return False
    sifre = re.sub(r"\s", "", getpass.getpass("Uygulama şifresi (yazarken görünmez): ")).lower()
    if not re.fullmatch(r"[a-z]{16}", sifre):
        print("Uygulama şifresi 16 harften oluşur; hesabın kendi parolasını yazma. "
              "Hiçbir şey kaydedilmedi.")
        return False
    ayar = {"gonderen": adres, "ad": ad}
    ek = OZGECMIS.read_bytes() if OZGECMIS.exists() else None
    print("Kendine bir deneme e-postası gönderiliyor...", flush=True)
    hata = eposta_yolla(ayar, sifre, adres, "Baro ilan takibi: deneme e-postası",
                        "Bu e-posta, başvuruların bu adresten gönderilebildiğini doğrulamak için "
                        "yalnızca sana gönderildi." + (" Özgeçmişin ekte." if ek else ""), ek)
    if hata:
        print(f"Olmadı: {hata}. Şifre kaydedilmedi.")
        return False
    eposta_sifresi_yaz(adres, sifre)
    ayarlar["eposta"] = ayar
    json_yaz(AYARLAR, ayarlar)
    print(f"Gmail bağlandı. Deneme e-postası {adres} adresinin gelen kutusunda.")
    if ayarlar.get("otomatik_basvuru") not in BASVURU_KAPSAMLARI:
        print("Otomatik başvuru şu an kapalı; Ayarlar.json'da otomatik_basvuru açılmadan "
              "e-posta gönderilmez.")
    return True

# ---------------------------------------------------------------- WhatsApp Web ile gönderim


def whatsapp_web_gonder(numara, metin, okunmadi):
    """Mesajı başsız Chrome'da WhatsApp Web üzerinden verilen numaraya gönderir. Doğrudan
    çağrılmaz; whatsapp_gonder() ve basvuru_gonder() numarayı denetledikten sonra çağırır.

    Ekranda pencere açılmaz, WhatsApp uygulaması açılmaz, kullanıcının işi bölünmez.
    Başarılıysa None, değilse nedenini döndürür. Mesaj, WhatsApp Web'in yazı kutusundan
    çıkıp sohbette Gönderildi, İletildi ya da Okundu işaretiyle görününce gönderilmiş sayılır.
    Kutudan çıktığı hâlde bu görülemezse WHATSAPP_BELIRSIZ döner; mesaj yeniden gönderilmemelidir.
    """
    url = f"{WHATSAPP_WEB}send?phone={numara}&text={quote(metin, safe='')}"
    ilk_satir = mesaj_basi(metin)
    enter_basildi = False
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
        # Eski mesajlar yazı kutusundan sonra yüklenir; eski bir mesaj yenisi sanılmasın diye
        # görünmeleri beklenir (boş bir sohbette süre dolunca devam edilir).
        bitis = time.time() + MESAJ_YUKLEME_SN
        while not d.get("mesajlar") and time.time() < bitis:
            time.sleep(2)
            d = c.js(DURUM_JS) or {}
        time.sleep(3)
        d = c.js(DURUM_JS) or {}
        if ilk_satir not in sade(d.get("kutu")):
            return "mesaj gönderilmeden önce yazı kutusundan kayboldu"
        onceki_kimlikler = {m["kimlik"] for m in d.get("mesajlar") or []}
        baslik = d.get("baslik", "")

        # 2) Enter'a basılır. Tuş doğrudan sayfaya gider, ekrana ya da klavyeye dokunmaz.
        c.js(KUTUYA_ODAKLAN_JS)
        enter_basildi = True
        c.tus("Enter", 13, "\r")
        gonderme_zamani = time.time()
        dugmeye_basildi, sonuc = False, None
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
            yeni = yeni_mesaj_bul(d, ilk_satir, onceki_kimlikler)
            if yeni and yeni["gitti"]:
                break  # mesaj sohbette ve sunucuya ulaşmış
        else:
            if ilk_satir in sade(d.get("kutu")):
                return GITMEDI
            # Mesaj WhatsApp Web'in kuyruğunda olabilir; Chrome bir sonraki açılışında gönderir.
            # Yeniden gönderilmez, yoksa aynı mesaj iki kez gidebilir.
            sonuc = WHATSAPP_BELIRSIZ
            gunluk("Gönderim doğrulanamadı (" + ("mesaj sohbette ama gönderildi işareti görülmedi"
                   if yeni_mesaj_bul(d, ilk_satir, onceki_kimlikler) else
                   "yazı kutusu boşaldı ama mesaj sohbette görülemedi") + ")")
            time.sleep(10)
        if okunmadi:
            okunmadi_isaretle(c, baslik)
            time.sleep(3)  # işaretin sunucuya ulaşması beklenir
        else:
            time.sleep(5)  # mesajın kuyruktan sunucuya ulaşması için kısa bir süre
        return sonuc
    except (ConnectionError, TimeoutError, RuntimeError, OSError) as e:
        if enter_basildi and not okunmadi:
            return WHATSAPP_BELIRSIZ  # mesaj gitmiş olabilir; ilanı verene ikinci kez yazılmaz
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

# ---------------------------------------------------------------- kurulum (--kur)
# Kurulum tek komutla yapılır ve yeniden çalıştırılırsa yapılmış adımları atlar. Her şey betiğin
# klasörüne (ModelOrtami, Araclar/uv, Ayarlar.json) ve kullanıcının kendi zamanlayıcısına kurulur;
# yönetici parolası istenmez, bilgisayarın sistem Python'una paket kurulmaz.


def sor(soru, varsayilan=""):
    try:
        yanit = input(soru).strip()
    except EOFError:
        raise SystemExit("\nKurulum yarıda bırakıldı: soruya yanıt verilmedi.")
    return yanit or varsayilan


def evet_mi(soru, varsayilan=True):
    while True:
        y = sor(soru + (" [E/h] " if varsayilan else " [e/H] ")).lower()
        if not y:
            return varsayilan
        if y in ("e", "evet", "y", "yes"):
            return True
        if y in ("h", "hayır", "hayir", "n", "no"):
            return False


def adim(metin):
    print(f"\n== {metin}", flush=True)


def komut_calistir(komut, ortam=None):
    # Komutun çıktısı (indirme çubukları gibi) doğrudan terminalde görünür.
    komut = [str(x) for x in komut]
    print("   " + " ".join(komut), flush=True)
    r = subprocess.run(komut, env=ortam)
    if r.returncode:
        raise RuntimeError(f"komut başarısız oldu (çıkış kodu {r.returncode}): {komut[0]}")


def toplam_bellek_gb():
    try:
        if MAC:
            r = subprocess.run(["sysctl", "-n", "hw.memsize"], capture_output=True, text=True)
            return int(r.stdout) / 2 ** 30
        with open("/proc/meminfo", encoding="utf-8") as f:
            for satir in f:
                if satir.startswith("MemTotal:"):
                    return int(satir.split()[1]) / 2 ** 20
    except (OSError, ValueError):
        pass
    return 0.0


def nvidia_bilgisi():
    # En büyük NVIDIA ekran kartının belleği (GB) ve sürücünün CUDA ana sürümü; kart yoksa None.
    if not shutil.which("nvidia-smi"):
        return None
    try:
        bellek = subprocess.run(["nvidia-smi", "--query-gpu=memory.total",
                                 "--format=csv,noheader,nounits"], capture_output=True,
                                text=True, timeout=30).stdout.split()
        ozet = subprocess.run(["nvidia-smi"], capture_output=True, text=True, timeout=30).stdout
    except (OSError, subprocess.TimeoutExpired):
        return None
    cuda = re.search(r"CUDA Version:\s*(\d+)", ozet)
    bellek = [int(x) for x in bellek if x.isdigit()]
    return (max(bellek) / 1024, int(cuda.group(1))) if bellek and cuda else None


def mlx_paketi():
    """Bu bilgisayara kurulacak MLX paketini döndürür: (paket, None) ya da model bu bilgisayarda
    çalışamıyorsa (None, neden)."""
    bellek = toplam_bellek_gb()
    if MAC:
        if platform.machine() != "arm64":
            return None, ("model Apple Silicon (M1 ya da daha yeni) işlemcili bir Mac ister; bu Mac "
                          "Intel işlemcili")
        surum = platform.mac_ver()[0] or "0"
        if int(surum.split(".")[0]) < 15:
            return None, f"model ortamı macOS 15 ya da daha yenisini ister (bu Mac: macOS {surum})"
        if bellek < EN_AZ_BELLEK_GB - 0.5:
            return None, (f"model en az {EN_AZ_BELLEK_GB} GB bellek ister (bu Mac: "
                          f"{bellek:.0f} GB)")
        return f"mlx=={MLX_SURUMU}", None
    if platform.machine() not in ("x86_64", "aarch64"):
        return None, f"MLX bu işlemci için yok ({platform.machine()})"
    glibc = os.confstr("CS_GNU_LIBC_VERSION") if "CS_GNU_LIBC_VERSION" in os.confstr_names else ""
    m = re.search(r"(\d+)\.(\d+)", glibc or "")
    if not m or (int(m.group(1)), int(m.group(2))) < (2, 39):
        return None, ("MLX bu Linux'ta kurulamaz: glibc 2.39 ya da daha yenisi gerekir (Ubuntu "
                      f"24.04, Debian 13, Fedora 40 ya da daha yenisi); bu sistemde: "
                      f"{glibc or 'bilinmiyor'}")
    gpu = nvidia_bilgisi()
    if gpu and gpu[0] >= 20:
        return f"mlx[cuda{13 if gpu[1] >= 13 else 12}]=={MLX_SURUMU}", None
    kart = f"bu bilgisayardaki kartın belleği {gpu[0]:.0f} GB" if gpu else "NVIDIA kartı bulunamadı"
    return None, ("model Linux'ta en az 20 GB belleği olan bir NVIDIA ekran kartı ister "
                  f"({kart}). İşlemcide çalıştırıldığında bir ilanın değerlendirilmesi "
                  "kullanılamayacak kadar uzun sürer.")


def uv_bul():
    adaylar = [shutil.which("uv"), str(UV_KOPYASI), str(Path.home() / ".local" / "bin" / "uv"),
               str(Path.home() / ".cargo" / "bin" / "uv"), "/opt/homebrew/bin/uv",
               "/usr/local/bin/uv"]
    return next((a for a in adaylar if a and os.access(a, os.X_OK)), None)


def indir(url, zaman_asimi=120):
    istek = urllib.request.Request(url, headers={"User-Agent": "BaroIlanTakibi-kurulum"})
    with urllib.request.urlopen(istek, timeout=zaman_asimi) as yanit:
        return yanit.read()


def uv_indir():
    """uv'nin resmî sürümünü GitHub'dan indirir, yayımlanan SHA-256 özetiyle doğrular ve
    UV_KOPYASI'na koyar. uv, model ortamı için Python'u ve paketleri kurar."""
    mimari = {"arm64": "aarch64", "aarch64": "aarch64", "x86_64": "x86_64",
              "amd64": "x86_64"}.get(platform.machine().lower())
    if not mimari:
        raise RuntimeError(f"uv bu işlemci için yok ({platform.machine()})")
    ad = f"uv-{mimari}-{'apple-darwin' if MAC else 'unknown-linux-gnu'}"
    url = f"https://github.com/astral-sh/uv/releases/latest/download/{ad}.tar.gz"
    print(f"   {url}", flush=True)
    veri = indir(url)
    beklenen = indir(url + ".sha256").decode().split()[0].lower()
    if hashlib.sha256(veri).hexdigest() != beklenen:
        raise RuntimeError("indirilen uv'nin özeti yayımlanan özetle tutmadı; kurulum durduruldu")
    with tarfile.open(fileobj=io.BytesIO(veri), mode="r:gz") as t:
        uye = t.extractfile(f"{ad}/uv")
        if uye is None:
            raise RuntimeError("uv arşivinde beklenen dosya yok")
        icerik = uye.read()
    UV_KOPYASI.parent.mkdir(exist_ok=True)
    gecici = UV_KOPYASI.with_name("uv.indiriliyor")
    gecici.write_bytes(icerik)
    gecici.chmod(0o755)
    os.replace(gecici, UV_KOPYASI)
    return str(UV_KOPYASI)


def model_ortami_calisiyor_mu():
    if not os.access(MODEL_PYTHON, os.X_OK):
        return False
    r = subprocess.run([str(MODEL_PYTHON), "-c", "import mlx.core, mlx_lm"], capture_output=True)
    return r.returncode == 0


def model_ortamini_kur(paket):
    if model_ortami_calisiyor_mu():
        print("Model ortamı zaten kurulu.")
        return
    uv = uv_bul()
    if not uv:
        print("uv bulunamadı; resmî sürümü indiriliyor (yaklaşık 20 MB).")
        uv = uv_indir()
    ortam_klasoru = MODEL_PYTHON.parent.parent
    if ortam_klasoru.exists():
        shutil.rmtree(ortam_klasoru)  # yarım kalmış bir kurulum
    print("Model ortamı kuruluyor: Python ve MLX paketleri indirilecek (birkaç yüz MB).")
    komut_calistir([uv, "venv", "--python", MODEL_PYTHON_SURUMU, ortam_klasoru])
    komut_calistir([uv, "pip", "install", "--python", MODEL_PYTHON, f"mlx-lm=={MLX_LM_SURUMU}",
                    paket, *YARDIMCI_PAKETLER])
    if not model_ortami_calisiyor_mu():
        raise RuntimeError("model ortamı kuruldu ama MLX yüklenemiyor")


MODEL_DENETIM_KODU = r"""
import json, sys
from pathlib import Path
from huggingface_hub import snapshot_download
try:
    yol = Path(snapshot_download(sys.argv[1], revision=sys.argv[2] or None, local_files_only=True))
except Exception:
    sys.exit(1)
dizin = yol / "model.safetensors.index.json"
dosyalar = set(json.loads(dizin.read_text())["weight_map"].values()) if dizin.exists() else set()
gerekli = {"config.json"} | (dosyalar or {"model.safetensors"})
sys.exit(0 if all((yol / f).exists() for f in gerekli) else 1)
"""


def model_indirildi_mi(model, surum):
    r = subprocess.run([str(MODEL_PYTHON), "-c", MODEL_DENETIM_KODU, model, surum or ""],
                       capture_output=True, env=dict(os.environ, HF_HUB_OFFLINE="1"))
    return r.returncode == 0


def modeli_indir(model, surum):
    if model_indirildi_mi(model, surum):
        print(f"Model zaten indirilmiş ({model}).")
        return True
    bos = shutil.disk_usage(Path.home()).free / 2 ** 30
    if bos < MODEL_BOYUTU_GB + 4:
        raise RuntimeError(f"model için diskte en az {MODEL_BOYUTU_GB + 4} GB boş yer gerekir "
                           f"(şu an {bos:.0f} GB boş)")
    print(f"Model ({model}) yaklaşık {MODEL_BOYUTU_GB} GB. Diskte {bos:.0f} GB boş yer var. "
          "Model bir kez indirilir, sonra internetsiz çalışır.")
    if not evet_mi("Model şimdi indirilsin mi?"):
        return False
    komut_calistir([MODEL_PYTHON, "-c", "import sys; from huggingface_hub import "
                    "snapshot_download; snapshot_download(sys.argv[1], revision=sys.argv[2] or None)",
                    model, surum or ""], ortam=dict(os.environ, HF_HUB_DISABLE_TELEMETRY="1"))
    if not model_indirildi_mi(model, surum):
        raise RuntimeError("model indirildi ama dosyaları eksik görünüyor; komutu yeniden çalıştırın")
    return True


def numara_duzelt(ham):
    # 0532..., 532..., +90 532... ya da 90532... biçimlerini 90532XXXXXXX biçimine getirir.
    r = re.sub(r"\D", "", ham or "")
    if r.startswith("0"):
        r = "9" + r
    elif r.startswith("5") and len(r) == 10:
        r = "90" + r
    return r if re.fullmatch(r"905\d{9}", r) else None


def ayarlari_hazirla():
    """Ayarlar.json yoksa birkaç soruyla oluşturur; varsa yalnızca eksik yapay zeka ayarlarını
    tamamlar ve kullanıcının yazdıklarına dokunmaz."""
    ayarlar = oku_json(AYARLAR, None)
    ornek = oku_json(KLASOR / "AyarlarOrnek.json", {})
    yeni = ayarlar is None
    if yeni:
        print("Ayar dosyası (Ayarlar.json) oluşturuluyor. Bilgilerin yalnızca bu bilgisayarda "
              "kalır, GitHub'a gönderilmez.\n")
        while True:
            ham = sor("1) WhatsApp numaran. Günlük ilan mesajı kendi sohbetine bu numarayla gelir "
                      "(örnek: 0532 123 45 67; boş bırakırsan WhatsApp kullanılmaz): ")
            numara = numara_duzelt(ham) if ham else ""
            if numara is not None:
                break
            print("   Numara anlaşılamadı; 05 ile başlayan cep telefonu numaranı yaz.")
        print("\n2) Kendini birkaç cümleyle anlat. Yapay zeka ilanların sana uygun olup olmadığına "
              "ve başvuru mesajlarına bununla karar verir. Okulunu ve sınıfını ya da mezuniyetini, "
              "nerede yaşadığını ve hangi işlere başvurabileceğini yaz.")
        profil = ""
        while not profil:
            profil = sor("> ")
        print("\n3) İlan verenlere gidecek hazır mesajın. Adını ve okulunu da yaz; yapay zeka bu "
              "mesajı her ilana göre uyarlar. İlanın başlığının geçeceği yere {ilan_basligi} "
              "yazabilirsin. Boş bırakırsan şu örnek kullanılır:\n   "
              + ornek.get("hazir_mesaj", ""))
        hazir = sor("> ", ornek.get("hazir_mesaj", ""))
        ayarlar = {"whatsapp_numara": numara, "kayit_dosyasi": "", "hazir_mesaj": hazir,
                   "otomatik_basvuru": "kapali", "yapay_zeka": {"profil": profil}}
    yz = ayarlar.setdefault("yapay_zeka", {})
    degisti = yeni
    for anahtar, deger in (("model", VARSAYILAN_MODEL), ("surum", VARSAYILAN_SURUM)):
        if not yz.get(anahtar):
            yz[anahtar] = deger
            degisti = True
    if not (yz.get("profil") or "").strip():
        print("Ayarlar.json'da yapay_zeka.profil yok. Kendini birkaç cümleyle anlat (okul, sınıf "
              "ya da mezuniyet, yaşadığın yer, başvurabileceğin işler):")
        while not (yz.get("profil") or "").strip():
            yz["profil"] = sor("> ")
        degisti = True
    if degisti:
        json_yaz(AYARLAR, ayarlar)
        print("Ayarlar.json kaydedildi." if yeni else "Ayarlar.json'daki eksik ayarlar tamamlandı.")
    else:
        print("Ayarlar.json zaten var; dokunulmadı.")
    return ayarlar


def modeli_dene(ayarlar):
    # Uydurma bir ilanla modelin bu bilgisayarda baştan sona çalıştığı denenir; hiçbir şey
    # gönderilmez ve kaydedilmez.
    ornek = {"anahtar": "kurulum-denemesi", "tarih": f"{datetime.now():%d.%m.%Y}",
             "veren": "Örnek Hukuk Bürosu", "baslik": "Büromuza sekreter alınacaktır",
             "detay": "Selçuklu'daki büromuzda tam zamanlı çalışacak sekreter alınacaktır. "
                      "İletişim: 0500 000 00 00", "telefon": "0500 000 00 00", "eposta": ""}
    print("Model uydurma bir ilanla deneniyor (ilk yüklemede birkaç dakika sürebilir)...",
          flush=True)
    sonuc, hata = ilanlari_analiz_et([ornek], ayarlar)
    s = sonuc.get(ornek["anahtar"])
    if not s:
        raise RuntimeError(f"model denenemedi: {hata}")
    print(f'   Örnek ilan: "{ornek["baslik"]}"')
    if s["tur"] == "Isveren":
        print(f'   Değerlendirme: {UYGUNLUK_ADI[s["uygunluk"]]}. {s.get("gerekce", "")}')
    else:
        print(f'   Değerlendirme: tür {s["tur"]} (işveren ilanı beklenirdi)')
    if s.get("mesaj"):
        print("   Yapay zekanın bu ilan için yazdığı başvuru mesajı:\n   "
              + s["mesaj"].replace("\n", "\n   "))


def korumali_klasorde_mi():
    # macOS, arka planda çalışan programların Masaüstü, Belgeler, İndirilenler ve iCloud Drive
    # klasörlerine erişmesini engeller; betik orada zamanlayıcıyla çalışamaz.
    if not MAC:
        return False
    korumali = [Path.home() / ad for ad in ("Desktop", "Documents", "Downloads")]
    korumali.append(Path.home() / "Library" / "Mobile Documents")
    return any(KLASOR == k or k in KLASOR.parents for k in korumali)


def zamanlayici_python():
    return "/usr/bin/python3" if os.access("/usr/bin/python3", os.X_OK) else sys.executable


def zamanlayiciyi_kur():
    """macOS'ta launchd, Linux'ta systemd kullanıcı zamanlayıcısını bu klasöre göre kurar:
    saat 05.00'te, açılışta ve her 15 dakikada bir. Kurulunca betik bir kez hemen çalışır."""
    betik, log = str(KLASOR / "BaroIlanTakibi.py"), str(KLASOR / "Gunluk.log")
    if MAC:
        LAUNCH_AGENTS.mkdir(parents=True, exist_ok=True)
        yol = LAUNCH_AGENTS / f"{LAUNCHD_ETIKETI}.plist"
        icerik = {"Label": LAUNCHD_ETIKETI, "ProgramArguments": [zamanlayici_python(), "-I", betik],
                  "EnvironmentVariables": {"LANG": "tr_TR.UTF-8", "PYTHONIOENCODING": "utf-8"},
                  "ProcessType": "Background", "RunAtLoad": True,
                  "StartCalendarInterval": {"Hour": KONTROL_SAATI, "Minute": 0},
                  "StartInterval": 900, "StandardOutPath": log, "StandardErrorPath": log}
        yol.write_bytes(plistlib.dumps(icerik))
        hedef = f"gui/{os.getuid()}"
        subprocess.run(["launchctl", "bootout", f"{hedef}/{LAUNCHD_ETIKETI}"],
                       capture_output=True)
        r = subprocess.run(["launchctl", "bootstrap", hedef, str(yol)], capture_output=True,
                           text=True)
        if r.returncode:
            raise RuntimeError(f"launchd zamanlayıcısı kurulamadı: {(r.stderr or r.stdout).strip()}")
        print(f"launchd zamanlayıcısı kuruldu ({yol}).")
        return
    SYSTEMD_KLASORU.mkdir(parents=True, exist_ok=True)
    (SYSTEMD_KLASORU / f"{SYSTEMD_ADI}.service").write_text(
        "[Unit]\nDescription=Baro ilan tahtası takibi\n\n[Service]\nType=oneshot\n"
        f'ExecStart={zamanlayici_python()} -I "{betik}"\nEnvironment=LANG=C.UTF-8\n'
        f"StandardOutput=append:{log}\nStandardError=append:{log}\nNice=10\n"
        "TimeoutStartSec=3h\n", encoding="utf-8")
    (SYSTEMD_KLASORU / f"{SYSTEMD_ADI}.timer").write_text(
        "[Unit]\nDescription=Baro ilan tahtası takibi zamanlayıcısı\n\n[Timer]\n"
        f"Unit={SYSTEMD_ADI}.service\nOnCalendar=*-*-* {KONTROL_SAATI:02d}:00:00\n"
        "Persistent=true\nOnStartupSec=1min\nOnUnitActiveSec=15min\nAccuracySec=1min\n\n"
        "[Install]\nWantedBy=timers.target\n", encoding="utf-8")
    for komut in (["systemctl", "--user", "daemon-reload"],
                  ["systemctl", "--user", "enable", "--now", f"{SYSTEMD_ADI}.timer"]):
        r = subprocess.run(komut, capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(f"systemd zamanlayıcısı kurulamadı: {(r.stderr or r.stdout).strip()}")
    print(f"systemd zamanlayıcısı kuruldu ({SYSTEMD_KLASORU / (SYSTEMD_ADI + '.timer')}).")
    print("Bilgisayarda oturum açılmadan da çalışması için (sürekli açık duran ekransız bir "
          f"cihazda) bir kez şunu çalıştır: sudo loginctl enable-linger {os.environ.get('USER', '$USER')}")


def kur(kilit):
    """--kur: kurulumu baştan sona yapar. Başarılıysa 0 döner."""
    print("Baro İlan Takibi kurulumu. Yapılmış adımlar atlanır; komut istendiği kadar yeniden "
          "çalıştırılabilir.")
    adim("1/6 Sistem denetleniyor")
    if korumali_klasorde_mi():
        print(f"Betik macOS'un korumalı bir klasöründe ({KLASOR}). macOS, arka planda çalışan "
              "programların bu klasöre erişmesini engeller. Klasörü şuraya taşıyıp komutu orada "
              f"yeniden çalıştır:\n   {Path.home() / 'Library' / 'Application Support' / 'BaroIlanTakibi'}")
        return 1
    if not os.access(CHROME, os.X_OK):
        print("Google Chrome bulunamadı. Betik ilan tahtasını ve WhatsApp Web'i Chrome ile açar. "
              + ("Chrome'u https://www.google.com/chrome adresinden kurup " if MAC else
                 "Google Chrome'u (.deb ya da .rpm paketi) ya da Chromium'u kurup ")
              + "komutu yeniden çalıştır.")
        return 1
    paket, neden = mlx_paketi()
    if not paket:
        print(f"Yapay zeka modeli bu bilgisayarda çalışamaz: {neden}. Kurulum durduruldu; hiçbir "
              "şey indirilmedi.")
        return 1
    print(f"Sistem uygun: {platform.system()} {platform.machine()}, "
          f"{toplam_bellek_gb():.0f} GB bellek, Chrome bulundu, model paketi {paket}.")
    try:
        adim("2/6 Ayarlar")
        ayarlar = ayarlari_hazirla()
        adim("3/6 Model ortamı")
        model_ortamini_kur(paket)
        adim("4/6 Yapay zeka modeli")
        yz = ayarlar["yapay_zeka"]
        if not modeli_indir(yz["model"], yz.get("surum")):
            print("Model indirilmeden betik ilanları değerlendiremez. Hazır olduğunda komutu "
                  "yeniden çalıştır; yapılmış adımlar atlanır.")
            return 1
        modeli_dene(ayarlar)
        adim("5/6 WhatsApp")
        numara = ayarlar.get("whatsapp_numara")
        if not numara:
            print("Ayarlar.json'da WhatsApp numarası yok; WhatsApp adımı atlandı.")
        elif (evet_mi("WhatsApp Web daha önce bağlanmış görünüyor. Yeniden bağlansın mı?", False)
              if WHATSAPP_PROFILI.exists() else
              evet_mi("WhatsApp Web şimdi bağlansın mı? Telefonla bir QR kodu okutacaksın.")):
            ekran_yok = LINUX and not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"))
            if whatsapp_bagla(terminal=ekran_yok):
                durum = oku_json(DURUM, {"gorulen": {}})
                durum.pop("whatsapp_beklet", None)
                durum.pop("son_whatsapp_hatasi", None)
                kaydet(durum)
                if evet_mi("Kendine bir deneme mesajı gönderilsin mi?"):
                    hata = whatsapp_gonder(numara, "*Baro ilan takibi: kurulum tamamlandı*\n"
                                           "İlan mesajları her sabah bu sohbete gelecek.")
                    print(f"Deneme mesajı gönderilemedi: {hata}" if hata
                          else "Deneme mesajı gönderildi.")
            else:
                print("WhatsApp bağlanamadı. Daha sonra şu komutla bağlayabilirsin:\n   "
                      + BAGLA_KOMUTU)
        if not eposta_ayari(ayarlar) and evet_mi(
                "Cep telefonu olmayan ilanlara e-postayla başvurmak için Gmail bağlansın mı? "
                "(otomatik başvuruyu açacaksan gerekir)", False):
            if not eposta_bagla(ayarlar):
                print("Daha sonra şu komutla bağlayabilirsin:\n   " + EPOSTA_BAGLA_KOMUTU)
        adim("6/6 Zamanlayıcı")
        kilit.close()  # zamanlayıcının hemen yapacağı ilk çalışma kilidi alabilsin
        zamanlayiciyi_kur()
    except (RuntimeError, OSError, urllib.error.URLError) as e:
        print(f"\nKurulum tamamlanamadı: {e}\nSorunu giderip komutu yeniden çalıştır; yapılmış "
              "adımlar atlanır.")
        return 1
    print("\nKurulum tamamlandı. Betik şimdi bir kez çalışıp günün ilk kontrolünü yapacak; "
          f"sonra her gün saat {KONTROL_SAATI:02d}.00'te ilan tahtasına bakacak. Günlük: "
          f"{KLASOR / 'Gunluk.log'}")
    return 0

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
    if bekleyen.get("kontrol"):
        # Önceki gönderimin sonucu bilinmiyor: önce sohbete bakılır, yoksa yeniden gönderilir.
        sonuc = whatsapp_dogrula(numara, bekleyen["metin"])
        bekleyen["kontrol"] += 1
        if sonuc == "gitti":
            hata = None
        elif bekleyen["kontrol"] > YOK_KONTROL_SAYISI.get(sonuc, 10 ** 6):
            bekleyen.pop("kontrol")
            hata = whatsapp_gonder(numara, bekleyen["metin"])
        else:
            kaydet(durum)
            return
    else:
        hata = whatsapp_gonder(numara, bekleyen["metin"])
    if hata == WHATSAPP_BELIRSIZ:
        bekleyen["kontrol"] = 1
        kaydet(durum)
        gunluk("WhatsApp mesajının gidip gitmediği bir sonraki başlatmada kontrol edilecek")
        return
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
    for n in bekleyen.get("sonraki_notlar", []):
        kendine_not_ekle(durum, n)
    durum.pop("son_whatsapp_hatasi", None)
    durum.pop("whatsapp_beklet", None)
    kaydet(durum)
    gunluk("WhatsApp mesajı gönderildi")


def kendine_not_ekle(durum, metin):
    # Kendi sohbetine gidecek kısa bir notu bekleyen mesaja ekler; bekleyen mesaj yoksa yeni bir
    # mesaj olarak bekletir. Not bekleyen_whatsapp() ile gönderilir.
    bekleyen = durum.get("whatsapp_bekleyen")
    if bekleyen and bekleyen.get("kontrol"):
        # Mesaj gitmiş olabilir; not onun metnine eklenirse kaybolurdu, ardından gönderilir.
        bekleyen.setdefault("sonraki_notlar", []).append(metin)
    elif bekleyen:
        bekleyen["metin"] += "\n\n" + metin
        bekleyen.setdefault("notlar", []).append(metin)
    else:
        durum["whatsapp_bekleyen"] = {"metin": metin, "anahtarlar": [], "notlar": [metin]}


def elle_gonderim(tur, deger, metin):
    # Betiğin gönderemediği başvuruyu kullanıcının elle göndermesi için gereken bilgi.
    if tur == "telefon":
        return f"Elle göndermek için dokun: {wa_baglantisi(deger, metin)}"
    return f"E-postayla elle gönder: {deger}\n\n{eposta_metni(metin, oku_json(AYARLAR, {}), False)}"


def eposta_sorununu_bildir(durum, hata, simdi):
    # Sırada bekleyen e-posta varken Gmail'e girilemiyorsa günde bir kez haber verilir.
    if gunde_bir_kez(durum, "son_eposta_hatasi", simdi):
        gunluk(f"başvuru e-postası gönderilemedi: {hata}; başvuru sırada bekliyor")
        if hata == EPOSTA_GIRIS_YOK:
            bildirim("Baro ilan tahtası", f"Başvuru e-postası gönderilemedi: {hata}.")
            kendine_not_ekle(durum, f"*Başvuru e-postası gönderilemedi*: {hata}. Yeniden bağlamak "
                                    f"için Terminal'de çalıştır: {EPOSTA_BAGLA_KOMUTU}\n"
                                    "Başvuru sırada bekliyor.")
    kaydet(durum)


def basvurulari_dogrula(durum, ayarlar, simdi):
    """Sonucu bilinmeyen (gönderilirken bağlantısı kopan ya da bilgisayarı kapanan) başvurulara
    yeniden bakar. Mesaj oradaysa gönderildi sayılır; ayrı kontrollerde bulunamazsa sıraya geri
    konur ve yeniden gönderilir. Karar verilene kadar kullanıcıya bir şey bildirilmez."""
    kayit = baglanti_kaydi_oku()
    for tur in ("telefon", "eposta"):
        for deger, k in kayit[tur].items():
            b = k.get("basvuru") or {}
            if b.get("durum") != "kontrol":
                continue
            if tur == "telefon":
                beklet = durum.get("whatsapp_beklet")
                if beklet and simdi < datetime.fromisoformat(beklet):
                    continue
                sonuc = whatsapp_dogrula(deger, b["metin"])
            else:
                ayar = eposta_ayari(ayarlar)
                sifre = eposta_sifresi_oku(ayar["gonderen"]) if ayar else ""
                sonuc = eposta_dogrula(ayar, sifre, b["kimlik"]) if sifre else None
            if sonuc is None:
                continue  # şimdi bakılamadı; bir sonraki başlatmada yeniden bakılır
            b["kontrol_sayisi"] = b.get("kontrol_sayisi", 0) + 1
            if sonuc == "gitti":
                basvuru_sonucunu_isle(durum, kayit, tur, deger, k,
                                      b.get("giden") or b["metin"], None)
            elif sonuc == "bekliyor" and b["kontrol_sayisi"] >= BEKLEYEN_KONTROL_SINIRI:
                b["deneme"] = BASVURU_DENEME_SINIRI
                basvuru_sonucunu_isle(durum, kayit, tur, deger, k, None,
                                      "WhatsApp mesajı sunucuya iletmedi")
            elif b["kontrol_sayisi"] >= YOK_KONTROL_SAYISI.get(sonuc, 10 ** 6):
                b["durum"] = "bekliyor"
                basvuru_sonucunu_isle(durum, kayit, tur, deger, k, None,
                                      "mesaj gitmemiş, yeniden gönderilecek")
            else:
                json_yaz(BAGLANTI_VERILENLER, kayit)


def basvurulari_gonder(durum, ayarlar, simdi):
    """Sırada bekleyen otomatik başvurulardan en eskisini WhatsApp'tan ya da e-postayla gönderir
    (her başlatmada en fazla bir tane). Yalnızca otomatik başvuru açıksa, hafta içi
    BASVURU_SAATLERI arasında çalışır. Otomatik başvuru kapatılmışsa sırada bekleyenler iptal
    edilir ve kullanıcıya elle göndermesi için bildirilir."""
    onceki_not = (durum.get("whatsapp_bekleyen") or {}).get("metin")
    basvurulari_dogrula(durum, ayarlar, simdi)
    siradakini_gonder(durum, ayarlar, simdi)
    if (durum.get("whatsapp_bekleyen") or {}).get("metin") != onceki_not:
        bekleyen_whatsapp(durum, ayarlar, simdi)  # yeni eklenen not hemen gönderilir


def siradakini_gonder(durum, ayarlar, simdi):
    kayit = baglanti_kaydi_oku()
    # Daha az denenmiş olan öne geçer: gönderilemeyen bir başvuru ötekileri bekletmez.
    sira = sorted(((tur, deger, k) for tur in ("telefon", "eposta") for deger, k in kayit[tur].items()
                   if (k.get("basvuru") or {}).get("durum") == "bekliyor"),
                  key=lambda x: (x[2]["basvuru"].get("deneme", 0),
                                 x[2]["tarih"][6:] + x[2]["tarih"][3:5] + x[2]["tarih"][:2]))
    if not sira:
        return
    if ayarlar.get("otomatik_basvuru") not in BASVURU_KAPSAMLARI:
        satirlar = ["*Otomatik başvuru kapatıldığı için şu başvurular gönderilmedi*"]
        for tur, deger, k in sira:
            k["basvuru"]["durum"] = "iptal"
            satirlar += ["", f'*{k["veren"]}*: {k["baslik"]}',
                         elle_gonderim(tur, deger, k["basvuru"]["metin"])]
        json_yaz(BAGLANTI_VERILENLER, kayit)
        kendine_not_ekle(durum, "\n".join(satirlar))
        kaydet(durum)
        gunluk(f"otomatik başvuru kapalı: sıradaki {len(sira)} başvuru iptal edildi")
        return
    bas, son = BASVURU_SAATLERI
    if simdi.weekday() >= 5 or not bas <= simdi.hour < son:
        return
    # WhatsApp ya da Gmail oturumu yoksa o yolun başvuruları bekler, öteki yolunkiler gider.
    kapali = {tur for tur, anahtar in (("telefon", "whatsapp_beklet"), ("eposta", "eposta_beklet"))
              if durum.get(anahtar) and simdi < datetime.fromisoformat(durum[anahtar])}
    for tur, deger, k in sira:
        if tur in kapali:
            continue
        b = k["basvuru"]
        if tur == "telefon":
            hata = basvuru_gonder(deger, b["metin"])
            giden = b["metin"]
            if hata == OTURUM_YOK:
                kapali.add(tur)  # başvuru sırada kalır; oturum bekleyen_whatsapp() ile bildirilir
                json_yaz(BAGLANTI_VERILENLER, kayit)  # diskteki "kontrol" yeniden "bekliyor" olur
                continue
        else:
            giden, hata = eposta_basvuru_gonder(deger, b["metin"], k["baslik"])
            if hata and hata.startswith((EPOSTA_GIRIS_YOK, EPOSTA_AG_YOK)):
                kapali.add(tur)  # hiçbir şey gönderilmedi; başvuru deneme sayılmadan bekler
                json_yaz(BAGLANTI_VERILENLER, kayit)
                if hata == EPOSTA_GIRIS_YOK:
                    sonraki = datetime.now() + timedelta(minutes=EPOSTA_BEKLEME_DK)
                    durum["eposta_beklet"] = sonraki.isoformat(timespec="seconds")
                eposta_sorununu_bildir(durum, hata, simdi)
                continue
        if hata in (EPOSTA_BELIRSIZ, WHATSAPP_BELIRSIZ):
            # Diskteki kayıt "kontrol" olarak kalır; basvurulari_dogrula() sonraki başlatmada bakar.
            gunluk(f'{k["veren"]}: {hata}; bir sonraki başlatmada kontrol edilecek')
            return
        basvuru_sonucunu_isle(durum, kayit, tur, deger, k, giden, hata)
        return


def basvuru_sonucunu_isle(durum, kayit, tur, deger, k, giden, hata):
    b = k["basvuru"]
    saat = f"{datetime.now():%d.%m.%Y %H:%M}"
    yol = "WhatsApp" if tur == "telefon" else f"e-posta, {deger}"
    # Notun ilk satırı hangi yoldan gittiğini söyler. Saat ilk satırda kalmalıdır: sohbette not
    # ilk satırından tanınır (mesaj_basi).
    kanal = "WHATSAPP" if tur == "telefon" else "E-POSTA"
    ilan = (f'Kime: {k["veren"]}, {cep_yaz(deger) if tur == "telefon" else deger}\n'
            f'İlan: {k["baslik"]}')
    if tur == "eposta":
        ilan += ("\nNeden e-posta: WhatsApp'tan gönderilemedi." if any(
                     e["anahtar"] == k["anahtar"] for e in kayit["telefon"].values())
                 else "\nNeden e-posta: ilanda cep telefonu yok.")
    if hata is None:
        b.update(durum="gonderildi", zaman=saat)
        if tur == "eposta":
            durum.pop("eposta_beklet", None)
            durum.pop("son_eposta_hatasi", None)
        json_yaz(BAGLANTI_VERILENLER, kayit)
        kendine_not_ekle(durum, f"*{kanal} ile başvuru gönderildi* ({saat})\n{ilan}\n\n"
                                f"Gönderilen mesaj:\n{giden}")
        kaydet(durum)
        gunluk(f'otomatik başvuru gönderildi ({yol}): {k["veren"]} ({k["baslik"]})')
        bildirim("Baro ilan tahtası", f'{kanal} ile başvuru gönderildi: {k["veren"]}')
        return
    b["deneme"] = b.get("deneme", 0) + 1
    b["son_hata"] = hata
    if hata.startswith((NUMARA_YOK, EPOSTA_ADRES_YOK)) or b["deneme"] >= BASVURU_DENEME_SINIRI:
        b["durum"] = "birakildi"
        # WhatsApp'tan gönderilemediyse ve aynı ilanda e-posta da varsa başvuru e-postaya çevrilir.
        yedek = next((adres for adres, e in kayit["eposta"].items()
                      if tur == "telefon" and e["anahtar"] == k["anahtar"]
                      and "basvuru" not in e and eposta_gecerli_mi(adres)
                      and eposta_ayari(oku_json(AYARLAR, {}))), None)
        if yedek:
            kayit["eposta"][yedek]["basvuru"] = {"durum": "bekliyor", "deneme": 0,
                                                 "metin": b["metin"]}
            json_yaz(BAGLANTI_VERILENLER, kayit)
            gunluk(f'{k["veren"]}: {hata}; başvuru e-postayla gönderilecek ({yedek})')
            return
        json_yaz(BAGLANTI_VERILENLER, kayit)
        kendine_not_ekle(durum, f"*{kanal} ile başvuru gönderilemedi* ({saat})\n{ilan}\n"
                                f"Sorun: {hata}\n"
                                + elle_gonderim(tur, deger, b["metin"]))
        kaydet(durum)
        gunluk(f'otomatik başvuru bırakıldı: {k["veren"]} ({hata})')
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
    p.add_argument("--eposta-bagla", action="store_true",
                   help="cep telefonu olmayan ilanlara e-postayla başvurmak için Gmail'i bağla")
    p.add_argument("--kur", action="store_true",
                   help="kurulumu tek komutla yap: ayarlar, yapay zeka modeli, WhatsApp ve "
                        "zamanlayıcı (yapılmış adımlar atlanır)")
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
    elle = a.simdi or a.whatsapp_bagla or a.whatsapp_dene or a.eposta_bagla or a.kur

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

    if a.kur:
        try:
            return kur(kilit)
        except KeyboardInterrupt:
            print("\nKurulum durduruldu. Komutu yeniden çalıştırınca yapılmış adımlar atlanır.")
            return 1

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
    if a.eposta_bagla:
        try:
            bagli = eposta_bagla(ayarlar)
        except (KeyboardInterrupt, EOFError):
            print("\nDurduruldu; Gmail bağlanmadı.")
            return 1
        except (RuntimeError, OSError) as e:
            print(f"Gmail bağlanamadı: {e}")
            return 1
        if bagli:
            durum.pop("eposta_beklet", None)
            durum.pop("son_eposta_hatasi", None)
            kaydet(durum)
            gunluk("Gmail bağlandı")
        return 0 if bagli else 1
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
    hazir = ((sablon, baglanti_kaydi_oku(), kapsam, bool(eposta_ayari(ayarlar)))
             if sablon else None)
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
        # Henüz gönderilememiş başvuru notları yeni günün mesajına taşınır.
        eski = durum.get("whatsapp_bekleyen") or {}
        durum["whatsapp_bekleyen"] = {"metin": mesaj, "anahtarlar": [v["anahtar"] for v in bekleyen]}
        for n in eski.get("notlar", []) + eski.get("sonraki_notlar", []):
            kendine_not_ekle(durum, n)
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
