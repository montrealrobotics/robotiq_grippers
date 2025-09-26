cmake_minimum_required(VERSION 3.5)
project(robotiq_msgs)

find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)
find_package(action_msgs REQUIRED)
find_package(control_msgs REQUIRED)

set(msg_files
  "msg/CModelCommand.msg"
  "msg/CModelStatus.msg"
)

set(action_files
  "action/CModelCommand.action"
)

rosidl_generate_interfaces(${PROJECT_NAME}
  ${msg_files}
  ${action_files}
  DEPENDENCIES action_msgs control_msgs
)

ament_export_dependencies(rosidl_default_runtime)

ament_package()


