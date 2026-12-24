# Final projesi: Mapping (SLAM Toolbox)

Sorumlu: Ahmet Alp Tiftik · Dal: `feature/final-mapping`

## Dosyalar

| Dosya | İçerik |
|---|---|
| `firescout_navigation/config/slam_params.yaml` | SLAM Toolbox (online async, mapping modu) parametreleri |
| `firescout_navigation/launch/mapping.launch.py` | `sim.launch.py` (dünya + robot) + SLAM Toolbox + RViz |
| `firescout_navigation/rviz/mapping.rviz` | Harita, LiDAR, robot modeli ve TF görünümü (sabit frame `map`) |

`mapping.launch.py`, `firescout_navigation` paketinin iskeletine ve `sim.launch.py`'ye
(`feature/final-base`, Bartu) bağlıdır; o dal main'e girmeden bu dal tek başına derlenmez.

## Çalıştırma

1. Mapping modunu başlat (native bilgisayarda `sim_mode:=native`, VMware'de varsayılan `vm`):
   `ros2 launch firescout_navigation mapping.launch.py sim_mode:=native`
2. İkinci bir terminalde robotu klavyeyle sür:
   `ros2 run teleop_twist_keyboard teleop_twist_keyboard`
3. Robotu yavaş sür; her odaya gir, koridoru iki yönde geç, en az bir kez başlangıç noktasına
   dönerek döngü kapat (loop closure). Harita RViz'de canlı büyür.
4. Haritayı kaydet (paket kaynağındaki `maps/` klasörüne):
   `ros2 run nav2_map_server map_saver_cli -f firescout_navigation/maps/firescout_map --ros-args -p use_sim_time:=true`
   Çıktı: `firescout_map.pgm` + `firescout_map.yaml` (görüntü yolu göreli yazılır).

## Değiştirilen parametreler ve nedenleri

Başlangıç noktası: SLAM Toolbox 2.10 `mapper_params_online_async.yaml`.

| Parametre | Varsayılan | FireScout | Neden |
|---|---|---|---|
| `base_frame` | `base_footprint` | `base_link` | Robotta `base_footprint` frame'i yok |
| `use_sim_time` | — | `true` | Gazebo saati (ödev şartı) |
| `max_laser_range` | 20.0 | 7.5 | Sensör menzili 8.0 m; son yarım metre gürültülü |
| `min_laser_range` | 0.0 | 0.12 | Sensörün `range_min` değeri 0.10 m |
| `scan_buffer_maximum_scan_distance` | 10.0 | 8.0 | Sensör menziliyle uyumlu |
| `minimum_travel_distance` | 0.5 | 0.2 | Yavaş robot ve küçük odalar: daha sık tarama |
| `minimum_travel_heading` | 0.5 | 0.2 | Dönüşlerde ~11°'de bir tarama |
| `minimum_time_interval` | 0.5 | 0.25 | LiDAR 8 Hz; en fazla her ikinci tarama işlenir |
| `map_update_interval` | 5.0 | 2.0 | Harita RViz'de daha sık güncellenir (ödev: "while it is being built") |
| `transform_timeout` | 0.2 | 0.5 | Simülasyonda (özellikle VM'de) TF gecikmeli gelebiliyor |
| `enable_interactive_mode` | true | false | Pose graph elle düzenlenmiyor; işlemci tasarrufu |

Loop closure açık bırakıldı (`do_loop_closing: true`); çözünürlük 0.05 m.

## Test (24 Aralık 2026, native, geçici altyapıyla)

Bartu'nun temel dalı henüz hazır olmadığı için repoya girmeyen geçici bir `sim.launch.py` ile
denendi: vize dünyası, DiffDrive frame adları `odom`/`base_link`, `/odom` ve `/tf` köprüsü.

- `mapping.launch.py` dünya, robot, SLAM Toolbox ve RViz'i açtı; tek köprü, tek SLAM düğümü.
- TF zinciri `map → odom → base_link → lidar_link` tam.
- Harita RViz'de canlı büyüdü; `map_saver_cli` ile `.pgm` + `.yaml` kaydedildi, duvarlar dik açılı.
- Başlangıç şeridinde yerinde dönüşlü kısa bir turdan sonra SLAM konumu gerçek konumdan
  ≈ 6 cm ve ≈ 0.002 rad farklı (Gazebo gerçek pozuyla karşılaştırma).

## Temel dala ilişkin bulgular (Bartu'ya)

1. **Docker imajı:** Yeni SLAM Toolbox/Nav2 paketleri, temel imajdaki eski ROS çekirdek
   kütüphaneleriyle açılmıyor (`undefined symbol: has_buffer_fields_std_msgs__msg__Header`).
   Paketleri kurmadan önce ROS paketlerinin güncellenmesi gerekiyor. VM'de de aynı geçerli:
   önce sistem güncellemesi, sonra Nav2/SLAM kurulumu.
2. **Odometri dönüşü ~%11 eksik ölçüyor.** Düz zeminde üç ayrı testte gerçek/odometri dönüşü:
   2.09/1.86, 2.83/2.52, 1.71/1.52 rad; düz gidişte odometri doğru (1.03/1.035 m). Tekerlekler
   zemine iç kenarlarından değiyor olabilir: 0.31 − 0.035 ≈ 0.275 m. Geçici altyapıda yalnızca
   DiffDrive eklentisinin `wheel_separation` değeri 0.277 yapılınca (teker yerleri aynı kaldı)
   yerinde dönüşte hata %0.5'e indi (gerçek 1.829, odometri 1.820 rad). SLAM bu hatayı LiDAR
   eşlemesiyle büyük ölçüde düzeltse de AMCL ve Nav2 odometriye daha çok güveniyor; temel dalda
   kalibrasyon önerilir.
3. Birden fazla köprü aynı anda çalışırsa (`/clock` ve `/tf` iki kez yayınlanır) SLAM
   "jump back in time" uyarısıyla TF tamponunu sürekli temizliyor ve `map` frame'i oluşmuyor.
   Yeniden başlatmadan önce eski köprü ve robot_state_publisher süreçleri kapatılmalı.
