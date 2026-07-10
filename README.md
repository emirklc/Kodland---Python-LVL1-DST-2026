# ESCAPE

Pygame Zero ile yapılmış, üstten görünüşlü (top-down) bir roguelike oyunu.
Karakter, birbirine koridorlarla bağlı odalardan oluşan bir zindanda
hücreden hücreye ilerler. Devriye gezen düşmanlardan kaçınabilir ya da
onlara uzaktan hançer fırlatarak saldırabilir; hedef odadaki eşyaya
ulaşarak zindandan kaçmayı başarır.

## Çalıştırma

```
pip install pgzero
pgzrun main.py
```

## Kontroller

- **Ok tuşları**: hareket (hücreden hücreye, animasyonlu geçiş)
- **SPACE**: baktığın yöne hançer fırlat
- **Fare**: menü butonlarına tıklama

## Amaç

Örümcek ve yengeç gibi düşmanlara değmeden (ya da onları öldürerek)
sağdaki odaya ulaşıp mavi iksiri topla. HP sıfırlanırsa oyun biter.

## Özellikler

- 3 odadan oluşan, koridorlarla bağlı zindan
- Kahraman ve düşmanlar için ayrı ayrı hareket/bekleme (idle) animasyonları
- Uzaktan saldırı: fırlatılan hançer düşmana çarpınca hasar verir, düşman
  yeterince hasar alınca ölür.
- Arka plan müziği ve efekt sesleri (çarpışma, ödül, saldırı, tıklama)

## Klasör Yapısı

```
main.py     - oyun kodu
images/     - karakter, düşman ve zindan sprite'ları
sounds/     - efekt sesleri
music/      - arka plan müziği
```

## Kaynaklar

- Görseller: [Kenney.nl](https://kenney.nl/) (CC0)
- Sesler ve müzik: [mixkit.co](https://mixkit.co/) (ücretsiz lisans)
