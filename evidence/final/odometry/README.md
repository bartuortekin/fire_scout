# Odometri doğrulaması (final temel altyapı)

**Tarih:** 25 Aralık 2026 · **Ortam:** Ubuntu 26.04 native (dual boot), ROS 2 Lyrical, Gazebo Jetty (gz-sim 10.7), `sim.launch.py sim_mode:=native`, NVIDIA GTX 1650

## Ne yapıldı
Robot `/cmd_vel` ile sürüldü (`odom_check.sh`). Her hareketten sonra Gazebo'nun gerçek model pozu (`gz model -m firescout_fs01 -p`) ile `/odom` karşılaştırıldı. Odometri, robotun doğduğu noktadan (−4.8, 0, 0) başlar; karşılaştırmada odometri x değerine −4.8 eklendi.

## Beklenen
Teleop sürüşünde odometri pozunun Gazebo pozuyla makul ölçüde uyuşması; frame adları `odom` / `base_link`.

## Gözlenen

### 1) Kalibrasyondan önce (DiffDrive `wheel_separation` = 0.31 m, gerçek geometri)
| Hareket | Gazebo'daki dönüş | Odometrideki dönüş | Oran |
|---|---|---|---|
| Yerinde dönüş 0.5 rad/s | 2.557 rad | 2.283 rad | 1.12 |
| Yerinde dönüş 0.3 rad/s | 2.034 rad | 1.808 rad | 1.125 |

Düz sürüş doğruydu (1.016 m'ye karşı 1.018 m), ama robot dönüşlerde odometrinin gösterdiğinden ~%12.5 fazla dönüyordu: tek dönüşte ~16° yön hatası. Yön hatası SLAM'da haritayı, AMCL'de konum tahminini bozar.

**Sebep (değerlendirme):** 0.31 / 0.275 = 1.127. Tekerler 0.035 m genişliğinde; fizik motoru teması tekerlerin iç kenarına yakın hesaplıyorsa etkin aralık 0.31 − 0.035 = 0.275 m olur. Ölçülen oran bununla örtüşüyor.

**Düzeltme:** `firescout_fs01/urdf/firescout.urdf.xacro` içinde yalnızca DiffDrive eklentisinin `wheel_separation` değeri 0.275 m yapıldı (`diff_drive_wheel_sep` özelliği). Teker konumları ve görsel model 0.31 m olarak kaldı.

### 2) Kalibrasyondan sonra (`odom_check_2026-12-25.txt`)
| Hareket | Gazebo (x, y, yaw) | Odometri → dünya (x, y, yaw) | Hata |
|---|---|---|---|
| Başlangıç | −4.800, 0.000, 0.000 | −4.800, 0.000, 0.000 | 0 |
| 0.2 m/s × 5 s ileri | −3.780, 0.000, 0.000 | −3.777, 0.000, 0.000 | 3 mm |
| Yerinde sola dönüş | −3.722, −0.009, 2.822 | −3.777, 0.000, 2.832 | 0.6° (konumda 5.5 cm*) |
| Yerinde sağa dönüş | −3.779, −0.007, 0.256 | −3.777, 0.000, 0.259 | 0.1° |
| Kavis (0.2 m/s, 0.2 rad/s × 5 s) | −3.054, 0.649, 1.278 | −3.074, 0.683, 1.283 | ≈4 cm, 0.3° |

\* Teker aksı `base_link` orijininin 0.03 m önünde. Yerinde dönüşte `base_link` orijini aks merkezi etrafında 3 cm yarıçaplı bir yay çizer; DiffDrive odometrisi aks merkezini sabit kabul ettiği için bu birkaç cm'lik fark beklenir ve dönüş geri alınınca kapanır (sağa dönüş satırı).

## Sonuç
Kalibrasyondan sonra odometri, Gazebo pozuyla birkaç cm ve 1°'nin altında uyuşuyor. Kalan küçük kaymayı SLAM Toolbox ve AMCL tarama eşleştirmesi düzeltir.

## Sınırlamalar
- Ölçüm yalnızca bu kısa rotada, native modda yapıldı; VM modunda tekrarlanmadı.
- Düz zemin; çarpışma olan sürüşlerde (teker kayması) odometri doğal olarak sapar. Bu test sırasında yanlışlıkla yapılan, duvara takılmalı bir sürüşte büyük sapma görüldü; o ölçüm kanıt olarak kullanılmadı.
