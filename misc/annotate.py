from keras.models import load_model
from mp2_distance_predictor.detect import detect_cars
from os import listdir


model = load_model('mp2_distance_predictor/yolo.h5')

detect_cars(model, 'vids/episode-scenario1_1.mp4_frame_150_inf.png')

dir = 'vids'
for name in listdir(dir):
    box = detect_cars(model, dir + '/' + name)
    with open('annotations.csv', 'a') as log_file:
        print(f'{name}, {box}', file=log_file)