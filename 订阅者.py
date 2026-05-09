#!/usr/bin/env python3
import rospy
from std_msgs.msg import String

def get_msg(msg):
    print("receive message:", msg.data)

def run_listen():
    rospy.init_node("listen_node")
    rospy.Subscriber("chatter", String, get_msg)
    rospy.spin()

if __name__ == "__main__":
    run_listen()



