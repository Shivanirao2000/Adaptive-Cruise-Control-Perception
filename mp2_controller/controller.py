"""Controller for Perception-based Adaptive Cruise Control in CARLA"""

import json
import numpy as np
from keras.models import load_model
from mp1_simulator.simulator import Observation, Mode
from typing import Tuple

class Controller:
    def __init__(self, distance_threshold: float):
        self.distance_threshold = distance_threshold
        self.response_time = 0.1
        self.delay = 0.1

        # Load trained models
        self.distance_model = load_model("mp2_distance_predictor/distance_model.h5")
        self.in_lane_model = load_model("mp2_distance_predictor/in_lane_model.h5")
        with open("mp2_distance_predictor/in_lane_preproc.json") as f:
            self.preproc_meta = json.load(f)
        self.IMG_SIZE = self.preproc_meta["img_size"]

    def bbox_to_features(self, bbox):
        """Convert bbox to normalized input for models."""
        x_c = (bbox[0] + bbox[2]) / 2.0
        y_c = (bbox[1] + bbox[3]) / 2.0
        w = (bbox[2] - bbox[0])
        h = (bbox[3] - bbox[1])
        return np.array([x_c / self.IMG_SIZE, y_c / self.IMG_SIZE, w / self.IMG_SIZE, h / self.IMG_SIZE]).reshape(1,4)

    def predict_distance(self, bbox):
        """Predict distance using in-lane classifier and distance model."""
        features = self.bbox_to_features(bbox)
        
        # Step 1: check if lead car is in ego lane
        inlane_prob = self.in_lane_model.predict(features, verbose=0)[0][0]
        if inlane_prob < 0.5:  # not in lane
            return float("inf")
        
        # Step 2: predict distance
        dist = self.distance_model.predict(features, verbose=0)[0][0]
        return dist

    def run_step(self, obs: Observation) -> Tuple[float, Mode]:
        """Main controller step using perception-based distance."""

        ego_velocity = obs.ego_velocity
        desired_speed = obs.desired_speed

        # Get bounding box from observation (provided by object detection)
        bbox = obs.bbox  # Assumes detection module fills this
        dist_to_lead = self.predict_distance(bbox)

        # ACC logic
        accel = (desired_speed - ego_velocity) / self.response_time
        accel = max(-10.0, min(10.0, accel))

        achievable_velocity = ego_velocity + accel * (self.response_time + self.delay)
        achievable_distance = achievable_velocity * (0.1) + 0.5 * accel * (0.1**2)

        if achievable_velocity == 0:
            accel *= 1.75

        if dist_to_lead - (achievable_velocity + 1) * achievable_distance > self.distance_threshold:
            mode = Mode.CRUISING
        else:
            mode = Mode.FOLLOWING
            accel = -10.0

        # Clip acceleration to valid range
        accel = max(-10.0, min(10.0, accel))

        return accel, mode
