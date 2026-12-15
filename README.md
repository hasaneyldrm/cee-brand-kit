# Cee

Pencerenin arkasından bakan altı 3D karakterin etrafına kurulmuş bir marka kiti. İmlecini takip ederler, göz kırparlar, üstlerine gelince "ce-e!" derler.

**Canlı:** https://hasaneyldrm.github.io/cee-brand-kit/

![Cee](assets/og.png)

*A brand kit built around six 3D heads that peek over an app window, follow your cursor and say "peekaboo". Plain HTML, CSS and JS. Characters are modelled in Python with Blender, sounds are synthesised with Web Audio.*

## Çalıştır

Derleme adımı ve bağımlılık yok. JS modülleri `file://` üzerinden açılmadığı için bir sunucu gerekiyor:

```sh
python3 -m http.server
```

## Nasıl çalışıyor

**Kafalar.** Sayfada 3D motoru yok. Her karakter 15 karelik tek bir görsel: 7 açı, aynı 7 açının gözü kapalı hâli ve bir tepki. `js/heads.js` imlecin yerine göre kareyi seçiyor.

**Sesler.** Ses dosyası yok. `js/sound.js` testere dişi bir dalgayı üç filtreden geçirip "e" sesine benzetiyor. Her karakterin perdesi ve ağız boyu farklı. Tarayıcılar tıklamadan önce ses çaldırmadığı için ses kapalı başlıyor.

**Değerler.** Renk, köşe, gölge ve hareket süreleri `css/tokens.css` içinde. Kendi projende kullanmak için bu dosya yeterli.

## Karakterleri değiştir

Saç, ten, gözlük ve ifadeler `blender/characters.py` içinde. Blender 5.2 ile denendi. `pack.py` için Pillow gerekiyor.

```sh
blender -b --factory-startup --python blender/render.py -- renders
python3 blender/pack.py renders assets
```

Yalnız bir bölümü üretmek için sona `icon`, `moods`, `heads` veya `portraits` ekle.

## Not

Cee çalışma adı. Ekranlardaki kişiler, görevler ve sayılar örnek. Yazı tipi [Onest](https://fonts.google.com/specimen/Onest).
