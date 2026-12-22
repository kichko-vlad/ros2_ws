import rclpy
from rclpy.node import Node
from turtlesim.msg import Pose
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Quaternion
import math

class PoseToOdom(Node):
    def __init__(self):
        super().__init__('pose_to_odom')
        self.sub = self.create_subscription(Pose, '/turtle1/pose', self.cb, 10)
        self.pub = self.create_publisher(Odometry, '/odom', 10)

    def cb(self, msg: Pose):
        odom = Odometry()
        odom.header.stamp = self.get_clock().now().to_msg()
        odom.header.frame_id = 'odom'
        odom.child_frame_id = 'base_link'

        odom.pose.pose.position.x = msg.x
        odom.pose.pose.position.y = msg.y
        odom.pose.pose.position.z = 0.0

        odom.pose.pose.orientation = Quaternion(
            x=0.0, y=0.0,
            z=math.sin(msg.theta / 2.0),
            w=math.cos(msg.theta / 2.0)
        )

        odom.twist.twist.linear.x = msg.linear_velocity
        odom.twist.twist.angular.z = msg.angular_velocity

        self.pub.publish(odom)

def main():
    rclpy.init()
    rclpy.spin(PoseToOdom())
    rclpy.shutdown()