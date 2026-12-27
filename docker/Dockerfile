# ROS 2 Lyrical + Gazebo Jetty gelistirme ortami
# Temel imaj Ubuntu 26.04 (resolute) uzerinde ROS 2 Lyrical desktop-full icerir.
FROM osrf/ros:lyrical-desktop-full

ARG USERNAME=robotics
ARG UID=1000
ARG GID=1000

# Projede gerekli ek ROS paketleri ve yardimci araclar
RUN apt-get update && apt-get install -y --no-install-recommends \
      ros-lyrical-ros-gz \
      ros-lyrical-joint-state-publisher-gui \
      ros-lyrical-gz-ros2-control \
      ros-lyrical-ros2-control \
      ros-lyrical-ros2-controllers \
      python3-pip \
      nano \
      less \
      git \
      mesa-utils \
    && rm -rf /var/lib/apt/lists/*

# Host kullanicisiyla ayni UID/GID -> olusan dosyalarin sahipligi host'ta dogru kalir
RUN (getent group $GID || groupadd -g $GID $USERNAME) \
 && (getent passwd $UID || useradd -m -u $UID -g $GID -s /bin/bash $USERNAME) \
 && usermod -aG sudo $(getent passwd $UID | cut -d: -f1) \
 && echo "$(getent passwd $UID | cut -d: -f1) ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/robotics

# ROS ortamini HER kabukta yukle.
# profile.d -> login shell (docker exec bash -lc) icin
# bashrc     -> interaktif kabuk icin
RUN printf '%s\n' \
      'source /opt/ros/lyrical/setup.bash' \
      '[ -f /ws/install/setup.bash ] && source /ws/install/setup.bash' \
      > /etc/profile.d/10-ros.sh \
 && chmod 644 /etc/profile.d/10-ros.sh \
 && cat /etc/profile.d/10-ros.sh >> /etc/bash.bashrc

# Final projesi: haritalama (SLAM Toolbox), konum bulma ve navigasyon (Nav2), TF agaci goruntusu.
# Ayri katman: ustteki katmanlar onbellekten gelir, yalnizca bu paketler indirilir.
# Once upgrade: yeni SLAM Toolbox/Nav2 paketleri, temel imajdaki eski ROS cekirdek
# kutuphaneleriyle calismiyor (undefined symbol has_buffer_fields_...).
RUN apt-get update && apt-get upgrade -y \
    && apt-get install -y --no-install-recommends \
      ros-lyrical-navigation2 \
      ros-lyrical-nav2-bringup \
      ros-lyrical-slam-toolbox \
      ros-lyrical-rqt-tf-tree \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

USER $UID:$GID
WORKDIR /ws

CMD ["/bin/bash"]
