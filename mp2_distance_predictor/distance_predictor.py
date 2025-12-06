import os
import json
import numpy as np
from math import inf
from keras.models import load_model

# Defaults (will be overwritten if metadata files exist)
IMG_SIZE = 600.0
D_SCALE = 100.0

def _bbox_to_features(bbox):
    """
    Convert bbox [xmin, ymin, xmax, ymax] (or [[...]] ) to normalized features
    shape (1,4): [x_center/img_size, y_center/img_size, width/img_size, height/img_size]
    """
    if bbox is None:
        return None
    # handle nested list like [[xmin, ymin, xmax, ymax]]
    if isinstance(bbox, (list, tuple)) and len(bbox) == 1 and isinstance(bbox[0], (list, tuple)):
        bbox = bbox[0]
    xmin, ymin, xmax, ymax = bbox
    x_c = (xmin + xmax) / 2.0
    y_c = (ymin + ymax) / 2.0
    w = (xmax - xmin)
    h = (ymax - ymin)
    return np.array([x_c / IMG_SIZE, y_c / IMG_SIZE, w / IMG_SIZE, h / IMG_SIZE]).reshape(1, -1)

# Try to load preprocessing metadata (optional)
try:
    with open(os.path.join("mp2_distance_predictor", "distance_preproc.json"), "r") as f:
        dist_meta = json.load(f)
        D_SCALE = float(dist_meta.get("d_scale", D_SCALE))
except Exception:
    # fallback to defaults
    pass

try:
    with open(os.path.join("mp2_distance_predictor", "in_lane_preproc.json"), "r") as f:
        in_meta = json.load(f)
        IMG_SIZE = float(in_meta.get("img_size", IMG_SIZE))
except Exception:
    pass

# Try to load models from the package folder by default
def _safe_load_model(relpath):
    try:
        return load_model(os.path.join("mp2_distance_predictor", relpath))
    except Exception:
        # Try loading relative to current working dir
        try:
            return load_model(relpath)
        except Exception as e:
            # Leave as None if model not found
            print(f"[distance_predictor] warning: could not load model {relpath}: {e}")
            return None

# module-level default models (can be replaced by class if desired)
DISTANCE_MODEL_DEFAULT = _safe_load_model("distance_model.h5")


class DistancePredictor:
    """
    Predicts distance (in meters) from a bounding box.
    If no bbox or model missing, returns math.inf as safe fallback.
    """

    def __init__(self, distance_model_path: str = None):
        # If path provided, try to load that one, otherwise use default loaded above
        if distance_model_path:
            self.distance_model = _safe_load_model(distance_model_path)
        else:
            self.distance_model = DISTANCE_MODEL_DEFAULT

    def predict(self, car_bounding_box) -> float:
        """
        car_bounding_box: [xmin, ymin, xmax, ymax] or [[xmin, ymin, xmax, ymax]]
        returns: predicted distance in meters (float) or math.inf if out-of-lane/no detection/failure
        """
        if car_bounding_box is None:
            return inf

        feat = _bbox_to_features(car_bounding_box)
        if feat is None:
            return inf

        if self.distance_model is None:
            # safe fallback if model missing
            return inf

        # Use model to predict scaled distance, then convert back to meters
        try:
            # model may be a tf.keras model; prefer model.predict for clarity
            pred_scaled = float(self.distance_model.predict(feat, verbose=0).squeeze())
            pred_meters = pred_scaled * D_SCALE
            # clamp to reasonable domain (avoid negative)
            pred_meters = max(0.2, pred_meters)
            return pred_meters
        except Exception as e:
            print(f"[DistancePredictor] prediction error: {e}")
            return inf
