import os
import re
import numpy as np
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Dense, Flatten, Input
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.preprocessing.image import load_img, img_to_array

# -------------------------------
# Paths
# -------------------------------
IMAGE_DIR = "../camera_images"
MODEL_SAVE_PATH = "distance_model.h5"


# -------------------------------
# Load images and distances
# -------------------------------
images = []
distances = []

# Regex pattern for dist_*_ego_ado.png
pattern = re.compile(r"dist_(\d+\.?\d*)_ego_ado\.png")

# Store all numeric distances for assigning to vision_input.png
dist_values = []

# Load all dist_* images
for fname in os.listdir(IMAGE_DIR):
    match = pattern.match(fname)
    if match:
        distance = float(match.group(1))
        dist_values.append(distance)
        img_path = os.path.join(IMAGE_DIR, fname)
        img = load_img(img_path, target_size=(64, 64))
        img_array = img_to_array(img) / 255.0
        images.append(img_array)
        distances.append(distance)

# Load vision_input.png and assign it the distance of the closest dist_* image
vision_path = os.path.join(IMAGE_DIR, "vision_input.png")
if os.path.exists(vision_path) and dist_values:
    # Pick the closest distance to the mean of existing distances
    closest_distance = min(dist_values, key=lambda x: abs(x - np.mean(dist_values)))
    img = load_img(vision_path, target_size=(64, 64))
    img_array = img_to_array(img) / 255.0
    images.append(img_array)
    distances.append(closest_distance)
    print(f"Assigned vision_input.png a distance of {closest_distance}")

X_img = np.array(images)
y = np.array(distances)

print(f"Loaded {len(X_img)} images.")

# -------------------------------
# Define simple image-based model
# -------------------------------
img_input = Input(shape=(64, 64, 3))
x = Flatten()(img_input)
x = Dense(128, activation='relu')(x)
x = Dense(64, activation='relu')(x)
output = Dense(1)(x)

model = Model(inputs=img_input, outputs=output)
model.compile(optimizer=Adam(1e-3), loss='mse', metrics=['mae'])

# -------------------------------
# Train model
# -------------------------------
if len(X_img) > 0:
    model.fit(X_img, y, batch_size=2, epochs=20, validation_split=0.2)
    model.save(MODEL_SAVE_PATH)
    print(f"Distance model saved to {MODEL_SAVE_PATH}")
else:
    print("No images found. Training skipped.")
