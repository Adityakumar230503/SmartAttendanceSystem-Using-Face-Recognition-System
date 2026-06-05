import customtkinter as ctk
from tkinter import ttk
from PIL import Image, ImageTk
import cv2
import face_recognition
import numpy as np
import os
from datetime import datetime

# ---------------- THEME ---------------- #

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ---------------- APP ---------------- #

app = ctk.CTk()
app.geometry("1100x650")
app.title("AI Attendance System")

# ---------------- VARIABLES ---------------- #

known_faces = []
known_names = []
marked = set()
running = False

# ---------------- LOAD IMAGES ---------------- #

path = "images"

if not os.path.exists(path):
    os.makedirs(path)

for file in os.listdir(path):

    img = cv2.imread(f"{path}/{file}")

    if img is not None:

        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        encodes = face_recognition.face_encodings(rgb)

        if encodes:

            known_faces.append(encodes[0])

            known_names.append(
                os.path.splitext(file)[0]
            )

print("Faces Loaded")

# ---------------- ATTENDANCE ---------------- #

def mark_attendance(name):

    if name in marked:
        return

    now = datetime.now()

    time = now.strftime("%H:%M:%S")
    date = now.strftime("%d-%m-%Y")

    if not os.path.exists("attendance.csv"):

        with open("attendance.csv", "w") as f:
            f.write("Name,Time,Date\n")

    with open("attendance.csv", "a") as f:
        f.write(f"{name},{time},{date}\n")

    table.insert("", "end", values=(name, time, date))

    marked.add(name)

    status.configure(
        text=f"{name} Marked",
        text_color="lightgreen"
    )

# ---------------- CAMERA ---------------- #

def start_camera():

    global running

    running = True

    cap = cv2.VideoCapture(0)

    while running:

        ret, frame = cap.read()

        if not ret:
            break

        small = cv2.resize(frame, (0, 0), None, 0.25, 0.25)

        rgb_small = cv2.cvtColor(
            small,
            cv2.COLOR_BGR2RGB
        )

        faces = face_recognition.face_locations(rgb_small)

        encodes = face_recognition.face_encodings(
            rgb_small,
            faces
        )

        for encodeFace, faceLoc in zip(encodes, faces):

            matches = face_recognition.compare_faces(
                known_faces,
                encodeFace
            )

            distance = face_recognition.face_distance(
                known_faces,
                encodeFace
            )

            matchIndex = np.argmin(distance)

            name = "UNKNOWN"
            color = (0, 0, 255)

            if matches[matchIndex] and distance[matchIndex] < 0.5:

                name = known_names[matchIndex].upper()

                color = (0, 255, 0)

                mark_attendance(name)

            y1, x2, y2, x1 = faceLoc

            y1, x2, y2, x1 = y1*4, x2*4, y2*4, x1*4

            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                color,
                2
            )

            cv2.putText(
                frame,
                name,
                (x1, y2 + 25),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                color,
                2
            )

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        img = Image.fromarray(rgb)

        img = img.resize((700, 500))

        imgtk = ImageTk.PhotoImage(img)

        camera_label.configure(image=imgtk)

        camera_label.imgtk = imgtk

        app.update()

    cap.release()

# ---------------- STOP CAMERA ---------------- #

def stop_camera():

    global running

    running = False

    status.configure(
        text="Camera Stopped",
        text_color="orange"
    )

# ---------------- LOAD RECORDS ---------------- #

def load_records():

    if not os.path.exists("attendance.csv"):
        return

    for row in table.get_children():
        table.delete(row)

    with open("attendance.csv", "r") as f:

        lines = f.readlines()[1:]

        for line in lines:

            data = line.strip().split(",")

            table.insert("", "end", values=data)

# ---------------- LEFT PANEL ---------------- #

left = ctk.CTkFrame(app, width=220)

left.pack(side="left", fill="y", padx=10, pady=10)

ctk.CTkLabel(
    left,
    text="AI Attendance",
    font=("Arial", 28, "bold")
).pack(pady=30)

ctk.CTkButton(
    left,
    text="Start Camera",
    command=start_camera,
    width=180,
    height=40
).pack(pady=15)

ctk.CTkButton(
    left,
    text="Stop Camera",
    command=stop_camera,
    fg_color="red",
    width=180,
    height=40
).pack(pady=15)

ctk.CTkButton(
    left,
    text="Load Attendance",
    command=load_records,
    width=180,
    height=40
).pack(pady=15)

ctk.CTkButton(
    left,
    text="Exit",
    command=app.destroy,
    width=180,
    height=40
).pack(pady=15)

status = ctk.CTkLabel(
    left,
    text="System Ready",
    text_color="cyan",
    font=("Arial", 16)
)

status.pack(pady=25)

# ---------------- CAMERA ---------------- #

camera_frame = ctk.CTkFrame(app)

camera_frame.pack(side="left", padx=10, pady=10)

camera_label = ctk.CTkLabel(camera_frame, text="")

camera_label.pack()

# ---------------- TABLE ---------------- #

right = ctk.CTkFrame(app)

right.pack(side="right", fill="y", padx=10, pady=10)

ctk.CTkLabel(
    right,
    text="Attendance",
    font=("Arial", 22, "bold")
).pack(pady=15)

cols = ("Name", "Time", "Date")

table = ttk.Treeview(
    right,
    columns=cols,
    show="headings",
    height=25
)

for col in cols:

    table.heading(col, text=col)

    table.column(col, width=100)

table.pack(pady=10)

# ---------------- START ---------------- #

load_records()

app.mainloop()