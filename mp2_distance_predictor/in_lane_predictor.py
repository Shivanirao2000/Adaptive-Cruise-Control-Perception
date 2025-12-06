import os
import json
import numpy as np
from math import inf
from keras.models import load_model
from mp2_distance_predictor.detect import detect_cars

# Defaults (overwritten if metadata present)
IMG_SIZE = 600.0

def _bbox_to_features(bbox):
    if bbox is None:
        return None
    if isinstance(bbox, (list, tuple)) and len(bbox) == 1 and isinstance(bbox[0], (list, tuple)):
        bbox = bbox[0]
    xmin, ymin, xmax, ymax = bbox
    x_c = (xmin + xmax) / 2.0
    y_c = (ymin + ymax) / 2.0
    w = (xmax - xmin)
    h = (ymax - ymin)
    return np.array([x_c / IMG_SIZE, y_c / IMG_SIZE, w / IMG_SIZE, h / IMG_SIZE]).reshape(1, -1)

# Load preprocessing meta if available
try:
    with open(os.path.join("mp2_distance_predictor", "in_lane_preproc.json"), "r") as f:
        in_meta = json.load(f)
        IMG_SIZE = float(in_meta.get("img_size", IMG_SIZE))
except Exception:
    pass

def _safe_load_model(relpath):
    try:
        return load_model(os.path.join("mp2_distance_predictor", relpath))
    except Exception:
        try:
            return load_model(relpath)
        except Exception as e:
            print(f"[in_lane_predictor] warning: could not load model {relpath}: {e}")
            return None


class InLanePredictor:
    THRESHOLD = 0.5  # probability threshold for in-lane decision

    def __init__(self, detection_model_path: str = None, in_lane_model_path: str = None):
        # detection_model_path is the YOLO detection model used by detect_cars (already used elsewhere)
        if detection_model_path:
            self.detection_model = _safe_load_model(detection_model_path)
        else:
            # try default name
            self.detection_model = _safe_load_model("yolo.h5")

        if in_lane_model_path:
            self.in_lane_model = _safe_load_model(in_lane_model_path)
        else:
            self.in_lane_model = _safe_load_model("in_lane_model.h5")

    def predict(self, image):
        """
        Runs detection on the image, then decides if the detected car is in the ego lane.

        Returns: (in_lane: bool, car_bounding_box or None)
        car_bounding_box follows format [xmin, ymin, xmax, ymax] (or None if no detection).
        """
        car_bounding_box = detect_cars(self.detection_model, image)  # expected bbox or None

        if car_bounding_box is None:
            return False, None

        if self.in_lane_model is None:
            # If the model is missing, treat as out-of-lane for safety
            return False, car_bounding_box

        feat = _bbox_to_features(car_bounding_box)
        if feat is None:
            return False, car_bounding_box

        try:
            prob = float(self.in_lane_model.predict(feat, verbose=0).squeeze())
            in_lane = (prob >= self.THRESHOLD)
        except Exception as e:
            print(f"[InLanePredictor] prediction error: {e}")
            in_lane = False

        return in_lane, car_bounding_box
