#include <ros/ros.h>
#include <image_transport/image_transport.h>
#include <cv_bridge/cv_bridge.h>
#include <sensor_msgs/image_encodings.h>
#include <opencv2/opencv.hpp>

int main(int argc, char** argv)
{
    ros::init(argc, argv, "infrared_publisher");
    ros::NodeHandle nh("~");

    std::string device = "/dev/video0";
    nh.getParam("device", device);

    // ✅ 使用 GStreamer 管道
    std::string pipeline =
        "v4l2src device=" + device + " ! "
        "video/x-raw, format=YUY2, width=640, height=512, framerate=25/1 ! "
        "videoconvert ! appsink";

    ROS_INFO_STREAM("Opening infrared camera via GStreamer: " << pipeline);

    cv::VideoCapture cap(pipeline, cv::CAP_GSTREAMER);
    if (!cap.isOpened()) {
        ROS_ERROR("❌ Failed to open camera via GStreamer. Check GStreamer plugins and permissions.");
        return -1;
    }

    image_transport::ImageTransport it(nh);
    image_transport::Publisher pub = it.advertise("/infra1/image_raw", 1);

    cv::Mat frame;
    cv_bridge::CvImage out_msg;
    ros::Rate loop_rate(25);

    while (ros::ok()) {
        cap >> frame;
        if (frame.empty()) {
            ROS_WARN("⚠️ Empty frame captured");
            continue;
        }

        out_msg.header.stamp = ros::Time::now();
        out_msg.encoding = sensor_msgs::image_encodings::BGR8;
        out_msg.image = frame;

        pub.publish(out_msg.toImageMsg());
        ros::spinOnce();
        loop_rate.sleep();
    }

    cap.release();
    return 0;
}
