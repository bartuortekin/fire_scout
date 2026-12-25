# Dünya ve yeni engel görüntüleri

**Tarih:** 25 Aralık 2026 · `sim.launch.py sim_mode:=native`. Görüntüler Gazebo GUI'nin `/gui/screenshot` servisiyle, kamera tepeye alınarak (kuzey yukarıda) çekildi.

| Dosya | İçerik |
|---|---|
| `world_top_view_2026-12-25.png` | `firescout_nav_world` tepeden: üstte Oda A (sol) ve Oda B (sağ), ortada koridor, altta Oda C (sol) ve Oda D (sağ). Robot koridorun batı ucunda, başlangıç konumunda (−4.8, 0, 0). |
| `world_with_new_obstacle_2026-12-25.png` | Aynı görünüm, yeni engel (turuncu kutu) çalışma sırasında (0.5, −0.35) konumuna eklenmiş halde. Görüntüdeki yeşil çerçeve Gazebo GUI'nin seçim kutusudur, dünyanın parçası değildir. |

**Yeni engel testi:**
- **Yapılan:** `ros2 run ros_gz_sim create ... -x 0.5 -y -0.35 -z 0` ile engel eklendi, ardından `gz service .../remove` ile kaldırıldı.
- **Beklenen:** engel önerilen konumda görünür; kaldırma komutundan sonra dünyada kalmaz.
- **Gözlenen:** `Entity creation successful`; `gz model -m new_obstacle -p` → (0.5, −0.35, 0). Kaldırmadan sonra `gz model --list` içinde `new_obstacle` yok.

**Test edilmedi:** engelin LiDAR'da ve Nav2 costmap'inde görünmesi (navigasyon aşamasında).
