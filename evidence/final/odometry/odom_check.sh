#!/usr/bin/env bash
# Run right after sim.launch.py (default spawn -4.8, 0, 0); the route stays inside the corridor.
# Compare DiffDrive /odom with Gazebo ground-truth pose after simple drive commands.
source /opt/ros/lyrical/setup.bash
S=$(mktemp -d)
gzpose() { gz model -m firescout_fs01 -p 2>/dev/null | grep -A2 -i pose | tr -d '[]' | awk 'NR==2{x=$1;y=$2} NR==3{printf "%.4f %.4f %.4f", x, y, $3}'; }
odpose() { timeout 4 ros2 topic echo --once /odom --field pose.pose > $S/p.txt 2>/dev/null; python3 -c "
import math,re;t=open('$S/p.txt').read()
g=lambda k,s: float(re.findall(k+r': (\S+)',s)[0])
pos,ori=t.split('orientation')
z=g('z',ori);w=g('w',ori);print('%.4f %.4f %.4f'%(g('x',pos),g('y',pos),2*math.atan2(z,w)))"; }
drive() { timeout $3 ros2 topic pub -r 20 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: $1}, angular: {z: $2}}" >/dev/null 2>&1
          ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{}" >/dev/null 2>&1; sleep 1; }
report() { echo "$1 | gz(x y yaw)= $(gzpose) | odom(x y yaw)= $(odpose)"; }
report "start   "
drive 0.2 0.0 5;  report "forward "
drive 0.0 0.5 5;  report "turn+   "
drive 0.0 -0.5 5; report "turn-   "
drive 0.2 0.2 5;  report "arc     "
