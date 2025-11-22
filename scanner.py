#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from sensor_msgs.msg import LaserScan
from rclpy.qos import qos_profile_sensor_data
import math
import random


class Scanner(Node):

    def __init__(self):
        super().__init__('scanner')
        self.subscription = self.create_subscription(
            LaserScan,
            '/scan',
            self.listener_callback,
            qos_profile_sensor_data)
        self.direction_publisher = self.create_publisher(String, '/best_direction', 10)
        
        # Thresholds
        self.front_threshold = 0.5
        
        self.get_logger().info("Smart Scanner Starting...")
        self.get_logger().info("Checking all 4 directions: Front[0], Left[90], Back[180], Right[270]")
        self.subscription

    def log_message(self, msg):
        self.get_logger().info(str(msg))
    

    def listener_callback(self, msg):
        n = len(msg.ranges)
        if n == 0:
            return

        front_idx = 0
        left_idx = 90
        right_idx = 270
        
        #Direction Values
        front_dist = msg.ranges[front_idx]
        left_dist = msg.ranges[left_idx]
        right_dist = msg.ranges[right_idx]

        out_msg = String()
        
        if front_dist > self.front_threshold:
            out_msg.data = "forward"
        else:
            # Compare left and right
            if left_dist > right_dist:
                out_msg.data = "left"
            elif right_dist > left_dist:
                out_msg.data = "right"
            else:
                # Equal or both blocked
                ran = random.randint(1,2)
                if ran == 1:
                    out_msg.data = "left"
                else:
                    out_msg.data = "right"
        
        self.direction_publisher.publish(out_msg)
        self.log_message(f"F:{front_dist:.2f} L:{left_dist:.2f} R:{right_dist:.2f} → {out_msg.data}")


def main(args=None):
    rclpy.init(args=args)
    scanner = Scanner()
    rclpy.spin(scanner)
    scanner.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()