import numpy as np

from keras.models import load_model
from mp2_distance_predictor.detect import detect_cars


class DistancePredictor:
    def __init__(self, detection_model_path, distance_model_path):
        self.detection_model = load_model(detection_model_path)
        self.distance_model = load_model(distance_model_path)

    def predict(self, image) -> float:
        car_bounding_box = detect_cars(self.detection_model, image)  # return the bounding box of car

        dist = float('inf')
        if car_bounding_box is not None:
            dist = self.distance_model(np.array(car_bounding_box))[0, 0].numpy()
        return dist
