# Metrobüs (körüklü)

Üç parçalı (ön, körük, arka) körüklü metrobüs aracı.

- Hat: Metrobüs (34)
- Boyut: 3.2 x 18.7 x 3.3 m (genişlik x uzunluk x yükseklik)
- Üçgen sayısı: 41,879
- Ölçü birimi: metre

## Dosyalar

- `metrobus.usdz`: Apple SceneKit/Quick Look için orijinal dışa aktarım
- `metrobus.glb`: glTF 2.0 ikili, dokular gömülü, +Y yukarı
- `metrobus.blend`: Blender 5.x dosyası, dokular içinde paketli, metre ölçeği (Blender'da Z yukarı)
- `preview.png`: 1024x640 önizleme

## Düzenlenebilir kaynak

`source/` klasöründe elle hazırlanmış Blender kaynağı (`IETTMetrobus.blend`) ve onu üreten Python betikleri (`metrobus_build/`) bulunur.
Dosyayı Blender ile açıp düzenleyin; betikler Blender içinde sırayla çalıştırılır (sıra için kaynak klasördeki .md dosyasına ya da betik başlıklarına bakın).
Betik yolları dosya konumuna göre hesaplanır. Bazı betikler dışarıda tutulan klasörlere (`export/`, `textures/`, referans görseller) başvurur; bunlar bu depoda yoktur, ilgili adımlar yalnız referans içindir.
Uygulamaya aktarım için `../../../tools/iett/` içindeki `obj_to_iettmesh.py` ve `export_iett.py` kullanılır.
Metrobüs betikleri gövde parçaları için kardeş klasördeki `Vehicles/IETT-Bus/source/bus_build/` betiklerini kullanır.

Not: Model yaklaşık bir görsel prototiptir, mühendislik çizimi değildir. Dokulardaki logo ve levhalar ilgili kurumlara aittir, lisansın dışındadır.

## English summary

Metrobüs (körüklü). Files: .usdz (original export), .glb (glTF binary, +Y up), .blend (Blender, textures packed), preview.png. Size 3.2 x 18.7 x 3.3 m, 41,879 triangles. Generated from the Swift code of the app. Editable Blender source and build scripts are in source/. Approximate visual prototype, not an engineering drawing. Logos in textures are trademarks of their owners and are not covered by the license.
