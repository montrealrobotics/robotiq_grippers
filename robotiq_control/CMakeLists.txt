cmake_minimum_required(VERSION 3.5)
project(robotiq_control)

find_package(ament_cmake REQUIRED)
find_package(rclpy REQUIRED)

install(DIRECTORY launch
    DESTINATION share/${PROJECT_NAME}
)

ament_python_install_package(${PROJECT_NAME})

install(PROGRAMS
  robotiq_control/robotic_urcap_ctrl_py3.py
  DESTINATION lib/${PROJECT_NAME}
)


ament_package()
