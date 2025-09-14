#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
from rclpy.qos import qos_profile_sensor_data

class StereoPublisher(Node):
    def __init__(self):
        super().__init__('stereo_publisher')

        # ROS2 パブリッシャ
        self.left_pub = self.create_publisher(Image, '/stereo/left/image_raw', qos_profile_sensor_data)
        self.right_pub = self.create_publisher(Image, '/stereo/right/image_raw', qos_profile_sensor_data)
        self.bridge = CvBridge()

        # /dev/video0 を直接開く
        self.cap = cv2.VideoCapture("/dev/video0", cv2.CAP_V4L2)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 3840)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)

        if not self.cap.isOpened():
            self.get_logger().error("Failed to open camera")
        else:
            self.get_logger().info("Camera opened successfully")

        # タイマー 30Hz
        self.timer = self.create_timer(1.0 / 30.0, self.publish_frames)

    def publish_frames(self):
        ret, frame = self.cap.read()
        if not ret:
            self.get_logger().warn("Failed to capture frame")
            return

        # 左右分割
        mid = frame.shape[1] // 2
        frame_left = frame[:, :mid]
        frame_right = frame[:, mid:]

        # ROS2 メッセージに変換
        stamp = self.get_clock().now().to_msg()
        img_l = self.bridge.cv2_to_imgmsg(frame_left, encoding='bgr8')
        img_r = self.bridge.cv2_to_imgmsg(frame_right, encoding='bgr8')
        img_l.header.stamp = stamp
        img_r.header.stamp = stamp

        # Publish
        self.left_pub.publish(img_l)
        self.right_pub.publish(img_r)

def main():
    rclpy.init()
    node = StereoPublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.cap.release()
        node.destroy_node()
        rclpy.shutdown()

if __name__ == "__main__":
    main()
