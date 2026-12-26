# Sistem diyagramları (rapor: "System overview")

| Dosya | İçerik | Doğrulama |
|---|---|---|
| `system_mapping.png` (`.dot`) | `mapping.launch.py`: Gazebo, köprü, robot_state_publisher, SLAM Toolbox, RViz, teleop, map_saver | 26.12.2026'da mapping native çalışırken `ros2 node info` ve `ros2 topic info -v` ile doğrulandı |
| `system_navigation.png` (`.dot`) | `navigation.launch.py`: Gazebo, köprü, robot_state_publisher, map_server, AMCL, Nav2 (bt_navigator, planner NavFn, controller DWB, behavior, velocity_smoother, collision_monitor), RViz | `feature/final-navigation` dalındaki launch ve parametre dosyalarından ve kurulu `nav2_bringup` launch dosyalarından çizildi. **Çalışırken doğrulanmadı**; navigation main'e girince `ros2 node list` ile karşılaştırılmalı |

Okuma kılavuzu:
- **Kutular:** düğümler. Kesikli çerçeveli kutu ya Gazebo'dur ya da tek seferlik bir araçtır (`map_saver_cli`).
- **Ok etiketleri:** topic adları, köşeli parantez içinde mesaj tipleri.
- **Turuncu oklar:** hız komutunun yolu. Navigasyonda `controller_server → cmd_vel_nav → velocity_smoother → cmd_vel_smoothed → collision_monitor → /cmd_vel → ros_gz_bridge → DiffDrive`.
- **Yeşil kutu:** TF ağacında her dönüşümü hangi düğümün yayınladığı. Aynı dönüşümü iki düğüm yayınlamaz. `map → odom` mapping'de SLAM Toolbox'tan, navigasyonda AMCL'den gelir; ikisi hiçbir zaman birlikte çalışmaz.

Düzenlemek için `.dot` dosyasını değiştir ve yeniden üret:

```bash
dot -Tpng -Gdpi=130 system_navigation.dot -o system_navigation.png
```
