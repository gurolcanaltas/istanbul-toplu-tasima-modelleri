# Zincirlikuyu aktarma merkezi

Zincirlikuyu metrobüs aktarma merkezi: rampalar, peronlar, yollar (LOD0, gündüz).

- Hat: Metrobüs / Metro (M2)
- Boyut: 549.5 x 496.0 x 22.5 m (genişlik x uzunluk x yükseklik)
- Üçgen sayısı: 16,183
- Ölçü birimi: metre

## Dosyalar

- `zincirlikuyu.usdz`: Apple SceneKit/Quick Look için orijinal dışa aktarım
- `zincirlikuyu.glb`: glTF 2.0 ikili, dokular gömülü, +Y yukarı
- `zincirlikuyu.blend`: Blender 5.x dosyası, dokular içinde paketli, metre ölçeği (Blender'da Z yukarı)
- `preview.png`: 1024x640 önizleme

## Düzenlenebilir kaynak

`source/` klasöründe elle hazırlanmış Blender kaynağı (`ZincirlikuyuStation.blend`) ve onu üreten Python betikleri (`zincirlikuyu_build/`) bulunur.
Dosyayı Blender ile açıp düzenleyin; betikler Blender içinde sırayla çalıştırılır (sıra için kaynak klasördeki .md dosyasına ya da betik başlıklarına bakın).
Betik yolları dosya konumuna göre hesaplanır. Bazı betikler dışarıda tutulan klasörlere (`export/`, `textures/`, referans görseller) başvurur; bunlar bu depoda yoktur, ilgili adımlar yalnız referans içindir.
Uygulamaya aktarım için `../../../tools/iett/` içindeki `obj_to_iettmesh.py` ve `export_iett.py` kullanılır.

Not: Model yaklaşık bir görsel prototiptir, mühendislik çizimi değildir. Dokulardaki logo ve levhalar ilgili kurumlara aittir, lisansın dışındadır.

## English summary

Zincirlikuyu aktarma merkezi. Files: .usdz (original export), .glb (glTF binary, +Y up), .blend (Blender, textures packed), preview.png. Size 549.5 x 496.0 x 22.5 m, 16,183 triangles. Generated from the Swift code of the app. Editable Blender source and build scripts are in source/. Approximate visual prototype, not an engineering drawing. Logos in textures are trademarks of their owners and are not covered by the license.
