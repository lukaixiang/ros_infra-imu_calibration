cmake_minimum_required(VERSION 3.0.2)
project(infrared_publisher)

find_package(catkin REQUIRED COMPONENTS
  roscpp
  sensor_msgs
  cv_bridge
  image_transport
)
find_package(OpenCV REQUIRED)

catkin_package()

include_directories(${catkin_INCLUDE_DIRS} ${OpenCV_INCLUDE_DIRS})

add_executable(infrared_publisher src/infra_pub.cpp)

target_link_libraries(infrared_publisher
  ${catkin_LIBRARIES}
  ${OpenCV_LIBRARIES}
)

