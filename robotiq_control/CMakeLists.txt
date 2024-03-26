cmake_minimum_required(VERSION 2.8.3)
project(robotiq_control)

find_package(catkin REQUIRED COMPONENTS roscpp rospy sensor_msgs hardware_interface)

catkin_python_setup()

catkin_package()

add_executable(HandeInterface src/HandeInterface.cpp)
target_link_libraries(HandeInterface ${catkin_LIBRARIES})
add_dependencies(HandeInterface roscpp hardware_interface)
