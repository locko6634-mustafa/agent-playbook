# Agent Playbook

[English](README.md)

![Agent Playbook. Solda iki testi de geçen demo-shop, sağda denetimin onda doğruladığı on sorun.](docs/images/hero.png)

**[Claude Code](https://claude.com/claude-code) için, "bitti" sözünü gerçekten bitti
yapan yedi skill.**

Yapay zekâ kodu hızlı yazar, "tamamlandı" demekte de aynı derecede hızlıdır. Bu skill'ler
onun çevresine kurduğum çalışma düzeni: ne zaman birden çok ajan kullanılır, işi kim
denetler, ne kanıt sayılır, yarın nereden devam edilir ve hangi karar bende kalır. Kendi
ürünlerimi yaparken ortaya çıktılar. Bu, herkesin kullanabileceği sürümü.

Skill dosyaları İngilizcedir; Claude sizinle yine kendi dilinizde konuşur.

## Önce çalışırken görün

[`examples/demo-shop`](examples/demo-shop), bilerek bozulmuş küçük bir sipariş API'si. İki
testi de geçiyor. Proje hakkında hiçbir şey bilmeyen bir ajan `/audit` çalıştırdı. Raporun
özeti: müşteriler birbirinin siparişini iki ayrı yoldan görebiliyor, dört ayrı istek sunucuyu
durdurabiliyor, bunlardan biri için giriş yapmak bile gerekmiyor.

On bulgu; her birinin dosyası ve satırı belli, her birini ikinci bir ajan doğruladı. Bir
kısmı bilerek konmuştu. Girişsiz çökme gibi bazılarını ise kimse bilerek koymamıştı.
**[Raporun tamamı](examples/audit-report.md)** ·
[Dört örneğin hepsi](examples/README.md) (İngilizce)

## Yedi skill

<table>
  <tr>
    <td width="25%" valign="top"><a href="#crew-chief-ekip-şefi"><img src="docs/images/skills/tr/crew-chief.svg" width="100%" alt="Baretli bir şefin üç kişilik ekibi; üçüncüsü işi onaylıyor"></a><br><b><a href="#crew-chief-ekip-şefi">crew-chief</a></b><br>İşi ekip yapar, başkası denetler</td>
    <td width="25%" valign="top"><a href="#audit-denetim"><img src="docs/images/skills/tr/audit.svg" width="100%" alt="Hatalı kod satırının üstünde büyüteç"></a><br><b><a href="#audit-denetim">audit</a></b><br>Gerçek sorunları kanıtıyla bulur</td>
    <td width="25%" valign="top"><a href="#handoff-devir"><img src="docs/images/skills/tr/handoff.svg" width="100%" alt="Eski sohbetten yenisine geçen not kâğıdı"></a><br><b><a href="#handoff-devir">handoff</a></b><br>Yeni sohbet kaldığı yerden sürer</td>
    <td width="25%" valign="top"><a href="#manager-müdür"><img src="docs/images/skills/tr/manager.svg" width="100%" alt="Sizi bekliyor satırı öne çıkan sohbet listesi"></a><br><b><a href="#manager-müdür">manager</a></b><br>Hangi sohbet sizi bekliyor, gösterir</td>
  </tr>
  <tr>
    <td width="25%" valign="top"><a href="#sprint"><img src="docs/images/skills/tr/sprint.svg" width="100%" alt="Yapılacaklar listesi: Tasarım ve Ödeme bitti, sırada Yayına al"></a><br><b><a href="#sprint">sprint</a></b><br>Biten, kalan ve sıradaki iş</td>
    <td width="25%" valign="top"><a href="#sound-check-ses-kontrolü"><img src="docs/images/skills/tr/sound-check.svg" width="100%" alt="Kulaklık içinde, hatalı yeri kırmızı ses dalgası"></a><br><b><a href="#sound-check-ses-kontrolü">sound-check</a></b><br>Sesteki hatayı bulur ve ölçer</td>
    <td width="25%" valign="top"><a href="#sound-finder-ses-bulma"><img src="docs/images/skills/tr/sound-finder.svg" width="100%" alt="Tıklama sesi araması ve seçilen CC0 kayıt"></a><br><b><a href="#sound-finder-ses-bulma">sound-finder</a></b><br>Lisansı temiz ses bulur</td>
    <td width="25%" valign="top"><a href="#kurulum"><img src="docs/images/skills/tr/install.svg" width="100%" alt="Eklentiyi kuran ve yedi skill gösteren komut ekranı"></a><br><b><a href="#kurulum">Kurulum</a></b><br>Tek kurulumla yedisi birden</td>
  </tr>
</table>

| Siz dersiniz ki | Skill | Elinize geçen |
|---|---|---|
| "Şunu yap, büyük iş" | [crew-chief](#crew-chief-ekip-şefi) | Doğru bölünmüş ve yazmayan biri tarafından denetlenmiş iş |
| "Bu projede ne yanlış?" | [audit](#audit-denetim) | En çok on gerçek sorun ya da 10 üzerinden hazırlık puanı |
| "Yarın devam edeceğim" | [handoff](#handoff-devir) | Kaydedilmiş durum ve iki-beş satırlık başlangıç metni |
| "Benden ne bekleniyor?" | [manager](#manager-müdür) | Bütün sohbetler ve açık sorular tek yerde |
| "Neredeyiz?" | [sprint](#sprint) | Biten, kalan, bekleyen ve sıradaki adımlarınız |
| "Ses olmuş mu?" | [sound-check](#sound-check-ses-kontrolü) | Dinleyen modelin ölçümle sınanmış şikâyetleri |
| "Tıklama sesi lazım" | [sound-finder](#sound-finder-ses-bulma) | Lisansı temiz ve belgelenmiş bir kayıt |

## Kurulum

Claude Code içinde:

```
/plugin marketplace add locko6634-mustafa/agent-playbook
/plugin install playbook@agent-playbook
```

İsteğiniz uyduğunda Claude ilgili skill'i kendisi yükler. Siz de çağırabilirsiniz:
`/playbook:audit`, `/playbook:handoff` gibi.

**Yalnız birini mi istiyorsunuz?** Klasörünü kopyalayın. O zaman adı kısaca `/audit` olur.

```bash
git clone https://github.com/locko6634-mustafa/agent-playbook.git
mkdir -p ~/.claude/skills
cp -r agent-playbook/skills/audit ~/.claude/skills/
```

| Skill | Claude Code dışında gereken |
|---|---|
| crew-chief, audit, handoff, sprint | yok |
| manager | Python 3.10+; sohbet açmak ve mesaj iletmek için Claude masaüstü uygulaması |
| sound-check | numpy kurulu Python, ffmpeg; isteğe bağlı olarak ses dinletme aracı |
| sound-finder | internet erişimi |

## Nasıl birlikte çalışıyorlar?

```mermaid
flowchart LR
    A[Fikir] --> S[sprint<br/>sırada ne var?]
    S --> C[crew-chief<br/>yap ve denetle]
    C --> D[audit<br/>yayına hazır mı?]
    D -->|sorun var| C
    D -->|hazır| Y{Sizin onayınız}
    Y --> R[Yayın]
    C -.->|sohbet uzadı| H[handoff]
    H -.->|yeni sohbet| C
    M[manager] -.->|bütün sohbetleri izler| C
```

Hepsinde aynı üç kural var:

1. **Rapor bir iddiadır.** Onu yazandan başka biri ya da bir şey kontrol eder.
2. **Neyin kontrol edilmediği açıkça söylenir.**
3. **Yayınlama, silme ve paylaşma bir insanı bekler.**

Her kuralın arkasında bir hikâye var; örneğin alarmı "başarılı" derken on bir gün boyunca
alınamayan bir yedek. Hepsi **[Yapay zekâyla nasıl çalışıyorum](docs/how-i-work.tr.md)**
yazısında.

---

## crew-chief (ekip şefi)

**Sorun.** Ajan başlatmak kolay, güvenmek zor. Belirsiz görev alırlar, aynı dosyayı
düzenlerler ya da birbirlerini sonsuza kadar denetlerler.

**Nasıl çalışır?** Her iş beş duraktan geçer: *tart, görevi yaz, yap, denetle, onayla.*

- Önce ekibe gerçekten gerek var mı diye bakar. Yoksa tek başına yapar.
- Denetçi yalnız isteği, değişikliği ve test çıktısını görür; yapanın açıklamasını görmez.
- Denetim iki turda biter. Ciddi bir sorun hâlâ duruyorsa karar sizindir.
- Eskiden beri var olan sorunları size bildirir, arada sessizce düzeltmez.

**Deneyin:** `Sipariş iptali ekle. Ekibi yalnız değecekse kur.`

**Sınırı.** Denetim ek token ve süre harcar. [Örnek çalışmada](examples/crew-chief-signoff.md)
tek denetçi, küçük bir değişiklik için yaklaşık 90.000 token kullandı.
[Skill dosyası](skills/crew-chief/SKILL.md)

## audit (denetim)

**Sorun.** Modelden sorun bulmasını isterseniz bulur; gerçekten olsun ya da olmasın.

**Nasıl çalışır?** Tarayıcı ajanlar sorun arar. Yeni bir ajan yalnız iddia listesini alır ve
her birini kodu açarak sınar. Doğrulanamayan rapora girmez.

- **`/playbook:audit`** en çok on sorunu dosyası, satırı, çözümü ve kimin yapacağıyla verir.
- **`/playbook:audit live`** kod, sunucu, otomasyon, entegrasyon, CI, yedek ve ürünü puanlar.
  Kod puanı doğrulanmış bulgulardan hesaplanır. Bakılamayan alanın adı yazılır; böylece
  yüksek puan kör noktayı gizleyemez.

Projenizde hiçbir şeyi değiştirmez; geçmişi kaydetmeden ve düzeltmeye başlamadan önce sorar.

**Sınırı.** Dikkatli bir incelemedir, sızma testi değildir; projenin güvenli olduğunu
kanıtlamaz. [Skill dosyası](skills/audit/SKILL.md) · [Örnek](examples/audit-report.md)

## handoff (devir)

**Sorun.** Uzun sohbet yavaşlar ve unutur. Yapıştırılan özet ertesi gün eskimiş olur.

**Nasıl çalışır?** Önce durumu projenizdeki bir dosyaya yazar: biten, kalan, açık kararlar,
doğrulanmayanlar, sıradaki adım. Sonra o dosyayı gösteren iki-beş satırlık metni verir.

**Kör deneme**, `/playbook:handoff blind`, başka bir soruyu cevaplar: Adını kimse anmazsa bu
skill ya da kural yine çalışıyor mu? Denemeyi belli etmeyen sıradan bir istek ve size bir
kontrol listesi hazırlar.

**Sınırı.** Kayıt, onu yazan sohbet kadar dürüsttür. "Doğrulanmadı" satırı bu yüzden var.
[Skill dosyası](skills/handoff/SKILL.md) · [Örnek](examples/handoff-record.md)

## manager (müdür)

**Sorun.** Altı sohbet açık. Biri sabahtan beri cevabınızı bekliyor ve hangisi olduğunu
bilmiyorsunuz.

**Nasıl çalışır?** Bir sohbet müdür olur. Bilgisayarınızdaki oturum kayıtlarını okur, kimin
beklediğini söyler, soruları tek tek size sorar ve tarihli hatırlatıcı tutar. Claude masaüstü
uygulamasında doğru projede iş açabilir ve cevabınızı iletebilir.

"Sohbet bitti diyor" ile "kendim baktım" sözlerini ayırır. Genel bir "devam et" sözünüzü
yayınlama ya da silme izni saymaz.

**Deneyin:** `Benden ne bekleniyor?`

**Sınırı.** Claude Code oturum dosyalarının biçimini belgelemiyor, bu yüzden bir güncelleme
durum betiğini bozabilir. Betik dosyaları yalnız okur. Masaüstü uygulaması yoksa durum,
sorular ve hatırlatıcılar çalışır, mesaj iletme çalışmaz. [Skill dosyası](skills/manager/SKILL.md)

## sprint

**Sorun.** Plan notlara dağılmış, "bitmek üzere" yavaş yavaş "bitti"ye dönüşmüş.

**Nasıl çalışır?** `SPRINT.md` dosyanızı (ya da gösterdiğiniz dosyayı) okur ve bir dakikada
okunan bir özet verir. Kaynak "bitti" demiyorsa iş bitmiş sayılmaz. Sonunda *sizin* yapmanız
gereken en çok üç adım yazar.

**Sınırı.** Notlarınız kadar günceldir. Eski ya da çelişkiliyse söyler, güncellemeyi önerir.
[Skill dosyası](skills/sprint/SKILL.md) · [Örnek](examples/sprint-overview.md)

## sound-check (ses kontrolü)

**Sorun.** Claude duyamaz. Duyabilen modeller işe yarar ama bazen kendinden emin biçimde
yanılır.

**Nasıl çalışır?** Bir şikâyet, ikinci dinlemede tekrar ederse ya da ölçüm desteklerse geçerli
sayılır. İçindeki betik ses yüksekliğini, frekans bantlarındaki enerjiyi ve saniyedeki vuruşu
ölçer, iki sürümü eşit yükseklikte ve iki ayrı sırayla hazırlar, efektin konuşmayı bastırdığı
anları bulur.

**Oyunlarımdan birinden:** yeni ses zayıf geliyordu. 150-400 Hz arasındaki enerji payı %10'du,
eski seste %48'di. Sonunda seçtiğim sürümde %35.

**Sınırı.** Dinletmek için [kulak-goz](https://github.com/avenoxai/avenoxbeyin/tree/HEAD/extras/kulak-goz)
gibi ayrı bir araç gerekir ve dosya o modelin sağlayıcısına gider; skill önce sorar. Ölçüm
bilgisayarınızda kalır. [Skill dosyası](skills/sound-check/SKILL.md)

## sound-finder (ses bulma)

**Sorun.** Kodla üretilen efektler cılız kalır; "ücretsiz" seslerin lisansını da çoğu zaman
kimse okumaz.

**Nasıl çalışır?** Sırayla Freesound (CC0), Kenney ve Sonniss'e bakar, lisansı kaynağın kendi
sayfasında okur, yirmi aday yerine tek ses seçer; adı, bağlantıyı, yazarı, lisansı ve tarihi
projenize kaydeder.

**Sınırı.** Seçimi açıklamaya, dalga biçimine ve ölçüme göre yapar. Kimse dinlemediyse raporda
yazar. [Skill dosyası](skills/sound-finder/SKILL.md)

---

## Neler denendi?

| | Durum |
|---|---|
| audit, crew-chief, sprint, handoff | Yeni ajanlarla demo-shop üzerinde birer kez çalıştırıldı. [Sonuçlar](examples/README.md) |
| manager ve sound-check betikleri | 12 otomatik test; CI'da Windows ve Linux üzerinde |
| Eklenti paketi | `claude plugin validate` kontrolünden geçiyor, temiz ayarda yedi skill'le birlikte kuruluyor |
| manager'ın konuşma kısmı, sound-check'in dinletme kısmı, sound-finder araması | Kendi Türkçe sürümlerimi kullanıyorum. Bu İngilizce sürümler henüz baştan sona çalıştırılmadı |
| İsteğe göre kendiliğinden yüklenme | Henüz ölçülmedi |

Skill'ler modele verilen yönergelerdir, garanti değildir. Sonuç her çalışmada değişebilir.

## Katkı

Bir skill yanlış mı davrandı? İsteğinizi, ne olduğunu ve ne beklediğinizi yazarak issue açın.
Yaşanmış bir hata, yeni bir kuraldan daha değerlidir.

## Teşekkür

`crew-chief` için [avenoxskills](https://github.com/avenoxai/avenoxskills) içindeki devretme
politikasından esinlenildi.

Yapan: [Mustafa Ayverdi](https://mustafaayverdi.com). İlgili araç:
[Ajan İzleyici](https://github.com/locko6634-mustafa/ajan-izleyici), Claude Code ajanlarını
çalışırken gösteren yerel panel.

[MIT Lisansı](LICENSE)
