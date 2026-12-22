import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
import math


class TurtleCircleNode(Node):
    def __init__(self):
        super().__init__('turtle_circle_node')
        self.flag=True
        # Создаем паблишер для отправки команд скорости в топик /turtle1/cmd_vel
        self.publisher_ = self.create_publisher(Twist, '/cmd_vel', 10)
        
        # Таймер срабатывает каждые 0.1 секунды (10 Гц)
        timer_period = 0.1
        self.timer = self.create_timer(timer_period, self.timer_callback)

        self.odom_subscriber = self.create_subscription(
            Odometry,
            '/odom',
            self.odom_callback,
            10
        )
        self.current_odom = None

    def flag_detecter(self):
        return self.flag

    def set_target(self, x, y):
        self.x_target=x
        self.y_target=y
        
    def odom_callback(self, msg: Odometry):
        self.current_odom = msg
        

    def timer_callback(self):
        if self.current_odom == None:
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
        error=a-yaw
        if error>math.pi:
            error-=math.pi*2

        if error<-math.pi:
            error+=math.pi*2

        if abs(error)<0.1:

            msg.angular.z = 0.0
            msg.linear.x = v
            if v < 0.2:
                self.flag = False
            else:
                self.flag = True
        else:
            msg.angular.z = error
        
        self.get_logger().info(f"{a}, {yaw}, {v}")
        # print(a, yaw, v)
        self.publisher_.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    turtle_circle_node = TurtleCircleNode()
    
    try:
   

        while rclpy.ok():
            # Парсим координаты
            coords = input().split()

            
            x = float(coords[0])
            y = float(coords[1])
            

            # Устанавливаем цель в ноду
            turtle_circle_node.set_target(x, y)
            turtle_circle_node.get_logger().info(
                f'Идём к точке (x={x:.2f}, y={y:.2f})...'
            )


            # Пока не достигли цели и не объявили недостижимой — «крутим» ноду
            while rclpy.ok() and turtle_circle_node.flag_detecter():
                rclpy.spin_once(turtle_circle_node, timeout_sec=0.1)

            # Выводим результат
            if not turtle_circle_node.flag_detecter():
                print("Цель достигнута!")
                turtle_circle_node.flag=True

            else:
                # Если вышли из цикла из-за rclpy.ok() == False
                print("ROS остановлен извне.")
                break

    except KeyboardInterrupt:
        pass
    finally:
        turtle_circle_node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()