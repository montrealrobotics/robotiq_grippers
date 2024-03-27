//
// Created by ur5 on 26/03/24.
//
#include "ros/ros.h"
#include <hardware_interface/joint_command_interface.h>
#include <hardware_interface/joint_state_interface.h>
#include <hardware_interface/robot_hw.h>

class HandeInterface : public hardware_interface::RobotHW
{
public:
    HandeInterface()
    {
        // connect and register the joint state interface
        hardware_interface::JointStateHandle state_handle_a("A", &pos[0], &vel[0], &eff[0]);
        jnt_state_interface.registerHandle(state_handle_a);

        hardware_interface::JointStateHandle state_handle_b("B", &pos[1], &vel[1], &eff[1]);
        jnt_state_interface.registerHandle(state_handle_b);

        registerInterface(&jnt_state_interface);

        // connect and register the joint position interface
        hardware_interface::JointHandle pos_handle_a(jnt_state_interface.getHandle("A"), &cmd[0]);
        jnt_pos_interface.registerHandle(pos_handle_a);

        hardware_interface::JointHandle pos_handle_b(jnt_state_interface.getHandle("B"), &cmd[1]);
        jnt_pos_interface.registerHandle(pos_handle_b);

        registerInterface(&jnt_pos_interface);
        ROS_INFO("Hande Interface Registered");
    }

private:
    hardware_interface::JointStateInterface jnt_state_interface;
    hardware_interface::PositionJointInterface jnt_pos_interface;
    double cmd[2];
    double pos[2];
    double vel[2];
    double eff[2];
};

int main()
{
    HandeInterface interface = HandeInterface();
//    controller_manager::ControllerManager cm(&robot);

    while (true)
    {
        ROS_INFO("YAHOO");
//        robot.read();
//        cm.update(robot.get_time(), robot.get_period());
//        robot.write();
        sleep(1.);
    }

    return 0;
}
