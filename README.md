# İstanbul Toplu Taşıma Modelleri

![Tüm modeller](overview.jpg)

Üzerinde çalıştığım bir toplu taşıma uygulaması için İstanbul'un metrobüs, otobüs, metro ve tramvay araçlarını, duraklarını ve istasyonlarını 3B olarak modelledim. Bu modelleri, üzerinde çalışmak, geliştirmek ya da kendi projesinde kullanmak isteyen herkes için açık kaynak olarak paylaşıyorum.

Her model kendi klasöründedir ve düzenlenebilir biçimlerde gelir: `.blend` (Blender, dokular paketli), `.glb` (glTF) ve `.usdz`. Her klasörde bir önizleme görseli ve kısa bir açıklama vardır. Birim metredir.

## Klasör yapısı

```
Vehicles/<Model>/   araçlar: *.blend *.glb *.usdz preview.png README.md [source/]
Stations/<Model>/   duraklar ve istasyonlar: aynı dosyalar
tools/
  convert_usdz.py          usdz -> blend + glb + preview.png (Blender)
  conversion_report.json   dönüşüm sonrası üçgen sayısı doğrulaması
  iett/                    otobüs ve metrobüs betiklerinin kullandığı yardımcılar
manifest.json              her modelin üçgen, malzeme ve boyut bilgisi
```

Elle hazırlanmış Blender kaynağı ve üretim betikleri olan modeller: `Vehicles/IETT-Bus`, `Vehicles/Metrobus`, `Stations/IETT-Stop`, `Stations/Zincirlikuyu` (`source/` alt klasörü). Metrobüs durağı modül kiti Node.js ile üretilir (`Stations/Metrobus-Station-Kit/source/station-designer/`). Diğer modeller kodla (parametrik olarak) üretildi; onlar üzerinde `.blend` ya da `.glb` dosyasından çalışabilirsiniz.

## Modeller

| Model | Hat | Klasör | Formatlar | Üçgen | Boyut (m, en x boy x yük.) | Dosya toplamı (MB) |
|---|---|---|---|---|---|---|
| Beylikdüzü terminali | Metrobüs | `Stations/Beylikduzu-Terminal` | usdz, glb, blend | 79,939 | 505.2 x 303.2 x 14.3 | 58.9 |
| İETT otobüs durağı | İETT otobüs hatları | `Stations/IETT-Stop` | usdz, glb, blend | 4,967 | 6.4 x 2.4 x 3.4 | 3.2 |
| M1A tünel portalı | M1A metro | `Stations/Metro-M1A-Portal` | usdz, glb, blend | 6,516 | 7.1 x 44.1 x 9.6 | 46.9 |
| Metrobüs durağı, kemerli tasarım (Beykent) | Metrobüs | `Stations/Metrobus-Station-Arched` | usdz, glb, blend | 12,090 | 76.5 x 128.1 x 10.7 | 3.2 |
| Metrobüs durağı, kelebek tasarım (Avcılar Merkez-Üniversite Kampüsü) | Metrobüs | `Stations/Metrobus-Station-Butterfly` | usdz, glb, blend | 11,784 | 73.8 x 127.4 x 10.7 | 3.1 |
| Metrobüs durağı, düz tasarım (Yenibosna) | Metrobüs | `Stations/Metrobus-Station-Flat` | usdz, glb, blend | 14,066 | 70.2 x 206.6 x 10.7 | 3.7 |
| Metrobüs durağı modül kiti (v2) | Metrobüs | `Stations/Metrobus-Station-Kit` | glb, blend | 2,528 | 8.6 x 16.4 x 17.0 | 0.3 |
| Metrobüs durağı, modüler tasarım (Cumhuriyet Mahallesi) | Metrobüs | `Stations/Metrobus-Station-Modular` | usdz, glb, blend | 9,886 | 65.5 x 116.8 x 10.7 | 2.6 |
| T1 durağı (Tophane) | T1 | `Stations/Tram-T1-Station` | usdz, glb, blend | 3,032 | 2.8 x 70.1 x 3.7 | 42.5 |
| T3 durağı (Bahariye) | T3 | `Stations/Tram-T3-Station` | usdz, glb, blend | 1,470 | 2.5 x 18.0 x 3.4 | 27.5 |
| T4 durağı (Rami) | T4 | `Stations/Tram-T4-Station` | usdz, glb, blend | 1,632 | 6.0 x 62.0 x 4.6 | 42.2 |
| T5 durağı (Cibali) | T5 | `Stations/Tram-T5-Station` | usdz, glb, blend | 2,668 | 3.8 x 70.7 x 3.7 | 30.9 |
| T6 durağı (Sirkeci) | T6 | `Stations/Tram-T6-Station` | usdz, glb, blend | 8,670 | 7.0 x 132.4 x 4.8 | 44.7 |
| Zincirlikuyu aktarma merkezi | Metrobüs / Metro (M2) | `Stations/Zincirlikuyu` | usdz, glb, blend | 16,183 | 549.5 x 496.0 x 22.5 | 6.7 |
| İETT otobüsü (12 m) | İETT otobüs hatları | `Vehicles/IETT-Bus` | usdz, glb, blend | 32,017 | 3.2 x 12.0 x 3.3 | 5.9 |
| M1A metro treni | M1A Yenikapı-Atatürk Havalimanı / Kirazlı | `Vehicles/Metro-M1A` | usdz, glb, blend | 34,184 | 2.7 x 94.9 x 4.9 | 22.1 |
| Metrobüs (körüklü) | Metrobüs (34) | `Vehicles/Metrobus` | usdz, glb, blend | 41,879 | 3.2 x 18.7 x 3.3 | 8.1 |
| T1 tramvayı (Citadis) | T1 Bağcılar-Kabataş | `Vehicles/Tram-T1-Citadis` | usdz, glb, blend | 71,968 | 3.2 x 58.0 x 6.4 | 14.9 |
| T1 tramvayı (Flexity) | T1 Bağcılar-Kabataş | `Vehicles/Tram-T1-Flexity` | usdz, glb, blend | 39,912 | 3.2 x 61.2 x 6.4 | 12.6 |
| T3 nostaljik tramvayı | T3 Kadıköy-Moda | `Vehicles/Tram-T3` | usdz, glb, blend | 43,908 | 2.4 x 11.5 x 5.4 | 21.4 |
| T4 tramvayı | T4 Topkapı-Mescid-i Selam | `Vehicles/Tram-T4` | usdz, glb, blend | 36,096 | 3.0 x 83.5 x 6.4 | 12.1 |
| T5 tramvayı | T5 Eminönü-Alibeyköy | `Vehicles/Tram-T5` | usdz, glb, blend | 87,584 | 3.2 x 67.0 x 4.8 | 16.1 |
| T6 tramvayı | T6 Sirkeci-Kazlıçeşme | `Vehicles/Tram-T6` | usdz, glb, blend | 63,064 | 3.1 x 112.4 x 6.7 | 14.9 |

Üçgen sayıları `manifest.json` ile uyumludur; `.glb` dosyaları yeniden içe aktarıldığında aynı sayılar çıkmıştır (`tools/conversion_report.json`). Marmaray henüz yoktur.

## Nasıl açılır ve düzenlenir

- Blender 4.x/5.x: `.blend` dosyasını açın ya da `.glb` / `.usdz` dosyasını içe aktarın. Blender'da Z yukarıdır, `.glb` dosyaları +Y yukarıdır.
- glTF görüntüleyiciler (three.js editor, Windows 3D Viewer vb.): `.glb`.
- macOS/iOS: `.usdz` dosyasını Quick Look ile (Boşluk tuşu) ya da Reality Composer ile açın.
- `.usdz` dosyalarından `.blend`, `.glb` ve önizlemeyi yeniden üretmek için:

```
blender -b --factory-startup --python tools/convert_usdz.py
blender -b --factory-startup --python tools/convert_usdz.py -- yol/model.usdz
```

## Katkı

Düzeltme, yeni model (Marmaray, vapur, füniküler, metro hatları) ya da daha iyi doku katkılarına açığım. Bir issue açabilir ya da pull request gönderebilirsiniz.

## Notlar

- Modeller yaklaşık görsel modellerdir, mühendislik çizimi değildir; ölçüler gerçek araçlara yakındır ama birebir değildir.
- Bazı dokularda İETT, İBB ve diğer işletmecilerin logoları, levhaları ve plakaları vardır. Bunlar sahiplerinin ticari markalarıdır ve lisansın kapsamında değildir.
- `source/` altındaki betikler kendi çalışma ortamım için yazıldı. Ham dışa aktarım ve referans görsel klasörleri depoda yoktur, bu yüzden betikler daha çok başvuru amaçlıdır.

## Lisans

Creative Commons Attribution 4.0 (CC BY 4.0). Kullanırken "İstanbul Toplu Taşıma Modelleri" adını ve bu depoya bağlantı vererek atıf yapın: https://github.com/gurolcanaltas/istanbul-toplu-tasima-modelleri. Ayrıntılar `LICENSE` dosyasında. Logolar ve işletmeci markaları kapsam dışıdır.

## English summary

3D models of Istanbul public transport vehicles, stops and stations (metrobus, city bus, M1A metro, T1/T3/T4/T5/T6 trams), which I made for a public transport app I am working on. I am sharing them as open source for anyone who wants to work on them, improve them or use them in their own projects. Each model comes as .blend (textures packed), .glb (glTF, +Y up) and .usdz, in metres, with a preview image. Four models also include hand-made Blender sources and build scripts under `source/`. The models are approximate, not engineering drawings. Some textures contain real operator logos and plates (İETT, İBB); those trademarks belong to their owners and are not covered by the license. License: CC BY 4.0, attribution "İstanbul Toplu Taşıma Modelleri" with a link to https://github.com/gurolcanaltas/istanbul-toplu-tasima-modelleri. Contributions are welcome.
