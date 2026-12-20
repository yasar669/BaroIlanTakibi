# Baro İlan Takibi

Konya Barosu'nun herkese açık ilan tahtasını günde bir kez okuyan ve yalnızca işveren
ilanlarını (bir avukatın ya da hukuk bürosunun eleman aradığı ilanları) bildiren bir macOS
betiği. Bildirim üç yere gider: kısa bir Mac bildirimi, isteğe bağlı bir kayıt dosyası ve
kendi numaranıza gönderilen bir WhatsApp mesajı.

Bu proje Konya Barosu ile bağlantılı değildir ve baronun resmî bir aracı değildir.

## Ne yapar

- Her sabah 05.00'ten sonra ilan tahtasının ilk sayfasını başsız (headless) Google Chrome
  ile açar. Betik ilan tahtasına yalnızca bakar: ilan vermez, ilan silmez, form göndermez.
- İlanları türlerine ayırır: işveren ilanı, iş arayan (aday) ilanı ve gider ortağı ilanı.
  Hangisi olduğu ayırt edilemeyen ilanlar "belirsiz" sayılır ve yalnızca sayısı bildirilir.
- Yalnızca yeni işveren ilanlarını bildirir. İş arayanların ve gider ortağı ilanlarının
  ayrıntıları hiçbir yerde gösterilmez ve saklanmaz.
- Ağ yoksa (örneğin Mac uykudan yeni uyanmışsa) ya da site yanıt vermezse kendiliğinden
  yeniden dener; başarısız bir gün ertesi sabaha kalmaz.
- İlk sayfa yaklaşık dört günlük ilanı tuttuğu için Mac birkaç gün kapalı kalsa da ilan
  kaçmaz. Son kontrolden beri 15'ten fazla ilan gelmiş olabilirse ikinci sayfaya elle
  bakılması için uyarır.

## WhatsApp mesajı nasıl gönderilir

- Mesaj, WhatsApp uygulaması açılmadan, ekranda pencere açmayan başsız bir Chrome'da
  WhatsApp Web üzerinden gönderilir.
- WhatsApp Web oturumu betiğin klasöründeki `WhatsAppProfili` adlı ayrı bir Chrome
  profilinde tutulur. Kendi Chrome'unuza ve oradaki WhatsApp oturumunuza dokunulmaz;
  WhatsApp bu profili telefonunuzdaki "Bağlı cihazlar" listesinde ayrı bir cihaz olarak
  gösterir.
- Chrome, ağ portu açılmadan bir boru (pipe) üzerinden DevTools protokolüyle yönetilir.
  Bu yüzden Mac'teki başka bir program bu Chrome'a ve WhatsApp oturumuna bağlanamaz.
- Tuş ve fare olayları işletim sistemine değil doğrudan sayfaya gider. Erişilebilirlik ve
  Otomasyon izni gerekmez; mesaj, Mac kullanılırken ya da ekran kilitliyken de işinizi
  bölmeden gider.
- Mesaj, yazı kutusundan çıkıp sohbette saat simgesi olmadan (sunucuya ulaşmış olarak)
  görününce gönderilmiş sayılır. Gönderilemezse bir sonraki başlatmada yeniden denenir ve
  kaybolmaz. Mesaj sohbete düşmüş ama sunucuya ulaşması gecikiyorsa yeniden gönderilmez;
  böylece aynı mesajın iki kez gitmesi önlenir.
- Mesaj gittikten sonra sohbet okunmadı olarak işaretlenir. Kendinize gönderdiğiniz mesaj
  bildirim üretmediği için telefonda sohbetin yanında yeşil nokta böylece görünür.
- WhatsApp Web oturumu yoksa betik saatte bir dener ve durumu günde bir kez Mac
  bildirimiyle haber verir.

## Gereksinimler

- macOS (zamanlama için launchd, bildirimler için `osascript` kullanılır)
- Google Chrome (`/Applications/Google Chrome.app`)
- macOS ile gelen Python 3 (`/usr/bin/python3`, sürüm 3.9 ya da üstü). Ek paket gerekmez;
  yalnızca Python'un kendi kütüphanesi kullanılır.
- WhatsApp mesajı isteniyorsa telefonda WhatsApp

## Kurulum

Betik, launchd şablonunun varsaydığı klasöre kurulur. Başka bir klasöre kurarsanız
`LaunchAgentOrnek.plist` içindeki yolları da ona göre değiştirin.

1. Repoyu klonlayın:

   ```sh
   git clone https://github.com/yasar669/BaroIlanTakibi.git "$HOME/Library/Application Support/BaroIlanTakibi"
   cd "$HOME/Library/Application Support/BaroIlanTakibi"
   ```

2. Ayar dosyasını oluşturun ve kendi bilgilerinizi yazın (ayrıntılar aşağıda):

   ```sh
   cp AyarlarOrnek.json Ayarlar.json
   nano Ayarlar.json
   ```

3. WhatsApp mesajı istiyorsanız WhatsApp Web'i bir kez bağlayın:

   ```sh
   python3 BaroIlanTakibi.py --whatsapp-bagla
   ```

   Ekranda adres çubuğu olmayan bir Chrome penceresi açılır. Telefonda WhatsApp > Ayarlar >
   Bağlı cihazlar > Cihaz bağla yolunu izleyip penceredeki QR kodunu okutun. Ardından
   "Sohbetleriniz yükleniyor" yazısı çıkar: bu sırada pencereyi kapatmayın ve telefonda
   WhatsApp açık kalsın. İlk eşitleme yarıda kesilirse WhatsApp bu cihazın oturumunu kapatır.
   Sohbet listesi görünüp bir dakika geçince pencere kendiliğinden kapanır.

4. İsterseniz kendinize bir deneme mesajı gönderin:

   ```sh
   python3 BaroIlanTakibi.py --whatsapp-dene
   ```

5. Zamanlamayı kurun:

   ```sh
   sed "s|KULLANICI_KLASORU|$HOME|g" LaunchAgentOrnek.plist > "$HOME/Library/LaunchAgents/local.baroilantakibi.plist"
   launchctl bootstrap gui/$(id -u) "$HOME/Library/LaunchAgents/local.baroilantakibi.plist"
   ```

   Zamanlama kurulur kurulmaz betik bir kez çalışır ve günün ilk kontrolünü yapar.

## Ayarlar

`Ayarlar.json` iki anahtar içerir. İkisi de isteğe bağlıdır.

| Anahtar | Açıklama |
| --- | --- |
| `whatsapp_numara` | Mesajın gönderileceği numara: ülke koduyla, `+` işareti ve boşluk olmadan (örneğin `905XXXXXXXXX`). Boş bırakılırsa WhatsApp mesajı gönderilmez. |
| `kayit_dosyasi` | Yeni işveren ilanlarının ekleneceği Markdown dosyasının tam yolu. Dosya yoksa oluşturulur. Boş bırakılırsa kayıt tutulmaz. |

## Komutlar

| Komut | Ne yapar |
| --- | --- |
| `python3 BaroIlanTakibi.py` | launchd'nin çalıştırdığı hâli: yapılacak iş varsa yapar, yoksa hemen çıkar |
| `python3 BaroIlanTakibi.py --simdi` | Saati beklemeden ilan tahtasını hemen kontrol eder |
| `python3 BaroIlanTakibi.py --whatsapp-bagla` | WhatsApp Web'i ekranda açılan pencerede QR koduyla bağlar |
| `python3 BaroIlanTakibi.py --whatsapp-dene` | Kendinize kısa bir deneme mesajı gönderir |

Aynı anda betiğin yalnızca bir kopyası çalışır. Elle çalıştırdığınız sırada launchd de
başlatırsa launchd'nin başlattığı kopya hiçbir şey yapmadan çıkar.

## Zamanlama

launchd betiği saat 05.00'te, oturum açılışında ve ayrıca her 15 dakikada bir başlatır.
Uzun süre açık kalan bir süreç yoktur; her başlatmada betik yalnızca yapılacak bir iş olup
olmadığına bakar ve yoksa bir saniyeden kısa sürede çıkar. Betik güncellendiğinde değişiklik
bir sonraki başlatmada kendiliğinden geçerli olur.

- Günün kontrolü 05.00'ten sonra bir kez yapılır.
- Ağ yoksa Chrome hiç açılmaz; 15 dakika sonra yeniden bakılır.
- Sayfa okunamazsa 45 dakika sonra yeniden denenir. Kontrol 08.00'den sonra da
  yapılamıyorsa durum günde bir kez Mac bildirimiyle bildirilir.
- Gönderilmemiş bir WhatsApp mesajı varsa her başlatmada gönderilmeye çalışılır.

launchd ile çalışırken betiğin çıktısı `Gunluk.log` dosyasına yazılır. Elle
çalıştırdığınızda çıktı terminalde görünür.

## Çalışırken oluşan dosyalar

| Dosya | İçerik |
| --- | --- |
| `Ayarlar.json` | Telefon numaranız ve kayıt dosyasının yolu |
| `Durum.json` | Görülen ilanların listesi; işveren ilanlarında ilanı verenin adı ve iletişim bilgileri |
| `WhatsAppProfili/` | WhatsApp Web oturumu (Chrome profili) |
| `Gunluk.log` | Çalışma günlüğü |
| `SonMesaj.txt` | Son oluşturulan mesajın metni |
| `Kilit` | Aynı anda tek kopya çalışması için kullanılan boş dosya |

Bu dosyalar kişisel veri içerir ve yalnızca sizin bilgisayarınızda kalır. Repodaki
`.gitignore` yalnızca açıkça izin verilen dosyaları repoya alır; bunların hiçbiri repoya
girmez.

`WhatsAppProfili` klasörünü hiç kimseyle paylaşmayın ve hiçbir yere yüklemeyin. Bu klasörü
ele geçiren biri WhatsApp mesajlarınızı okuyabilir ve sizin adınıza mesaj gönderebilir.
Mac'inizi başkasına verirseniz önce telefonunuzdaki "Bağlı cihazlar" listesinden bu cihazı
çıkarın.

## Uyarlama

- `URL` ve `ilanlari_ayir()` Konya Barosu ilan tahtasının sayfa yapısına göre yazılmıştır.
  Başka bir baro için bu ikisinin ve `mesaj_olustur()` içindeki başlığın uyarlanması gerekir.
- İlanların türü, `siniflandir()` içindeki düzenli ifadelerle (`ISVEREN`, `ADAY`, `GIDER`)
  belirlenir.
- `uygunluk()`, yazarın kendi aradığı pozisyonlara (kâtip, sekreter, büro personeli ya da
  öğrenci arayan ilanlar) ve Konya'nın merkez ilçelerine göre ayarlıdır. Mesajdaki sıralama
  ve "Sana uygun olabilir" notu buna göre oluşur; kendi durumunuza göre değiştirin.

## Sınırlar ve uyarılar

- Betik WhatsApp'ın resmî bir arayüzünü kullanmaz; WhatsApp Web'i bir tarayıcıda otomatik
  olarak kullanır. WhatsApp'ın kullanım koşulları otomatik erişimi kısıtlar. Betik yalnızca
  kendi numaranıza, günde bir mesaj gönderecek şekilde tasarlanmıştır; başkalarına mesaj
  göndermek için kullanılmamalıdır. Hesabınızla ilgili sorumluluk size aittir.
- İlan tahtasının ya da WhatsApp Web'in sayfa yapısı değişirse betiğin ilgili kısımlarının
  güncellenmesi gerekir. Betik böyle bir durumda hatayı günlüğe yazar ve Mac bildirimiyle
  haber verir.
- Yalnızca herkese açık bilgiler okunur; üye girişi gerektiren gizli alanlar okunmaz.
  Siteye günde bir kez, sayfa okunamazsa en sık 45 dakikada bir istek gönderilir.
- Betik yalnızca macOS'ta çalışır.

## Kaldırma

```sh
launchctl bootout gui/$(id -u)/local.baroilantakibi
rm "$HOME/Library/LaunchAgents/local.baroilantakibi.plist"
```

Ardından telefonda WhatsApp > Ayarlar > Bağlı cihazlar listesinden bu cihazı çıkarın ve
betiğin klasörünü silin.

## Lisans

MIT. Ayrıntılar için `LICENSE` dosyasına bakın.
