# main code for operating the funtion of the robot
#for other function, its dependent on ROS exisiting code files
import rospy
from std_msgs.msg import String
from jupiterobot2_msgs.msg import YoloMsg
import subprocess


class VoiceObjectChecker:
    def __init__(self):
        rospy.init_node("voice_object_checker")

        self.system_state = "REST"

        self.target_object = None
        self.object_reached = False

        self.FAR_THRESHOLD = rospy.get_param("~far_threshold", 30000)
        self.NEAR_THRESHOLD = rospy.get_param("~near_threshold", 90000)

        self.MIN_CONF = rospy.get_param("~min_conf", 0.40)

        self.IMG_WIDTH = rospy.get_param("~img_width", 640)
        self.CENTER_TOL = rospy.get_param("~center_tol", 60)

        self.last_guidance = None
        self.last_spoken = None

        rospy.Subscriber("/recognizer/output", String, self.speech_callback)
        rospy.Subscriber("/yolo/object_info", YoloMsg, self.yolo_callback)

        rospy.loginfo("Voice Object Checker started")
        rospy.loginfo("Say 'search' to activate, 'stop' to cancel, 'rest' to sleep")
        self.speak("System ready")
        rospy.spin()

    #Espeak test to speech
    def speak(self, text):
        if text == self.last_spoken:
            return
        try:
            subprocess.Popen(["espeak", text])
            self.last_spoken = text
        except:
            pass

    def speech_callback(self, msg):
        if not msg.data:
            return

        word = msg.data.lower().strip().split()[-1]

        #Put the program in idle by by command (REST)
        if word == "rest":
            if self.system_state != "REST":
                rospy.loginfo("System in REST mode")
                self.speak("Rest mode")
            self.system_state = "REST"
            self.target_object = None
            self.object_reached = False
            self.last_guidance = None
            return

        #Searching
        if word == "search":
            if self.system_state == "REST":
                rospy.loginfo("Search mode activated")
                self.speak("Search mode activated")
                self.system_state = "READY"
            return

        #REST Mode
        if self.system_state == "REST":
            return

        #Stopping the search
        if word == "stop":
            if self.system_state == "SEARCH":
                rospy.loginfo("Search stopped")
                self.speak("Search stopped")
            self.system_state = "READY"
            self.target_object = None
            self.object_reached = False
            self.last_guidance = None
            return

        #Starting the session with commands (SEARCH)
        if self.system_state == "READY":
            self.target_object = word
            self.system_state = "SEARCH"
            self.object_reached = False
            self.last_guidance = None
            rospy.loginfo(f"Looking for object: {self.target_object}")
            self.speak(f"Finding {self.target_object}")

    def yolo_callback(self, msg):
        if self.system_state != "SEARCH":
            return
        if self.target_object is None or self.object_reached:
            return

        for obj in msg.yolo_object:
            if obj.conf < self.MIN_CONF:
                continue
            if obj.name.lower() != self.target_object:
                continue

            #calculating distance with area
            width = obj.xmax - obj.xmin
            height = obj.ymax - obj.ymin
            area = width * height

            if area < self.FAR_THRESHOLD:
                distance = "Move closer"
            elif area < self.NEAR_THRESHOLD:
                distance = "You are close"
            else:
                distance = "Stop. Object is here"

            #To Give Direction when person moves toward object
            obj_center_x = (obj.xmin + obj.xmax) / 2.0
            img_center_x = self.IMG_WIDTH / 2.0
            error = obj_center_x - img_center_x

            if error < -self.CENTER_TOL:
                direction = "Turn left"
            elif error > self.CENTER_TOL:
                direction = "Turn right"
            else:
                direction = "Walk straight"

            combined = f"{direction} {distance}"

            if combined != self.last_guidance:
                rospy.loginfo(
                    f"[{self.target_object}] area={area:.0f} err={error:.0f}"
                )
                rospy.loginfo(f"Guidance: {combined}")
                self.speak(combined)
                self.last_guidance = combined

            # Complete once reached
            if distance.startswith("Stop"):
                rospy.loginfo("OBJECT REACHED")
                self.object_reached = True

            break


if __name__ == "__main__":
    try:
        VoiceObjectChecker()
    except rospy.ROSInterruptException:
        pass
