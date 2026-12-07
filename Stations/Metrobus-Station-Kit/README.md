# Metrobüs durağı modül kiti (v2)

Metrobüs duraklarını kurmak için kullanılan parametrik modül kiti: her `kit_*` modülü orijinde ayrı bir parça olarak durur (modül kütüphanesi).

- Hat: Metrobüs
- Üçgen sayısı: 2,528 (kit glb, Blender'a aktarıldığında)
- Boyut: 8.58 x 17.0 x 16.37 m (Blender X x Y x Z; glb içinde Y yukarı)
- Üreten kod: `source/station-designer/generate.js` (Node.js, three.js)

## Dosyalar

- `metrobus_station_kit_v2.glb`: ana çıktı (glTF 2.0 ikili)
- `metrobus_station_kit_v2.blend`: glb'den Blender'a aktarım
- `report.json`: modül ve malzeme raporu
- `preview.png`: önizleme

## Yeniden üretme

```
cd source/station-designer
npm install        # three@0.170
node generate.js   # varsayılan çıktı: out/, --out <klasör> ile değiştirilir
blender -b --python glb_to_usdz.py -- IN.glb OUT.usdz   # isteğe bağlı usdz
```

`generate.js` yalnız `src/kit.js`, `src/glb.js` ve `stations.json` dosyalarını kullanır. `glb_to_usdz.py` aynı klasördeki `trees_kit.py` dosyasından yararlanır (orijinal projede başka bir yerdeydi; yolu bu kopyada yerel olarak düzeltilmiştir).

Not: Model yaklaşık bir görsel prototiptir, mühendislik çizimi değildir.

## English summary

Parametric module kit for Metrobus stations (glTF binary + Blender import + preview). Regenerate with Node.js: `cd source/station-designer && npm install && node generate.js`. Approximate visual prototype.
