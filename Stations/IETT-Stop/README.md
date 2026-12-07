# İETT otobüs durağı

Cam ve çelik İETT otobüs durağı: bank, reklam panosu, hat tabelası, kaldırım.

- Hat: İETT otobüs hatları
- Boyut: 6.4 x 2.4 x 3.4 m (genişlik x uzunluk x yükseklik)
- Üçgen sayısı: 4,967
- Ölçü birimi: metre

## Dosyalar

- `iett_stop.usdz`: Apple SceneKit/Quick Look için orijinal dışa aktarım
- `iett_stop.glb`: glTF 2.0 ikili, dokular gömülü, +Y yukarı
- `iett_stop.blend`: Blender 5.x dosyası, dokular içinde paketli, metre ölçeği (Blender'da Z yukarı)
- `preview.png`: 1024x640 önizleme

## Düzenlenebilir kaynak

`source/` klasöründe elle hazırlanmış Blender kaynağı (`IETTStop.blend`) ve onu üreten Python betikleri (`stop_build/`) bulunur.
Dosyayı Blender ile açıp düzenleyin; betikler Blender içinde sırayla çalıştırılır (sıra için kaynak klasördeki .md dosyasına ya da betik başlıklarına bakın).
Betik yolları dosya konumuna göre hesaplanır. Bazı betikler dışarıda tutulan klasörlere (`export/`, `textures/`, referans görseller) başvurur; bunlar bu depoda yoktur, ilgili adımlar yalnız referans içindir.
Uygulamaya aktarım için `../../../tools/iett/` içindeki `obj_to_iettmesh.py` ve `export_iett.py` kullanılır.

Not: Model yaklaşık bir görsel prototiptir, mühendislik çizimi değildir. Dokulardaki logo ve levhalar ilgili kurumlara aittir, lisansın dışındadır.

## English summary

İETT otobüs durağı. Files: .usdz (original export), .glb (glTF binary, +Y up), .blend (Blender, textures packed), preview.png. Size 6.4 x 2.4 x 3.4 m, 4,967 triangles. Generated from the Swift code of the app. Editable Blender source and build scripts are in source/. Approximate visual prototype, not an engineering drawing. Logos in textures are trademarks of their owners and are not covered by the license.
