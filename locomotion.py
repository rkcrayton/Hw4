#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from rclpy.qos import QoSProfile
import time
import math


class Locomotion(Node):

    def __init__(self):
        super().__init__('locomotion')
        
        # Subscribers
        self.subscription = self.create_subscription(
            String,
            '/best_direction',
            self.listener_callback,
            10)
        self.odom_sub = self.create_subscription(
            Odometry,
            '/odom',
            self.odom_callback,
            10)
        
        # Publisher
        qos = QoSProfile(depth=10)
        self.pub = self.create_publisher(Twist, '/cmd_vel', 1)
        self.subscription
        
        # State tracking
        self.current_state = 'forward'
        self.turn_start_time = None
        self.committed_direction = None
        
        # Spin tracking
        self.last_spin_pos = None
        self.current_pos = None
        self.distance_since_spin = 0.0
        self.spin_interval = 3.3  # Spin every 3.3
        
        self.get_logger().info("Locomotion Starting...")

    def create_twist_msg(self, x, z):
        t = Twist()
        t.linear.x = x
        t.angular.z = z
        return t

    def log_message(self, msg):
        self.get_logger().info(str(msg))
    
    def odom_callback(self, msg):
        x = msg.pose.pose.position.x
        y = msg.pose.pose.position.y
        self.current_pos = (x, y)
        
        if self.last_spin_pos is None:
            self.last_spin_pos = self.current_pos
            return
        
        dx = x - self.last_spin_pos[0]
        dy = y - self.last_spin_pos[1]
        self.distance_since_spin = math.sqrt(dx**2 + dy**2)
    
    def do_spin(self):
        self.log_message("Doing 360")
        
        _twist = self.create_twist_msg(0.0, 0.8)
        spin_duration = 6.0
        start = time.time()
        
        while time.time() - start < spin_duration:
            self.pub.publish(_twist)
            time.sleep(0.1)
        
        # Stop
        _twist = self.create_twist_msg(0.0, 0.0)
        self.pub.publish(_twist)
        #time.sleep(0.2)

        self.last_spin_pos = self.current_pos
        self.distance_since_spin = 0.0
        self.log_message("Spin complete")
    
    def listener_callback(self, msg):
        best_direction = msg.data
        current_time = time.time()
        #Spin Check
        if self.distance_since_spin >= self.spin_interval:
            self.do_spin()
            return
        
        # State machine
        if self.current_state == 'forward':
            if best_direction == 'forward':
                _twist = self.create_twist_msg(0.15, 0.0)
                self.pub.publish(_twist)
                self.log_message("Forward path clear")
            
            elif best_direction == 'left':

                self.current_state = 'turning_left'
                self.committed_direction = 'left'
                self.turn_start_time = current_time
                _twist = self.create_twist_msg(0.0, 0.9)
                self.pub.publish(_twist)
                self.log_message("Obstacle turning LEFT ")
            
            elif best_direction == 'right':

                self.current_state = 'turning_right'
                self.committed_direction = 'right'
                self.turn_start_time = current_time
                _twist = self.create_twist_msg(0.0, -0.9)
                self.pub.publish(_twist)
                self.log_message("Obstacle turning RIGHT")
        
        elif self.current_state == 'turning_left':
            if best_direction == 'forward':
                #Commit to turn left
                elapsed = current_time - self.turn_start_time
                
                if elapsed < 2.8:

                    _twist = self.create_twist_msg(0.0, 0.9)
                    self.pub.publish(_twist)
                else:

                    self.current_state = 'forward'
                    self.committed_direction = None
                    _twist = self.create_twist_msg(0.15, 0.0)
                    self.pub.publish(_twist)
            else:

                _twist = self.create_twist_msg(0.0, 0.9)
                self.pub.publish(_twist)
        
        elif self.current_state == 'turning_right':

            if best_direction == 'forward':
                #Commit to turn right
                elapsed = current_time - self.turn_start_time
                
                if elapsed < 2.8:

                    _twist = self.create_twist_msg(0.0, -0.9)
                    self.pub.publish(_twist)
                else:

                    self.current_state = 'forward'
                    self.committed_direction = None
                    _twist = self.create_twist_msg(0.15, 0.0)
                    self.pub.publish(_twist)
            else:

                _twist = self.create_twist_msg(0.0, -0.9)
                self.pub.publish(_twist)


def main(args=None):
    rclpy.init(args=args)
    locomotion = Locomotion()
    rclpy.spin(locomotion)
    locomotion.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()