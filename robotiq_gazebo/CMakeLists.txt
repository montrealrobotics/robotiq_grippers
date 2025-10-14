cmake_minimum_required(VERSION 3.8)
project(robotiq_gazebo)

# Default to C99
if(NOT CMAKE_C_STANDARD)
  set(CMAKE_C_STANDARD 99)
endif()

# Default to C++17
if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 17)
endif()

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# Find dependencies
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(ros_gz_sim REQUIRED)
find_package(ros_gz_bridge REQUIRED)
find_package(control_toolbox REQUIRED)
find_package(Boost REQUIRED COMPONENTS thread)
find_package(controller_manager REQUIRED)
find_package(controller_manager_msgs REQUIRED)
find_package(ros2_control REQUIRED)
find_package(gazebo_ros REQUIRED)

find_package(gz_ros2_control REQUIRED)

include_directories(
  include
  ${ament_INCLUDE_DIRS}
  ${GAZEBO_INCLUDE_DIRS}
)

link_directories(${GAZEBO_LIBRARY_DIRS})
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} ${GAZEBO_CXX_FLAGS}")

install(DIRECTORY launch/
  DESTINATION share/${PROJECT_NAME}/launch/
)
install(DIRECTORY config/
  DESTINATION share/${PROJECT_NAME}/config/
)
if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()