# multicam-yolo-detection

A real-time multi-camera object detection application built with Python, Flask, and YOLOv8.

## How to Run

```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

---

## 1. Introduction

Object recognition is a field of computer vision that allows software to identify and locate objects in images or video in real time. Over the last few years it has became part of everyday life, from unlocking a phone with face recognition to self-driving cars detecting pedestrians, and security cameras that can tell the difference between a person and an animal.

For this assignment, a web-based application was builded in Python that uses YOLOv8 to detect objects from live camera feeds. The application can handle up to four cameras at the same time, whether that is a PC webcam, a mobile phone, or an IP camera, and streams the results directly to a browser.

---

## 2. YOLOv8 Object Detection Model

YOLO (You Only Look Once) is a real-time object detection algorithm first introduced in 2015. Unlike older approaches that scanned an image multiple times, YOLO processes the entire image in a single pass, which makes it significantly faster while still maintaining good accuracy. This is what makes it suitable for real-time applications like video streams.

YOLOv8 is the latest version developed by Ultralytics and brings improvements in both speed and accuracy compared to its predecessors. It comes in five different sizes depending on the needs of the application:

- **YOLOv8n** (nano) — the smallest and fastest, designed for limited hardware
- **YOLOv8s** (small) — a step up in accuracy with a small increase in size
- **YOLOv8m** (medium) — a balanced option between speed and accuracy
- **YOLOv8l** (large) — higher accuracy, requires more resources
- **YOLOv8x** (extra large) — the most accurate but the slowest and most demanding

The model comes pre-trained on the COCO dataset, which includes 80 everyday object categories such as people, cars, chairs, laptops, and animals.

For this application, YOLOv8n was chosen. Since the application runs on a standard laptop without a dedicated GPU, speed was the priority. YOLOv8n can process frames fast enough to maintain a smooth video stream, while the trade-off in accuracy is acceptable for a general-purpose detection application like this one.

---

## 3. Application Overview

The application was built in Python, using Flask as the backbone of the project. Flask is a lightweight web framework that makes it easy to create web applications without a lot of boilerplate code. It was chosen for this project because it is simple to set up, and it handles HTTP requests and streaming responses well, which is exactly what is needed to serve live video feeds to a browser.

The application also uses OpenCV for capturing and processing video frames, and the threading module from Python's standard library to handle multiple cameras at the same time without them blocking each other.

| Technology           | Purpose                                                  |
| -------------------- | -------------------------------------------------------- |
| Python               | Main programming language                                |
| Flask                | Web framework, handles HTTP requests and video streaming |
| YOLOv8 (Ultralytics) | Object detection model                                   |
| OpenCV               | Camera capture and image processing                      |
| Threading            | Runs each camera in a separate background thread         |

---

## 4. Project Structure

```
multicam-yolo-detection/
├── templates/
│   └── index.html
├── app.py
└── requirements.txt
```

> Note: `yolov8n.pt` is not included. It will be downloaded automatically on first run.

- **app.py** is the main file of the application. It contains the Flask server, the YOLO detection logic, and all the camera management. When the application starts, it loads the YOLOv8 model and waits for cameras to be added through the web interface. Each camera runs in its own background thread, which captures frames, runs detection, and makes them available for streaming.

- **index.html** is the web interface that the user sees in the browser. It allows the user to add and remove cameras, shows the live video feeds in a grid layout, and displays the number of detected objects for each camera. It communicates with the Flask server in the background using simple HTTP requests.

- **requirements.txt** is a text file that lists all the Python libraries the application needs to run. Instead of installing each library manually, the user can install everything at once with a single command.

---

## 5. Running the Application

Before running the application for the first time, it is recommended to create a virtual environment.

```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Once the server is running, open a browser and navigate to:

```
http://localhost:5000
```

---

## 6. Using the Application

The application supports three types of camera sources:

**PC Webcam** — Select "PC Webcam" from the dropdown and enter the index of the camera. The first webcam is usually index `0`, the second is `1`, and so on.

**Mobile Phone** — Install the IP Webcam app on the phone, start the server, and enter the stream URL:

```
http://192.168.x.x:8080/video
```

**IP Camera** — Create a camera account under the camera's advanced settings and use the following URL format:

```
rtsp://username:password@192.168.x.x:554/stream1
```

The application allows a maximum of four cameras at the same time. Each camera feed displays detected objects with bounding boxes, current FPS, object count, and camera name.

---

## 7. System Architecture

```
Mobile Phone ──┐
IP Camera   ──┼──► OpenCV ──► YOLOv8 ──► Flask Server ──► MJPEG Stream ──► Browser
PC Webcam   ──┘
```

The video streaming works using **MJPEG (Motion JPEG)** — the server sends a continuous sequence of JPEG images that the browser displays as a live video feed. Each camera runs in its own background thread, with a locking mechanism to prevent data conflicts between threads.

---

## 8. Conclusion

This project demonstrated that building a functional and reasonably polished object detection system does not require a lot of code, as long as the right tools are chosen. Possible future improvements include GPU support for higher frame rates, stream recording, custom detection thresholds per camera, and alerts when specific objects are detected.
