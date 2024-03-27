cmake_minimum_required(VERSION 2.8.3)
project(robotiq_control)

find_package(catkin REQUIRED COMPONENTS roscpp sensor_msgs hardware_interface)

catkin_python_setup()

catkin_package()

include_directories(
        # include
        ${catkin_INCLUDE_DIRS}
)

add_executable(hande_interface src/hande_interface.cpp)
target_link_libraries(hande_interface ${catkin_LIBRARIES})
