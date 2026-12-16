#!/usr/bin/env python3
# coding=utf-8

import os
import rclpy
from rclpy.node import Node
import mujoco
import mujoco.viewer
from sensor_msgs.msg import JointState
from ament_index_python.packages import get_package_share_directory


class MujocoModel(Node):
    def __init__(self):
        super().__init__("mujoco_joint_controller")
        self.create_subscription(JointState, "/joint_states", self.joint_state_callback, 10)

        self.joint_targets = {}

        pkg_share_dir = get_package_share_directory('piper_description')
        model_path = os.path.abspath(
            os.path.join(pkg_share_dir, 'mujoco_model', 'piper_description.xml')
        )
        self.get_logger().info(f"Loading MuJoCo model: {model_path}")

        self.model = mujoco.MjModel.from_xml_path(model_path)
        self.data = mujoco.MjData(self.model)
        self.actuator_ids = {
            mujoco.mj_id2name(self.model, mujoco.mjtObj.mjOBJ_ACTUATOR, i): i
            for i in range(self.model.nu)
        }
        self.viewer = mujoco.viewer.launch_passive(self.model, self.data)
        self.substeps = 25
        self._received_first_msg = False

        self.timer = self.create_timer(0.01, self.control_loop)  # 100 Hz

    def joint_state_callback(self, msg):
        if not self._received_first_msg:
            self._received_first_msg = True
            self.get_logger().info(f"Receiving /joint_states: {list(msg.name)}")

        for i, name in enumerate(msg.name):
            if i < len(msg.position):
                self.joint_targets[name] = msg.position[i]

        if "joint7" in self.joint_targets:
            self.joint_targets["joint8"] = -self.joint_targets["joint7"]

    def control_loop(self):
        if not self.viewer.is_running():
            if rclpy.ok():
                rclpy.shutdown()
            return

        with self.viewer.lock():
            for joint, target_angle in self.joint_targets.items():
                actuator_id = self.actuator_ids.get(joint)
                if actuator_id is not None:
                    self.data.ctrl[actuator_id] = target_angle

            for _ in range(self.substeps):
                mujoco.mj_step(self.model, self.data)

        self.viewer.sync()

    def close(self):
        if self.viewer.is_running():
            self.viewer.close()


def main(args=None):
    rclpy.init(args=args)
    mujoco_node = MujocoModel()
    try:
        rclpy.spin(mujoco_node)
    except KeyboardInterrupt:
        pass
    finally:
        mujoco_node.close()
        mujoco_node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
