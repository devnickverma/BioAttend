import dlib
import numpy as np
import face_recognition_models
from PIL import Image
from sklearn.svm import SVC
import streamlit as st

from src.database.db import get_all_students

# Updated: strict distance gate, ambiguity margin, minimum face size, and crowd-scaling constants
FACE_DISTANCE_THRESHOLD = 0.46
AMBIGUITY_MARGIN = 0.04
MIN_FACE_SIZE_PX = 32
DOWNSCALE_TRIGGER_PX = 2000
MAX_IMAGE_EDGE_PX = 1800


@st.cache_resource
def load_dlib_models():
    detector = dlib.get_frontal_face_detector()

    # 68-point facial landmark predictor (equivalent to face_recognition model="large")
    sp = dlib.shape_predictor(
        face_recognition_models.pose_predictor_model_location()
    )

    facerec = dlib.face_recognition_model_v1(
        face_recognition_models.face_recognition_model_location()
    )

    return detector, sp, facerec


def _normalize_image(image_np):
    # Added fallback: validate and normalize to 8-bit 3-channel RGB, downscaling huge images for CPU speed
    if image_np is None or not isinstance(image_np, np.ndarray) or image_np.size == 0:
        return None
    if image_np.ndim == 2:
        image_np = np.stack([image_np] * 3, axis=-1)
    elif image_np.ndim == 3 and image_np.shape[2] == 4:
        image_np = image_np[:, :, :3]
    if image_np.dtype != np.uint8:
        image_np = image_np.astype(np.uint8)

    h, w = image_np.shape[:2]
    longest_edge = max(h, w)
    if longest_edge > DOWNSCALE_TRIGGER_PX:
        scale = MAX_IMAGE_EDGE_PX / float(longest_edge)
        new_size = (max(1, int(round(w * scale))), max(1, int(round(h * scale))))
        image_np = np.array(Image.fromarray(image_np).resize(new_size, Image.Resampling.LANCZOS))

    return image_np


def distance_to_confidence(distance: float) -> float:
    # Updated: calibrate Euclidean distance (0.0 -> 100%, 0.46 -> 70%) into a clamped 0-100% score
    conf = 100.0 - (float(distance) / FACE_DISTANCE_THRESHOLD) * 30.0
    return round(max(0.0, min(100.0, conf)), 1)


def get_face_embeddings(image_np, num_jitters: int = 2):
    # Updated: normalize image, use adaptive upsampling for crowds, filter tiny faces, and apply jittering
    image_np = _normalize_image(image_np)
    if image_np is None:
        return []

    h, w = image_np.shape[:2]
    upsample_times = 2 if max(h, w) <= 1200 else 1

    detector, sp, facerec = load_dlib_models()
    # Added fallback: catch dlib detection/descriptor errors on unsupported images
    try:
        faces = detector(image_np, upsample_times)
        encodings = []
        for face in faces:
            # Updated: ignore tiny/noisy background detections smaller than 32x32 px
            if face.width() < MIN_FACE_SIZE_PX or face.height() < MIN_FACE_SIZE_PX:
                continue
            shape = sp(image_np, face)
            face_descriptor = facerec.compute_face_descriptor(image_np, shape, num_jitters)
            encodings.append(np.array(face_descriptor))
        return encodings
    except Exception:
        return []


@st.cache_resource
def get_trained_model():
    X = []
    y = []

    student_db = get_all_students()

    if not student_db:
        return None

    for student in student_db:
        embedding = student.get('face_embedding')
        if embedding:
            X.append(np.array(embedding))
            y.append(student.get('student_id'))

    # Updated: return None consistently when no face embeddings are registered
    if len(X) == 0:
        return None

    # Added fallback: only fit SVM when at least 2 distinct student classes exist
    clf = None
    if len(set(y)) >= 2:
        clf = SVC(kernel='linear', probability=True, class_weight='balanced')
        try:
            clf.fit(X, y)
        except ValueError:
            clf = None

    return {'clf': clf, 'X': X, 'y': y}


def train_classifier():
    st.cache_resource.clear()
    model_data = get_trained_model()
    return bool(model_data)


def predict_attendance(class_image_np, num_jitters: int = 2):
    encodings = get_face_embeddings(class_image_np, num_jitters=num_jitters)
    detected_student = {}

    # Added fallback: skip model loading/prediction if zero faces were detected
    if not encodings:
        return detected_student, [], 0

    model_data = get_trained_model()

    if not model_data:
        return detected_student, [], len(encodings)

    clf = model_data['clf']
    X_train = model_data['X']
    y_train = model_data['y']

    all_students = sorted(list(set(y_train)))
    best_match_by_student = {}

    for encoding in encodings:
        # Updated: compute exact Euclidean distances to all enrolled students for hard gating & margin checks
        student_min_dists = {}
        for stored_emb, sid in zip(X_train, y_train):
            sid_int = int(sid)
            dist = float(np.linalg.norm(stored_emb - encoding))
            if sid_int not in student_min_dists or dist < student_min_dists[sid_int]:
                student_min_dists[sid_int] = dist

        sorted_dists = sorted(student_min_dists.items(), key=lambda item: item[1])
        closest_id, d1 = sorted_dists[0]

        # Updated: when SVM is available (2+ students), verify its prediction with the hard distance gate
        if clf is not None and len(all_students) >= 2:
            predicted_id = int(clf.predict([encoding])[0])
            predicted_dist = student_min_dists.get(predicted_id, float('inf'))
            # Updated: reject if SVM prediction exceeds strict 0.46 threshold
            if predicted_dist > FACE_DISTANCE_THRESHOLD:
                continue
            # Updated: reject ambiguous matches where top-2 student distances are within 0.04
            d2 = sorted_dists[1][1]
            if d1 <= FACE_DISTANCE_THRESHOLD and (d2 - d1) < AMBIGUITY_MARGIN:
                continue
            matched_id, matched_dist = predicted_id, predicted_dist
        else:
            # Updated: single-student fallback with strict 0.46 Euclidean distance gate
            if d1 > FACE_DISTANCE_THRESHOLD:
                continue
            matched_id, matched_dist = closest_id, d1

        # Updated: one-to-one deduplication per photo (keep lowest distance / highest confidence)
        if matched_id not in best_match_by_student or matched_dist < best_match_by_student[matched_id]:
            best_match_by_student[matched_id] = matched_dist

    for sid, dist in best_match_by_student.items():
        detected_student[sid] = {
            'distance': dist,
            'confidence': distance_to_confidence(dist),
        }

    return detected_student, all_students, len(encodings)
