# İETT otobüsü (12 m)

12 metrelik standart İETT otobüsünün gövde, cam, kapı, tekerlek ve iç detaylı modeli.

- Hat: İETT otobüs hatları
- Boyut: 3.2 x 12.0 x 3.3 m (genişlik x uzunluk x yükseklik)
- Üçgen sayısı: 32,017
- Ölçü birimi: metre

## Dosyalar

- `iett_bus.usdz`: Apple SceneKit/Quick Look için orijinal dışa aktarım
- `iett_bus.glb`: glTF 2.0 ikili, dokular gömülü, +Y yukarı
- `iett_bus.blend`: Blender 5.x dosyası, dokular içinde paketli, metre ölçeği (Blender'da Z yukarı)
- `preview.png`: 1024x640 önizleme

## Düzenlenebilir kaynak

`source/` klasöründe elle hazırlanmış Blender kaynağı (`IETTBus.blend`) ve onu üreten Python betikleri (`bus_build/`) bulunur.
Dosyayı Blender ile açıp düzenleyin; betikler Blender içinde sırayla çalıştırılır (sıra için kaynak klasördeki .md dosyasına ya da betik başlıklarına bakın).
Betik yolları dosya konumuna göre hesaplanır. Bazı betikler dışarıda tutulan klasörlere (`export/`, `textures/`, referans görseller) başvurur; bunlar bu depoda yoktur, ilgili adımlar yalnız referans içindir.
Uygulamaya aktarım için `../../../tools/iett/` içindeki `obj_to_iettmesh.py` ve `export_iett.py` kullanılır.

Not: Model yaklaşık bir görsel prototiptir, mühendislik çizimi değildir. Dokulardaki logo ve levhalar ilgili kurumlara aittir, lisansın dışındadır.

## English summary

İETT otobüsü (12 m). Files: .usdz (original export), .glb (glTF binary, +Y up), .blend (Blender, textures packed), preview.png. Size 3.2 x 12.0 x 3.3 m, 32,017 triangles. Generated from the Swift code of the app. Editable Blender source and build scripts are in source/. Approximate visual prototype, not an engineering drawing. Logos in textures are trademarks of their owners and are not covered by the license.
