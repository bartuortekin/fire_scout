# TF ağacı (final temel altyapı, `map` henüz yok)

**Tarih:** 25 Aralık 2026 · `sim.launch.py sim_mode:=native` çalışırken `ros2 run tf2_tools view_frames`

**Beklenen:** `odom → base_link → lidar_link` zinciri tam; model öneki yok; her dönüşümü tek bir düğüm yayınlıyor.

**Gözlenen** (`rqt_tf_tree_odom_base_lidar_2026-12-25.png`: rqt_tf_tree penceresi; `tf_tree_odom_base_lidar_2026-12-25.pdf`: `view_frames` çıktısı):

| Dönüşüm | Yayıncı | Hız |
|---|---|---|
| `odom → base_link` | Gazebo DiffDrive → `ros_gz_bridge` (`/tf`) | 29.8 Hz |
| `base_link → left/right_wheel_link` | `robot_state_publisher` (`/joint_states`'ten) | 20.4 Hz |
| `base_link → lidar_link`, `camera_link`, `imu_link`, `bumper_link`, `caster_link`, `top_panel` | `robot_state_publisher` (`/tf_static`) | statik |

Ek kontroller:
- `/odom` header: `frame_id: odom`, `child_frame_id: base_link`; `/scan` `frame_id: lidar_link`.
- 3 saniyelik `/tf` kaydında köprü yalnızca `odom → base_link`, robot_state_publisher yalnızca teker dönüşümlerini yayınladı; çakışan yayın yok.
- `tf2_echo odom lidar_link` çözülüyor.

**rqt_tf_tree görüntüsü nasıl alındı:** `rqt_tf_tree`, pencereyi 1600×900'e büyüten, grafiği yenileyen ve pencereyi Qt `grab()` ile PNG'ye kaydeden küçük bir sarmalayıcıyla (`rqt_tf_shot.py`) çalıştırıldı: `python3 rqt_tf_shot.py cikti.png --force-discover --ros-args -p use_sim_time:=true`. `map` eklendiğinde son görüntü aynı komutla alınabilir. Görüntü, pencerenin kendisidir; masaüstü görüntüsü değildir.

**Not:** `map` frame'i mapping/navigasyon aşamasında eklenecek; rapordaki son TF görüntüsü (`map → odom → base_link → lidar_link`) o zaman alınmalı.

**Karşılaşılan sorun:** Görüntü alınırken yanlışlıkla iki simülasyon aynı anda açıktı (iki köprü, iki robot_state_publisher, iki `/clock`). Saat geri sıçradığı için robot_state_publisher teker TF'lerini yayınlamayı bıraktı ve rqt `TF_OLD_DATA` uyarıları verdi. Simülasyon temiz yeniden başlatılınca düzeldi; bu PNG temiz oturumdan alındı. Ders: aynı anda tek simülasyon çalıştırın (`ros2 node list`'te aynı addan iki düğüm görünmemeli).

## Tam TF ağacı, `map` dahil (rapor için)

**Tarih:** 26 Aralık 2026 · `mapping.launch.py sim_mode:=native` (main, PR #6 ve #7 birleşmiş haliyle) · `rqt_tf_tree_map_odom_base_lidar_2026-12-26.png`

- **Beklenen:** `map → odom → base_link → sensör frame'leri`.
- **Gözlenen:** `map → odom` (SLAM Toolbox, 8.4 Hz), `odom → base_link` (DiffDrive/köprü, 29.8 Hz), `base_link → left/right_wheel_link` (robot_state_publisher, 20.4 Hz), `base_link → lidar_link, camera_link, imu_link, bumper_link, caster_link, top_panel` (statik).
- `use_sim_time` değeri `robot_state_publisher`, `ros_gz_bridge`, `slam_toolbox` ve `rviz` düğümlerinin dördünde de `True` (`ros2 param get`).
- **Navigasyon modu** (`map → odom`'u AMCL yayınlar) henüz test edilmedi; navigation main'e girince aynı komutla görüntü alınmalı.
