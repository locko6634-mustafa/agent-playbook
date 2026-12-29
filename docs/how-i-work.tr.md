# Yapay zekâyla nasıl çalışıyorum

[English](how-i-work.md)

Her gün Claude Code ile ürün geliştiriyorum: küçük işletmeler için randevu
sistemi, web siteleri, tarayıcı oyunları, video üretim hatları. Kodun çoğunu model
yazıyor. Benim işim neyin yapılmaya değer olduğuna karar vermek, bir şey yanlış
gittiğinde fark etmek ve "bitti" sözünün gerçekten bitti demek olmasını sağlamak.

İşe kurallarla başlamadım. Aşağıdakilerin her biri bir şey ters gittiği için var.
Bunlar o hikâyeler ve dönüştükleri skill'ler.

## 1. "Bitti" bir iddiadır, kanıt değil

Kendi ürünlerimden birinin denetiminde, sunucu dışına alınan yedeğin on bir gündür
başarısız olduğu ortaya çıktı. Beni uyarması gereken alarm ise her seferinde "başarılı"
demişti. Hiçbir şey bozuk görünmüyordu; asıl sorun da buydu.

O günden beri biten iş kanıtıyla gelir: test sonucu, değişiklik dökümü, dosya ya da
birinin açıp baktığı sayfa. Rapor neyin *kontrol edilmediğini* de yazar. Çoğu zaman en
işe yarayan satır odur.

Bir değişikliğin ne zaman commit edileceğini de aynı çizgi belirler: kontroller çalışmıştır,
commit yalnız o işi içerir ve benim o sırada düzenlediğim ne varsa dokunulmadan durur.

→ [`finish-line`](../skills/finish-line/SKILL.md), [`audit`](../skills/audit/SKILL.md), [`manager`](../skills/manager/SKILL.md)

## 2. Yapan, kendi işini denetlemez

Kodunun neden doğru olduğunu az önce anlatmış bir model, o kodu iyi yargılayamaz. Bu
yüzden yeni bir ajan yalnız isteği, değişikliği ve test çıktısını görür; açıklamayı görmez.

Bulunan sorunlar için de aynısı geçerli. Bir denetimde ikinci ajan, ilk grubun yedi
iddiasını kontrol etti: dördü doğru, ikisi kısmen doğru, biri yanlıştı. O adım olmasaydı
bozuk olmayan bir şeyi düzeltmeye başlayacaktım.

→ [`crew-chief`](../skills/crew-chief/SKILL.md), [`audit`](../skills/audit/SKILL.md)

## 3. Çok ajan, çok ilerleme demek değil

Bir keresinde bir işe dört yazar ve iki denetçi verip iki tam denetim turu yaptırdım. Çok
uzadı ve kotamın büyük bir kısmını yedi. Ajanlar birbirinin işini sonsuza kadar inceleyebilir ve
dışarıdan hep çalışıyor görünürler.

Artık ekip kurmak için bir neden gerekiyor ve denetim iki turda bitiyor. Ciddi bir sorun
ikisinden de sağ çıkıyorsa büyük olasılıkla plan yanlıştır; o kararı da ben veririm.

→ [`crew-chief`](../skills/crew-chief/SKILL.md)

## 4. Hafızanın yeri dosyadır

Uzun sohbetler yavaşlar ve unutmaya başlar. Yeni sohbete dev bir özet yapıştırmak bir gün
işe yarar, sonra özet eskir.

İşin durumunu projenin içinde tutuyorum: ne bitti, ne kaldı, hangi karar açık. Sonraki
sohbetin başlangıç metni üç satırdır ve o dosyayı gösterir.

→ [`handoff`](../skills/handoff/SKILL.md), [`sprint`](../skills/sprint/SKILL.md)

## 5. Görüşün yanına ikinci bir kanıt gerekir

Seslendirmeleri ve oyun seslerini dinleyebilen bir modele kontrol ettiriyorum. İşe
yarıyor, ama bazen kendinden çok emin biçimde yanılıyor.

- Bir efektin konuşmayı bastırdığını söyledi. Ölçüm bastırmadığını gösterdi.
- Bütün kaydı iki kez yazıya döktü ve yutulan bir heceyi fark etmedi. 3,4 saniyelik
  parçayı kesip dinletince hatayı altı denemenin altısında duydu.
- Oyunlarımdan birinin sesi zayıf geliyordu. Nedenini sayılar açıkladı: 150-400 Hz
  arasındaki enerji payı %48'den %10'a düşmüştü. Sonunda beğendiğim sürümde bu pay %35'ti.

Tek görüş ipucudur. Tekrar eden ya da ölçümün desteklediği görüş, değişiklik nedenidir.

→ [`sound-check`](../skills/sound-check/SKILL.md), [`sound-finder`](../skills/sound-finder/SKILL.md)

## 6. Bazı düğmeler bende kalır

Yayınlama, silme, ödeme ve başkalarıyla paylaşma için o tek adıma özel "evet" demem
gerekir. Ajan düğmeye kadar her şeyi hazırlayabilir. Genel bir "hallet" sayılmaz; bir
ajanın öbürüne "onay verdi" demesi de sayılmaz.

→ [`manager`](../skills/manager/SKILL.md)

## 7. Metni değil, alışkanlığı dene

Kâğıt üzerinde iyi görünen bir skill, gerektiği anda hiç yüklenmeyebilir. Bu yüzden
skill'in adını hiç anmayan sıradan bir istekle deniyor, kullanılıp kullanılmadığına
bakıyorum. Adını söylemem gerekiyorsa henüz çalışmıyor demektir.

→ `/playbook:handoff blind`

## Ne iddia etmiyorum

Bu alışkanlıklar modeli hatasız yapmaz; bir performans testi de değildir. Tek bir kişinin
projelerinden çıktılar. Hataları daha erken ve daha ucuza görünür kılıyorlar; benim için bu,
daha zekice yazılmış bir komuttan değerli oldu.
