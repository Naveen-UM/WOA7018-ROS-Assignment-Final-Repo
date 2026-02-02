## Assistive Robot Operating Manual

## Step 1: Open a terminal

## Step 2: Launch the camera using the following command "roslaunch usb_cam usb_cam-test.launch"
![Open app screen](stepImages/Step1.png)

## Step 3: Open a new terminal and Launch the YOLO Oject Recognition using the following command "roslaunch jupiterobot2_vision_yolov5 object_detection.launch"
![Open app screen](stepImages/Step2.png)

## Step 4: Open a new terminal and Launch the Speech-to-Text recognition using the following command "roslaunch jupiterobot2_voice_ps voice_recognition.launch"
![Open app screen](stepImages/Step3.png)

## Step 5: Open a new terminal and Launch the Assistive robot's main program using the following command "rosrun assistive_vision voice_object_checker.py"
![Open app screen](stepImages/Step4.png)

## Step 6: Start the program by saying "SEARCH".
![Open app screen](stepImages/Step5.png)

## Step 7: Say the object name you want to find.

## Step 8: Say "STOP" if you want to stop searching and find a new Object

## Step 9: The program will give you directions towards the object and the program stops once it reaches the objects.

## Step 10: To put the program in idle mode, say "REST". Your program will reactivated if you say "SEARCH" again.