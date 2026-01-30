import rclpy
from rclpy.node import Node
import math
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import TwistStamped
from enum import Enum

class State(Enum):
    Free = 0
    Warning = 1
    Danger = 2

class SafetyMonitor(Node):
    def __init__(self):
        super().__init__('safety_monitor_node')

        self.declare_parameter("danger_distance", 0.5)
        self.danger_distance = self.get_parameter("danger_distance").value

        self.state = State.Free

        self.sub = self.create_subscription(LaserScan, "/scan", self.scan_callback, 10)

        self.pub = self.create_publisher(TwistStamped, '/diff_drive_controller/cmd_vel', 10)
        
        self.get_logger().info(f'SafetyMonitor initialized with danger distance = {self.danger_distance} m')

    def scan_callback(self, msg):
        valid_ranges = [x for x in msg.ranges if not math.isinf(x) and not math.isnan(x)]

        if not valid_ranges:
            return

        min_dist = min(valid_ranges)

        if min_dist <= self.danger_distance:
            self.get_logger().warn(f'Collision imminent! {min_dist:.2f}m')
            self.state = State.Danger

            self.stop_robot()
        else:
            self.state = State.Free

    def stop_robot(self):
        msg = TwistStamped()
        msg.header.stamp = self.get_clock().now().to_msg()

        msg.header.frame_id = 'base_link'

        msg.twist.linear.x = 0.0
        msg.twist.angular.z = 0.0

        self.pub.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = SafetyMonitor()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()