import customtkinter as ctk
from PIL import Image, ImageTk
import cv2
import threading
import time
import sys
import json
import os

import call

# from face import face_changed

# ------------------------
# GUI Setup
# ------------------------

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("StudyShield AI")
app.geometry("1000x700")

camera_label = ctk.CTkLabel(app, text="")
camera_label.pack(pady=20)

status_label = ctk.CTkLabel(
    app,
    text="Status : OFF",
    font=("Arial",20)
)
status_label.pack()

# Status info labels
category_label = ctk.CTkLabel(app, text="🎓 Category : --", font=("Arial",14))
category_label.pack(pady=4)

mode_label = ctk.CTkLabel(app, text="🔓 Study Mode : --", font=("Arial",14))
mode_label.pack(pady=4)

confidence_label = ctk.CTkLabel(app, text="Confidence : --", font=("Arial",14))
confidence_label.pack(pady=4)

age_label = ctk.CTkLabel(app, text="Estimated Age : --", font=("Arial",14))
age_label.pack(pady=4)

time_label = ctk.CTkLabel(app, text="Last Update : --", font=("Arial",14))
time_label.pack(pady=4)

running = False
latest_display_frame = None
latest_photo_image = None
frame_lock = threading.Lock()
prediction_in_progress = False
prediction_interval = 10

# ------------------------
# Helper Functions
# ------------------------


def set_status_text(text: str):
    app.after(0, lambda: status_label.configure(text=text))


def process_prediction(frame):
    global prediction_in_progress

    try:
        prediction_in_progress = True
        set_status_text("Analyzing...")

        image_path = "frame.jpg"
        cv2.imwrite(image_path, frame)
        call.analyze_frame(image_path)

    except Exception as e:
        print("Prediction thread error:", e)
    finally:
        prediction_in_progress = False
        set_status_text("Running")


def update_camera_frame():
    global latest_display_frame, latest_photo_image

    with frame_lock:
        frame = latest_display_frame.copy() if latest_display_frame is not None else None

    if frame is not None:
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(rgb).resize((800,450))
        latest_photo_image = ImageTk.PhotoImage(img)
        camera_label.configure(image=latest_photo_image, text="")
        camera_label.image = latest_photo_image

    app.after(20, update_camera_frame)


# ------------------------
# Camera Thread
# ------------------------

def camera_loop():

    global running, latest_display_frame, prediction_in_progress

    cap = cv2.VideoCapture(0)
    # চাইলে ভিডিও ফাইল ব্যবহার করো
    # cap = cv2.VideoCapture(r"C:\Users\NightCipher\Pictures\Camera Roll\WIN_20260727_07_45_47_Pro.mp4")
    cap = cv2.VideoCapture("http://192.168.1.5:4747/video")

    if not cap.isOpened():
        set_status_text("Camera Failed")
        return

    best_frame = None
    best_score = 0
    last_call = time.time()

    while running:

        ret, frame = cap.read()

        if not ret:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        score = cv2.Laplacian(gray, cv2.CV_64F).var()

        if score > best_score:
            best_score = score
            best_frame = frame.copy()

        display = frame.copy()

        cv2.putText(
            display,
            f"Sharpness : {int(score)}",
            (10,30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0,255,0),
            2
        )

        with frame_lock:
            latest_display_frame = display.copy()

        # প্রতি ১০ সেকেন্ডে
        if time.time() - last_call >= prediction_interval and best_frame is not None and not prediction_in_progress:
            frame_for_prediction = best_frame.copy()
            best_frame = None
            best_score = 0
            last_call = time.time()
            threading.Thread(
                target=process_prediction,
                args=(frame_for_prediction,),
                daemon=True
            ).start()

    cap.release()



def update_status():

    if os.path.exists("status.json"):

        try:
            with open("status.json", "r", encoding="utf-8") as f:
                data = json.load(f)

            category = data.get("category", "Unknown")
            age = data.get("estimated_age", "--")
            confidence = data.get("confidence", 0)

            # 0.95 → 95%
            confidence = int(confidence * 100)

            status = data.get("status", "unknown")

            # Category
            if category == "Student":
                category_label.configure(
                    text="🎓 Category : Student",
                    text_color="green"
                )
            else:
                category_label.configure(
                    text="👨 Category : Adult",
                    text_color="orange"
                )

            # Block / Unblock
            if status.lower() == "block":
                mode_label.configure(
                    text="🔒 Study Mode : BLOCKED",
                    text_color="red"
                )
            else:
                mode_label.configure(
                    text="🔓 Study Mode : UNBLOCKED",
                    text_color="green"
                )

            confidence_label.configure(
                text=f"Confidence : {confidence}%"
            )

            age_label.configure(
                text=f"Estimated Age : {age}"
            )

            time_label.configure(
                text=f"Last Update : {time.strftime('%H:%M:%S')}"
            )

        except Exception as e:
            print(e)

    app.after(1000, update_status)

# ------------------------
# Buttons
# ------------------------

def start():

    global running

    if running:
        return

    running = True

    status_label.configure(text="Running")

    threading.Thread(
        target=camera_loop,
        daemon=True
    ).start()


def stop():

    global running

    running = False

    status_label.configure(text="Stopped")


button_frame = ctk.CTkFrame(app)
button_frame.pack(pady=20)

start_btn = ctk.CTkButton(
    button_frame,
    text="Start",
    width=150,
    command=start
)
start_btn.grid(row=0,column=0,padx=10)

stop_btn = ctk.CTkButton(
    button_frame,
    text="Stop",
    width=150,
    command=stop
)
stop_btn.grid(row=0,column=1,padx=10)

update_status()
update_camera_frame()

app.mainloop()