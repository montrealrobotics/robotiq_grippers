#!/usr/bin/env python3
import socket
import threading
import json
import time
from enum import Enum

import rclpy
from rclpy.node import Node
from robotiq_msgs.msg import CModelStatus, CModelCommand
from std_msgs.msg import Int16


class RobotiqGripper:
    """Communicates with the gripper directly via TCP socket."""

    ACT = 'ACT'
    GTO = 'GTO'
    ATR = 'ATR'
    ADR = 'ADR'
    FOR = 'FOR'
    SPE = 'SPE'
    POS = 'POS'
    SID = 'SID'
    STA = 'STA'
    PRE = 'PRE'
    OBJ = 'OBJ'
    FLT = 'FLT'

    ENCODING = 'UTF-8'

    class GripperStatus(Enum):
        RESET = 0
        ACTIVATING = 1
        ACTIVE = 3

    class ObjectStatus(Enum):
        MOVING = 0
        STOPPED_OUTER_OBJECT = 1
        STOPPED_INNER_OBJECT = 2
        AT_DEST = 3

    def __init__(self, robot_ip, logger, gripper_sid=None):
        self.robot_ip = robot_ip
        self._sid_from_input = gripper_sid
        self.sid_used = None
        self._sid_from_get = None
        self._robotiq_urcap_port = 63352
        self.socket = None
        self.command_lock = threading.Lock()
        self._min_position = 0
        self._max_position = 255
        self._min_speed = 0
        self._max_speed = 255
        self._min_force = 0
        self._max_force = 255
        self.logger = logger

    def connect(self, socket_timeout=2.0):
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.connect((self.robot_ip, self._robotiq_urcap_port))
        self.socket.settimeout(socket_timeout)

        self._sid_from_get = self._get_var(self.SID)
        self._check_sid()
        self.logger.warn(f"Setting SID to: {self.sid_used}")
        self._set_vars({self.SID: self.sid_used})

    def disconnect(self):
        if self.socket:
            self.socket.close()

    def _check_sid(self):
        self.logger.warn(f"SID from input: {self._sid_from_input}")
        self.logger.warn(f"SID from GET: {self._sid_from_get}")
        if self._sid_from_input is not None and self._sid_from_input != self._sid_from_get:
            raise ValueError("SID mismatch. Check Polyscope for gripper id.")
        self.sid_used = self._sid_from_get
        self.logger.warn(f"SID used: {self.sid_used}")

    def _get_var(self, variable):
        with self.command_lock:
            cmd = f"GET {variable}\n"
            self.socket.sendall(cmd.encode(self.ENCODING))
            data = self.socket.recv(1024)

        var_name, value_str = data.decode(self.ENCODING).split()
        if var_name != variable:
            raise ValueError(f"Unexpected response {data} does not match {variable}")

        if variable == self.SID:
            value = json.loads(value_str)
            if len(value) == 1:
                value = value.pop()
            else:
                raise ValueError(f"Unexpected number of SIDs: {len(value)} {value_str}")
        else:
            value = int(value_str)
        return value

    def _set_vars(self, var_dict):
        cmd = "SET" + "".join(f" {k} {v}" for k, v in var_dict.items()) + "\n"
        with self.command_lock:
            self.socket.sendall(cmd.encode(self.ENCODING))
            data = self.socket.recv(1024)
        return data == b'ack'

    def activate(self, auto_calibrate=True):
        self._set_vars({self.STA: 0})
        self._set_vars({self.ACT: 1})
        while not self.is_active():
            time.sleep(0.001)
        if auto_calibrate:
            self.auto_calibrate()

    def is_active(self):
        return self._get_var(self.STA) == self.GripperStatus.ACTIVE.value

    def move(self, position, speed, force):
        clip = lambda mn, v, mx: max(mn, min(v, mx))
        var_dict = {
            self.POS: clip(self._min_position, position, self._max_position),
            self.SPE: clip(self._min_speed, speed, self._max_speed),
            self.FOR: clip(self._min_force, force, self._max_force),
            self.GTO: 1
        }
        return self._set_vars(var_dict), var_dict[self.POS]

    def move_and_wait_for_pos(self, position, speed, force):
        ok, cmd_pos = self.move(position, speed, force)
        if not ok:
            raise RuntimeError("Failed to set move command.")
        while self._get_var(self.PRE) != cmd_pos:
            time.sleep(0.001)
        cur_obj = self._get_var(self.OBJ)
        while cur_obj == self.ObjectStatus.MOVING.value:
            cur_obj = self._get_var(self.OBJ)
        return self._get_var(self.POS), cur_obj

    def auto_calibrate(self):
        self.logger.warn("Auto-calibration started")
        pos, status = self.move_and_wait_for_pos(0, 1, 1)
        time.sleep(3)
        if status != self.ObjectStatus.AT_DEST.value:
            raise RuntimeError(f"Calibration failed opening: {status}")
        pos, status = self.move_and_wait_for_pos(255, 1, 1)
        if status != self.ObjectStatus.AT_DEST.value:
            raise RuntimeError(f"Calibration failed closing: {status}")
        self._max_position = pos
        pos, status = self.move_and_wait_for_pos(0, 1, 1)
        if status != self.ObjectStatus.AT_DEST.value:
            raise RuntimeError(f"Calibration failed re-opening: {status}")
        self._min_position = pos
        self.logger.warn(f"Calibrated range: {self._min_position} - {self._max_position}")

    def send_command(self, command):
        self.move(command.rPR, command.rSP, command.rFR)

    def get_status(self):
        msg = CModelStatus()
        msg.gACT = self._get_var(self.ACT)
        msg.gGTO = self._get_var(self.GTO)
        msg.gSTA = self._get_var(self.STA)
        msg.gOBJ = self._get_var(self.OBJ)
        msg.gFLT = self._get_var(self.FLT)
        msg.gPR = self._get_var(self.PRE)
        msg.gPO = self._get_var(self.POS)
        return msg


class RobotiqGripperNode(Node):
    def __init__(self):
        super().__init__('robotiq_2f_gripper')

        self.declare_parameter('robot_ip', '192.168.1.10')
        robot_ip = self.get_parameter('robot_ip').get_parameter_value().string_value
        self.get_logger().warn(f"Connecting to: {robot_ip}")

        self.gripper = RobotiqGripper(robot_ip=robot_ip, logger=self.get_logger())
        self.gripper.connect()
        self.gripper.activate()

        self.status_pub = self.create_publisher(CModelStatus, 'Robotiq2FGripperRobotInput', 10)
        self.gap_pub = self.create_publisher(Int16, 'robotiq_grip_gap', 10)

        self.create_subscription(CModelCommand, 'Robotiq2FGripperRobotOutput',
                                 self.gripper.send_command, 10)

        self.create_timer(0.05, self.publish_status)

    def publish_status(self):
        status = self.gripper.get_status()
        self.status_pub.publish(status)
        self.gap_pub.publish(Int16(data=status.gPO))


def main(args=None):
    rclpy.init(args=args)
    node = RobotiqGripperNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.gripper.disconnect()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
