from flask import Flask, Response, render_template, request, jsonify
from ultralytics import YOLO
import cv2
import time
import threading

app = Flask(__name__)
model = YOLO('yolov8n.pt')

CONFIDENCE_THRES = 0.4
MAX_CAMERAS = 4

cameras = {}
cameras_lock = threading.Lock()
cam_id_counter = 0


def camera_thread(cam_id):
    cam = cameras.get(cam_id)
    if not cam:
        return

    prev_time = time.time()

    while cam['active']:
        success, frame = cam['cap'].read()
        if not success or frame is None:
            time.sleep(0.05)
            continue

        frame = cv2.resize(frame, (640, 480))

        results = model.predict(frame, conf=CONFIDENCE_THRES, verbose=False)
        image = results[0].plot()

        # Calculate FPS
        now = time.time()
        fps = 1.0 / (now - prev_time + 1e-9)
        prev_time = now
        cv2.putText(image, f"FPS: {fps:.1f}", (10, 25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        num_objects = len(results[0].boxes)
        cv2.putText(image, f"Objects: {num_objects}", (10, 55),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

        cv2.putText(image, cam['name'], (10, image.shape[0] - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        # Encode frame as JPEG and store it for streaming
        ret, buffer = cv2.imencode('.jpg', image, [cv2.IMWRITE_JPEG_QUALITY, 70])
        if ret:
            with cam['lock']:
                cam['frame'] = buffer.tobytes()

    cam['cap'].release()


def generate_stream(cam_id):
    """Yields MJPEG frames for a given camera."""
    while True:
        cam = cameras.get(cam_id)
        if not cam or not cam['active']:
            break

        with cam['lock']:
            frame = cam.get('frame')

        if frame:
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
        else:
            time.sleep(0.03)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/cameras', methods=['GET'])
def list_cameras():
    with cameras_lock:
        result = {
            cid: {'name': c['name'], 'source': c['source'], 'active': c['active']}
            for cid, c in cameras.items()
        }
    return jsonify(result)


@app.route('/add_camera', methods=['POST'])
def add_camera():
    global cam_id_counter

    with cameras_lock:
        if len(cameras) >= MAX_CAMERAS:
            return jsonify({'error': f'Max {MAX_CAMERAS} cameras allowed'}), 400

    data = request.json
    source_type = data.get('type')
    source = data.get('source')
    name = data.get('name', f'Camera {cam_id_counter + 1}')

    # Webcam uses an integer index, IP/mobile use a URL string
    cv_source = int(source) if source_type == 'webcam' else source

    cap = cv2.VideoCapture(cv_source)
    if not cap.isOpened():
        return jsonify({'error': 'Could not open camera. Check the source.'}), 400

    with cameras_lock:
        cam_id = cam_id_counter
        cam_id_counter += 1
        cameras[cam_id] = {
            'cap': cap,
            'frame': None,
            'lock': threading.Lock(),
            'active': True,
            'source': str(source),
            'name': name,
        }

    # Start a background thread for this camera
    t = threading.Thread(target=camera_thread, args=(cam_id,), daemon=True)
    t.start()
    cameras[cam_id]['thread'] = t

    return jsonify({'id': cam_id, 'name': name})


@app.route('/remove_camera/<int:cam_id>', methods=['DELETE'])
def remove_camera(cam_id):
    with cameras_lock:
        cam = cameras.get(cam_id)
        if not cam:
            return jsonify({'error': 'Camera not found'}), 404
        cam['active'] = False
        del cameras[cam_id]
    return jsonify({'success': True})


@app.route('/video_feed/<int:cam_id>')
def video_feed(cam_id):
    if cam_id not in cameras:
        return 'Camera not found', 404
    return Response(generate_stream(cam_id),
                    mimetype='multipart/x-mixed-replace; boundary=frame')


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)