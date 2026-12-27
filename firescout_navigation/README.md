# firescout_navigation

FireScout final projesi paketi: ortak simülasyon, SLAM ile haritalama, AMCL ile konum bulma ve Nav2 ile navigasyon.
Robot modeli midterm paketinden (`firescout_fs01`) kullanılır.

| Dosya | Sorumlu | Durum |
|---|---|---|
| `launch/sim.launch.py`, `config/bridge_final.yaml`, `worlds/` | Bartu | hazır |
| `launch/mapping.launch.py`, `config/slam_params.yaml`, `rviz/mapping.rviz`, `maps/firescout_map.*` | Ahmet Alp | hazır |
| `launch/navigation.launch.py`, `config/nav2_params.yaml`, `rviz/navigation.rviz`, `scripts/navigate_goals.py` | Tuana | hazır |

## Kurulum

### Seçenek A: Docker (Ubuntu 26.04 olmayan bilgisayar, ör. Ubuntu 24.04)

ROS 2 Lyrical yalnızca Ubuntu 26.04'te paket olarak var. Başka bir Ubuntu sürümünde ortam
Docker içinde kurulur; Gazebo ve RViz pencereleri host ekranında açılır.

```bash
cd ~/fire_scout                                   # repo kökü
docker build --build-arg UID=$(id -u) --build-arg GID=$(id -g) -t mobrob:lyrical docker/
docker/robo 'cd /ws && colcon build --symlink-install --packages-select firescout_fs01 firescout_navigation'
docker/robo                                       # konteynerde kabuk açar (ROS ortamı otomatik yüklü)
```

- `docker/robo '<komut>'` tek komut çalıştırır, `docker/robo stop` konteyneri kapatır.
- Çalışma alanı host'ta `~/firescout_ws` (değiştirmek için `FIRESCOUT_WS=/yol`); repo konteynerde
  `/ws/src/fire_scout` olarak bağlanır, dosyalar host'ta düzenlenebilir.
- İmaj Nav2, SLAM Toolbox ve rqt_tf_tree'yi içerir. Kurulumdan önce `apt-get upgrade` yapılır:
  yeni Nav2/SLAM paketleri, temel imajdaki eski ROS çekirdek kütüphaneleriyle açılmıyor
  (`undefined symbol: has_buffer_fields_...`). VM'de veya native kurulumda da aynı sıra geçerli.
- Aşağıdaki çalıştırma komutları konteyner içindeki kabukta aynen kullanılır; `source` adımı
  gerekmez, konteyner ROS'u ve `/ws/install` ortamını kendisi yükler.

### Seçenek B: Native (Ubuntu 26.04) veya VM

```bash
sudo apt update && sudo apt upgrade     # önce güncelle (yukarıdaki nota bak)
sudo apt install ros-lyrical-xacro ros-lyrical-ros-gz ros-lyrical-robot-state-publisher \
  ros-lyrical-rviz2 ros-lyrical-teleop-twist-keyboard \
  ros-lyrical-slam-toolbox ros-lyrical-navigation2 ros-lyrical-nav2-bringup \
  ros-lyrical-rqt-tf-tree python3-colcon-common-extensions

mkdir -p ~/firescout_ws/src
ln -s ~/fire_scout/firescout_fs01 ~/firescout_ws/src/       # repo yolunu kendi bilgisayarına göre değiştir
ln -s ~/fire_scout/firescout_navigation ~/firescout_ws/src/
cd ~/firescout_ws && source /opt/ros/lyrical/setup.bash
colcon build --symlink-install --packages-select firescout_fs01 firescout_navigation
source install/setup.bash
```

Symlink (veya `--symlink-install`) sayesinde repodaki değişiklikler yeniden kopyalamadan workspace'e yansır; yeni dosya eklenince yine `colcon build` gerekir.

## Çalıştırma (demo sırası)

Her yeni terminalde önce:

```bash
source /opt/ros/lyrical/setup.bash
source ~/firescout_ws/install/setup.bash
```

`sim_mode:=vm` VMware için (varsayılan), `sim_mode:=native` normal Ubuntu için. Aynı anda yalnızca **bir** simülasyon açık olmalı; iki kopya TF ve saati bozar.

### 1. Haritalama: `mapping.launch.py` (dünya + robot + SLAM Toolbox + RViz)

```bash
ros2 launch firescout_navigation mapping.launch.py sim_mode:=native
ros2 run teleop_twist_keyboard teleop_twist_keyboard        # ayrı terminal; i ileri, j/l dön, k dur
```

Teleop'un varsayılan hızı (0.5 m/s, 1.0 rad/s) bu robot ve küçük odalar için fazla. Başlarken `x` tuşuna
8–9 kez (ileri hız ≈ 0.2 m/s), `c` tuşuna 6–7 kez (dönüş ≈ 0.5 rad/s) bas. Tuşlar teleop terminali seçiliyken çalışır.

Harita RViz'de robot gezdikçe büyür. Bütün odalar dolaşıldıktan sonra kaydetmek için (repo kökünden):

```bash
ros2 run nav2_map_server map_saver_cli -f firescout_navigation/maps/firescout_map --ros-args -p use_sim_time:=true
```

> **Dikkat:** bu komut repodaki haritanın üstüne yazar. Sadece denemek için başka bir yere kaydet
> (ör. `-f /tmp/demo_map`). Repodaki haritayı yeniliyorsan, kaydettikten sonra `firescout_map.yaml`
> içindeki `origin` **x değerinden 4.8 çıkar**. SLAM haritanın başlangıcını robotun doğduğu (−4.8, 0)
> noktasına koyar; bu düzeltme olmadan harita koordinatları dünya koordinatlarından 4.8 m kayar ve
> AMCL başlangıç konumu, hedefler ve engel konumu yanlış yere düşer.

Ayrıntı: [`docs/FINAL_MAPPING.md`](../docs/FINAL_MAPPING.md).

### 2–3. Konum bulma ve navigasyon: `navigation.launch.py` (dünya + robot + kayıtlı harita + AMCL + Nav2 + RViz)

SLAM çalışmaz; harita `maps/firescout_map.yaml` dosyasından yüklenir. AMCL başlangıç konumunu (−4.8, 0, 0) kendisi alır.

```bash
ros2 launch firescout_navigation navigation.launch.py sim_mode:=native
```

- **Yanlış başlangıç testi:** RViz'de **2D Pose Estimate** ile robotu bilerek yanlış bir yere koy; ParticleCloud'u izle. Robotu teleop ile döndürüp hareket ettirince parçacıklar gerçek konuma toplanır. Kayıtlar: [`evidence/final/localization/`](../evidence/final/localization/).
- **Yeni engel:** harita kaydedildikten sonra, navigasyon açıkken eklenir (komut aşağıda, [Yeni engel](#yeni-engel-worldsnew_obstaclesdf)).
- **Üç hedef sırayla** (B → D → C), ayrı terminalde:

```bash
python3 $(ros2 pkg prefix firescout_navigation)/share/firescout_navigation/scripts/navigate_goals.py
python3 $(ros2 pkg prefix firescout_navigation)/share/firescout_navigation/scripts/navigate_goals.py --goals D C   # yalnız seçilenler
```

Hedefler RViz'den **Nav2 Goal** aracıyla da verilebilir. Kayıtlar: [`evidence/final/navigation/`](../evidence/final/navigation/).

## Ortak simülasyon: `sim.launch.py`

Gazebo + `firescout_nav_world` + robot spawn + final köprüsü + robot_state_publisher. **RViz başlatmaz.**

```bash
ros2 launch firescout_navigation sim.launch.py sim_mode:=vm        # VMware (varsayılan)
ros2 launch firescout_navigation sim.launch.py sim_mode:=native    # normal Ubuntu
ros2 launch firescout_navigation sim.launch.py sim_mode:=native x:=-4.8 y:=0.0 yaw:=0.0
```

| Argüman | Varsayılan | Açıklama |
|---|---|---|
| `sim_mode` | `vm` | `vm`: yazılımsal grafik, ayrı sunucu/GUI (midterm'de VMware'de doğrulandı). `native`: standart Gazebo. |
| `x`, `y`, `yaw` | `-4.8`, `0.0`, `0.0` | Robotun doğduğu konum (m, m, rad). |

Hibrit ekran kartlı (NVIDIA + dahili) dizüstünde Gazebo'yu NVIDIA ile açmak için komutun başına
`__NV_PRIME_RENDER_OFFLOAD=1 __GLX_VENDOR_LIBRARY_NAME=nvidia` eklenebilir.

`mapping.launch.py` / `navigation.launch.py` içinden çağırma:

```python
sim = IncludeLaunchDescription(
    PythonLaunchDescriptionSource(os.path.join(
        get_package_share_directory('firescout_navigation'), 'launch', 'sim.launch.py')),
    launch_arguments={'sim_mode': LaunchConfiguration('sim_mode')}.items())
```

Teleop (Twist yayınlar, köprü de Twist bekler):

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

## Topic'ler ve mesaj tipleri

| Topic | Tip | Yön | Kaynak |
|---|---|---|---|
| `/scan` | `sensor_msgs/msg/LaserScan` | Gazebo → ROS | gpu_lidar, 8 Hz, 360 ışın, 0.10–8.0 m, frame `lidar_link` |
| `/odom` | `nav_msgs/msg/Odometry` | Gazebo → ROS | DiffDrive, 30 Hz, `odom` → `base_link` |
| `/tf` | `tf2_msgs/msg/TFMessage` | Gazebo → ROS + ROS | köprü: yalnız `odom → base_link`; robot_state_publisher: teker TF'leri |
| `/tf_static` | `tf2_msgs/msg/TFMessage` | ROS | robot_state_publisher: `base_link →` sensör frame'leri |
| `/cmd_vel` | `geometry_msgs/msg/Twist` | ROS → Gazebo | Nav2 veya teleop (stamped değil) |
| `/joint_states` | `sensor_msgs/msg/JointState` | Gazebo → ROS | teker açıları |
| `/clock` | `rosgraph_msgs/msg/Clock` | Gazebo → ROS | simülasyon zamanı (`use_sim_time: true`) |
| `/map` | `nav_msgs/msg/OccupancyGrid` | ROS | SLAM Toolbox (mapping) / map_server (navigasyon) |

## TF ağacı

```
map ──(SLAM Toolbox veya AMCL, asla ikisi birden)──> odom ──(Gazebo DiffDrive)──> base_link
                                                                              ├── lidar_link   (statik, z = 0.26 m; ışın yüksekliği ≈ 0.32 m)
                                                                              ├── left/right_wheel_link (joint_states)
                                                                              └── camera_link, imu_link, bumper_link, caster_link, top_panel (statik)
```

Doğrulama: [`evidence/final/tf_tree/`](../evidence/final/tf_tree/README.md).

## Dünya: `worlds/firescout_nav_world.sdf`

Dünya adı `firescout_nav_world`. 12 × 10 m (x: −6…6, y: −5…5), duvarlar 1.0 m. Şema ölçeksizdir; kesin değerler tabloda.

```
 y=5 ┌───────────────┬───────────────────────────┐
     │  A  kontrol   │  B  üretim alanı          │
     │  (5×4)        │  (7×4)                    │
 y=1 ├────┐  ┌───────┴───────────┐  ┌────────────┤   kapılar 1.2 m
     │ S→   koridor (net ≈1.85 m)           X    │   S: başlangıç (-4.8, 0)
 y=-1├───────────┐  ┌──────────────────┐  ┌──────┤   X: yeni engel önerisi (0.5, -0.35)
     │  C  depo (8×4)          │  D  pompa (4×4) │
 y=-5└─────────────────────────┴─────────────────┘
    x=-6                      x=2               x=6
```

| Alan | Sınırlar | Kapı (koridora) | İçindekiler |
|---|---|---|---|
| Oda A, kontrol | x −6…−1, y 1…5 | x −4.2…−3.0 | masa, dolap, kolon |
| Oda B, üretim | x −1…6, y 1…5 | x 2.0…3.2 | tank, kasa, L raf |
| Koridor | x −6…6, y −1…1 | — | boş (yeni engel için) |
| Oda C, depo | x −6…2, y −5…−1 | x −2.2…−1.0 | iki raf sırası, kasa, varil |
| Oda D, pompa | x 2…6, y −5…−1 | x 3.6…4.8 | pompa, kutu |

Tasarım gerekçeleri:
- **Asimetri:** odaların boyutu, kapı konumu ve eşya düzeni farklı; AMCL yanlış başlangıç testinde robot bir odayı başka bir odayla karıştırmasın.
- **Kapı 1.2 m, koridor ≈ 1.85 m:** robot 0.35 m geniş; costmap şişirmesiyle birlikte rahat geçebilsin, koridordaki yeni engelin yanından dolaşabilsin.
- **Engeller ≥ 0.6 m, duvarlar 1.0 m:** LiDAR 0.32 m yükseklikte tarıyor; daha alçak engeller haritaya girmez.
- **Rampa/tümsek yok:** 2D navigasyon düz zemin varsayar.
- **8 m LiDAR menzili:** koridorun her noktasından en az bir kapı boşluğu veya uç duvar menzil içinde; odalarda eşyalar SLAM'a tutunacak özellik verir.

**Başlangıç konumu:** `x = -4.8, y = 0.0, yaw = 0.0` (koridorun batı ucu, doğuya bakıyor). Odometri bu noktada (0, 0) başlar.

## Yeni engel: `worlds/new_obstacle.sdf`

0.4 × 0.4 × 0.6 m turuncu kutu, statik. **Dünyada yok**; harita kaydedildikten sonra, navigasyon çalışırken eklenir:

```bash
ros2 run ros_gz_sim create -world firescout_nav_world -name new_obstacle \
  -file $(ros2 pkg prefix firescout_navigation)/share/firescout_navigation/worlds/new_obstacle.sdf \
  -x 0.5 -y -0.35 -z 0
```

Kaldırmak için:

```bash
gz service -s /world/firescout_nav_world/remove --reqtype gz.msgs.Entity --reptype gz.msgs.Boolean \
  --timeout 2000 --req 'name: "new_obstacle" type: MODEL'
```

**Önerilen konum (0.5, −0.35):** koridorun ortası. Engelin kuzeyinde ≈ 1.07 m boşluk kalır (robot buradan dolaşır); güneyindeki 0.38 m'lik boşluktan robot geçemez. Batıdan doğuya giden her rota, örneğin başlangıç → Oda B veya Oda D, bu noktadan geçer.

Kullanılan hedefler (`scripts/navigate_goals.py`): G1 Oda B `(4.0, 2.6)`, G2 Oda D `(3.2, -2.5)`, G3 Oda C `(-1.8, -2.8)`. Başlangıç → G1 ve G2 → G3 rotaları koridorda engelin yanından geçer.

## Yapılandırma değişiklikleri (rapordaki "Configuration" bölümü için)

| Dosya | Değişiklik | Neden |
|---|---|---|
| `firescout_fs01/urdf/firescout.urdf.xacro` | DiffDrive'a `<frame_id>odom</frame_id>`, `<child_frame_id>base_link</child_frame_id>` | Yazılmazsa Gazebo frame'lerin başına model adını ekler (`firescout_fs01/odom`), TF ağacı kopar; SLAM ve Nav2 çalışmaz. |
| `firescout_fs01/urdf/firescout.urdf.xacro` | DiffDrive `wheel_separation` 0.31 → 0.275 m (yeni `diff_drive_wheel_sep` özelliği; geometri 0.31 kaldı) | Ölçümde robot dönüşlerde odometrinin gösterdiğinden ~%12.5 fazla dönüyordu (tek dönüşte ~16° hata). 0.275 ile yön hatası < 1°. Ayrıntı: [`evidence/final/odometry/`](../evidence/final/odometry/README.md). |
| `config/bridge_final.yaml` (yeni) | `/odom` ve `/tf` Gazebo → ROS köprülendi; kamera, IMU ve bumper çıkarıldı | Midterm'de odometri köprülenmiyordu; SLAM/AMCL/Nav2 odometri ve `odom → base_link` TF'sine ihtiyaç duyar. Midterm köprüsü değişmedi. |
| `launch/sim.launch.py` | robot_state_publisher, köprü ve spawn düğümlerinde `use_sim_time: true` | Bütün düğümler Gazebo zamanını kullanmalı (ödev maddesi 7). |
| `launch/sim.launch.py` | spawn yüksekliği 0.05 m (midterm 0.15 m) | `base_link` orijini zeminde; robot düşerek değil, neredeyse oturarak başlasın. |

## Doğrulama durumu (25 Aralık 2026, native)

| Kontrol | Sonuç |
|---|---|
| `colcon build` (iki paket), kurulum alanında 6 klasör | geçti |
| `gz sdf -k` dünya ve engel dosyası | geçerli |
| `sim.launch.py sim_mode:=native` ile dünya ve robot açılıyor | geçti |
| Topic'ler ve tipleri (`ros2 topic list -t`) | tablodaki gibi; `/odom` ≈ 28–30 Hz, `/scan` ≈ 8 Hz |
| Frame adları önek içermiyor, TF zinciri tam, çift yayıncı yok | geçti |
| `/cmd_vel` ile sürüş, odometri ↔ Gazebo pozu | birkaç cm ve < 1° |
| Yeni engelin çalışma sırasında eklenmesi ve kaldırılması | geçti (poz doğru; [`evidence/final/world/`](../evidence/final/world/README.md)) |
| `rqt_tf_tree` görüntüsü | alındı ([`evidence/final/tf_tree/`](../evidence/final/tf_tree/README.md)) |
| midterm birim testleri (`firescout_fs01/test`) | 101/101 geçti |
| `sim_mode:=vm` | **test edilmedi** (VM'de denenmeli) |
| `teleop_twist_keyboard` ile klavyeden sürüş | bu turda test edilmedi; 25–26 Aralık'ta harita teleop ile çıkarıldı ([`docs/FINAL_MAPPING.md`](../docs/FINAL_MAPPING.md)) |
| Yeni engelin LiDAR/costmap'te görünmesi | bu turda test edilmedi; navigasyon testlerinde geçti ([`evidence/final/navigation/`](../evidence/final/navigation/)) |

### Entegrasyon (27 Aralık 2026, native, main'e birleşmiş üç parça)

| Kontrol | Sonuç |
|---|---|
| `mapping.launch.py`: SLAM `map → odom` yayınlıyor, `use_sim_time` 4 düğümde `True` | geçti (26 Aralık) |
| `navigation.launch.py`: Nav2 düğümleri `active`, AMCL başlangıçta (−4.8, 0) | geçti |
| Yeni engel (0.5, −0.35) dünyadayken `navigate_goals.py` B → D → C | üçü de `SUCCEEDED`, recovery yok |
| `use_sim_time` (AMCL, map_server, controller, planner, bt_navigator, smoother, velocity_smoother, collision_monitor, behavior_server, iki costmap, robot_state_publisher, RViz) | hepsi `True` |
| Navigasyon modunda TF ağacı (`map → odom` AMCL'den) | [`rqt_tf_tree_navigation_amcl_2026-12-27.png`](../evidence/final/tf_tree/rqt_tf_tree_navigation_amcl_2026-12-27.png) |
| Rotanın engelden saptığı (RViz görüntüsü) ve yanlış başlangıç testi | demo videosunun kaydında (27 Aralık) tekrarlandı: üç hedef `SUCCEEDED`, yanlış konum (≈ 1 m, 0.5 rad) gerçek konuma yakınsadı. Kareler: `evidence/final/localization/video_*.png`, `evidence/final/navigation/video_*.png`; Tuana'nın test kayıtları aynı klasörlerde |
