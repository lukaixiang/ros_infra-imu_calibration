#!/usr/bin/env python3
import rosbag
import cv2
import rospy
from sensor_msgs.msg import Image
from cv_bridge import CvBridge

# === 输入输出路径 ===
input_bag = '/home/lukaixiang/kalibr_workspace/data/ir_imu_data.bag'
output_bag = '/home/lukaixiang/kalibr_workspace/data/output.bag'
input_topic = '/infra1/image_raw'
output_topic = '/cam0/image_raw'
# === 新增：IMU 话题重命名（输入 -> 输出） ===
imu_in_topic  = '/byh_uav/ICM42688'   
imu_out_topic = '/imu0'              
bridge = CvBridge()

# === 图像增强 + 反色（保留细节，不模糊） ===
def enhance_and_invert(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # 对比度增强 (CLAHE)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    gray = clahe.apply(gray)

    #Gamma 调整（轻微）
    gray = cv2.convertScaleAbs(gray, alpha=1.3, beta=0)

    # 保留边缘，不做模糊
    gray = cv2.normalize(gray, None, 0, 255, cv2.NORM_MINMAX)

    # 红外反色
    gray = cv2.bitwise_not(gray)

    return gray


# === 主程序 ===
def main():
    print(f"📦 打开输入 Bag: {input_bag}")
    inbag = rosbag.Bag(input_bag, 'r')
    outbag = rosbag.Bag(output_bag, 'w')

    frame_count = 0
    for topic, msg, t in inbag.read_messages():
        if topic == input_topic:
            frame_count += 1
            try:
                cv_image = bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")
                enhanced = enhance_and_invert(cv_image)
                new_msg = bridge.cv2_to_imgmsg(enhanced, encoding="mono8")
                new_msg.header = msg.header
                new_msg.header.frame_id = "cam0"  
                outbag.write(output_topic, new_msg, t)
                if frame_count % 10 == 0:
                    print(f"✅ 已处理 {frame_count} 帧")
            except Exception as e:
                print(f"⚠️ 第 {frame_count} 帧处理出错: {e}")
                        # === 新增：IMU 话题改名写出到 /imu0 ===
        elif topic == imu_in_topic:
            outbag.write(imu_out_topic, msg, t)
        else:
            # 保留非图像（如 IMU）数据
            outbag.write(topic, msg, t)

    inbag.close()
    outbag.close()
    print(f"\n🎉 完成增强处理，共 {frame_count} 帧")
    print(f"📦 输出文件: {output_bag}")

if __name__ == '__main__':
    main()

