
import keras
from keras.models import load_model
from keras.models import Sequential
# from keras.layers import Dense
# from sklearn.preprocessing import StandardScaler
# from keras.callbacks import ModelCheckpoint, EarlyStopping, ReduceLROnPlateau, TensorBoard

class LeadCarLanePredictor:
    def __init__(self):
        self.bb_detect_model = load_model('mp2_distance_predictor/yolo_model.h5')
        self.carlane_model = None


    def create_dataset(self):
        # The image data is stored in `lane_data` directory.
        # The `lane_data` directory has 2 folders `ado_in_lane` and `ado_not_in_lane`.

        # Use a pre-trained YOLOv3 model for detecting bounding boxes for all images in these folders.
        # Assign class 1 for images in `ado_in_lane` and class 0 for `ado_not_in_lane`
        # Create a dataset similar to `data/train.csv` and `data/test.csv` which contains bounding box from YOLOv3 and the corresponding class.
        # Split this newly created dataset in `data/lane_train.csv` and `data/lane_test.csv`
        
        pass


    def check_lane_model(self):
        # Your goal is to train a NN that can use the bounding box to predict if the lead car is in the same lane or not.
        # Train a model that takes the newly created dataset i.e. bounding box of a car [[xmin, ymin, xmax, ymax]] 
        

        modelname = "car_lane_model"
        
        # Create a model and train it
        # Do your magic
        model = Sequential()











        model_json = model.to_json()
        with open("mp2_distance_predictor/carlane_model_weights/{}.json".format(modelname), "w+") as json_file:
            json_file.write(model_json)
            
        model.save_weights("mp2_distance_predictor/carlane_model_weights/{}.h5".format(modelname))
        print("Saved car_lane model to disk")


    def check_lane_model_test(self):
        # Return True if ego car is in the same lane else return False
        # Do your magic
        
        
        return True
    

    def predict(self, img):
        # Use a pre-trained YOLOv3 model for detecting bounding boxes 
        # Predict if the car is in lane or not using the `car_lane_model`
        # Return True if ego car is in the same lane else return False

        return True
         
         





def main():
    leadcarlanepredictor = LeadCarLanePredictor()
    
    # Create a dataset using the images provided
    leadcarlanepredictor.create_dataset()

    # Train the model to predict if the car is the same lane or not
    leadcarlanepredictor.check_lane_model()


    #Test the model using `data/lane_test.csv`
    leadcarlanepredictor.check_lane_model_test()

if __name__ == '__main__':
	main()