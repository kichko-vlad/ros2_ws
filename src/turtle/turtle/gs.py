from geometry_msgs.msg import Twist, PoseStamped
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
import math

class TurtleCircleNode(Node):
    def __init__(self):
        super().__init__('turtle_circle_node')
        self.flag = True
        self.x_target = None
        self.y_target = None

        self.publisher_ = self.create_publisher(Twist, '/cmd_vel', 10)
        
        # Таймер срабатывает каждые 0.1 секунды (10 Гц)
        timer_period = 0.1
        self.timer = self.create_timer(timer_period, self.timer_callback)

        self.goal_subscriber = self.create_subscription(
            PoseStamped, '/goal_pose', self.goal_callback, 10
        )
        
        self.odom_subscriber = self.create_subscription(
            Odometry,
            '/odom',
            self.odom_callback,
            10
        )
        self.current_odom = None
    
    def set_target(self, x, y, yaw1):
        self.x_target=x
        self.y_target=y
        self.yaw_target=yaw1
        print(self.x_target, self.y_target, self.yaw_target)
        
    def odom_callback(self, msg: Odometry):
        self.current_odom = msg

    def goal_callback(self, msg: PoseStamped):
        self.set_target(
            msg.pose.position.x,
            msg.pose.position.y,
            2 * math.atan2(msg.pose.orientation.z, msg.pose.orientation.w))
        self.flag = True
        self.get_logger().info(
            f'Новая цель: ({self.x_target:.2f}, {self.y_target:.2f})'
        )

    def timer_callback(self):
        if self.current_odom is None or self.x_target is None:
            return
        x = self.current_odom.pose.pose.position.x
        y = self.current_odom.pose.pose.position.y
        orient_z = self.current_odom.pose.pose.orientation.z
        orient_w = self.current_odom.pose.pose.orientation.w
        

        yaw = 2 * math.atan2(orient_z, orient_w)

        msg = Twist()
        v = math.sqrt((self.x_target - x)**2 + (self.y_target - y)**2)
        a = math.atan2((self.y_target - y), (self.x_target - x))
        msg.linear.x = 0.0
        angular_error=a-yaw
        ew=self.yaw_target-yaw
        self.flag = True

        if angular_error>math.pi:
            angular_error-=math.pi*2

        if angular_error<-math.pi:
            angular_error+=math.pi*2

        if ew>math.pi:
            ew-=math.pi*2

        if ew<-math.pi:
            ew+=math.pi*2



        if abs(angular_error)<0.1:
            msg.angular.z = angular_error
            msg.linear.x = v
        elif abs(v)<0.2:
            msg.angular.z = ew
        else:
            msg.angular.z = angular_error



        if abs(v) < 0.2 and abs(ew)<0.1:
            self.flag = False
            self.get_logger().info('Цель достигнута')
            msg.angular.z = 0.0
            msg.linear.x = 0.0

        self.get_logger().info(f"{a}, {v}, {ew}, {angular_error}, {yaw}, {v}")
        # print(a, yaw, v)
        self.publisher_.publish(msg)
        


def main(args=None):
    rclpy.init(args=args)
    node = TurtleCircleNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()