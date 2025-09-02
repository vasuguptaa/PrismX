import streamlit as st
import boto3
import cv2
import numpy as np
import time
from datetime import datetime

# AWS setup
ec2 = boto3.resource('ec2', region_name='us-east-1')

def launch_ec2_instance():
    """Launches an EC2 instance without a key pair."""
    instance = ec2.create_instances(
        ImageId='ami-0c02fb55956c7d316',  # Example Amazon Linux 2 AMI (change if needed)
        MinCount=1,
        MaxCount=1,
        InstanceType='t2.micro'
    )
    return instance[0].id

def detect_hand_gesture(frame):
    """Simple skin-color based hand detection. Returns 'open' or 'closed'."""
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    lower_skin = np.array([0, 20, 70], dtype=np.uint8)
    upper_skin = np.array([20, 255, 255], dtype=np.uint8)

    mask = cv2.inRange(hsv, lower_skin, upper_skin)
    mask = cv2.GaussianBlur(mask, (5, 5), 0)

    contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

    if contours and len(contours) > 0:
        cnt = max(contours, key=lambda x: cv2.contourArea(x))
        hull = cv2.convexHull(cnt, returnPoints=False)

        if hull is not None and len(hull) > 3:
            defects = cv2.convexityDefects(cnt, hull)
            if defects is not None:
                finger_count = 0
                for i in range(defects.shape[0]):
                    s, e, f, d = defects[i, 0]
                    if d > 10000:
                        finger_count += 1
                if finger_count >= 4:
                    return "open"
    return "closed"

def gesture_ec2_launcher():
    st.title("Hand Gesture Controlled EC2 Launcher 🚀")
    st.write("Show an **open palm** to launch an EC2 instance (no key pair).")

    run_cam = st.checkbox("Start Camera")
    placeholder = st.empty()

    if run_cam:
        cap = cv2.VideoCapture(0)
        last_launch_time = None

        while run_cam:
            ret, frame = cap.read()
            if not ret:
                break

            frame = cv2.flip(frame, 1)
            gesture = detect_hand_gesture(frame)

            if gesture == "open":
                if last_launch_time is None or (time.time() - last_launch_time) > 10:
                    st.write(f"🖐 Open palm detected at {datetime.now()} — Launching EC2 instance...")
                    try:
                        instance_id = launch_ec2_instance()
                        st.success(f"EC2 instance launched: {instance_id}")
                    except Exception as e:
                        st.error(f"Error launching EC2: {e}")
                    last_launch_time = time.time()

            # Show camera feed in Streamlit
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            placeholder.image(frame_rgb, channels="RGB")

        cap.release()

if __name__ == "__main__":
    gesture_ec2_launcher()
