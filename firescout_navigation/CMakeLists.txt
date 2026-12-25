cmake_minimum_required(VERSION 3.8)
project(firescout_navigation)

find_package(ament_cmake REQUIRED)

# Team members add their launch/config/map/rviz files here; all are installed to share/.
install(
  DIRECTORY launch config maps worlds rviz scripts
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
