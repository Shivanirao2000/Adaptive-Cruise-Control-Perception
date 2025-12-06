import os
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import json
import numpy as np
import pandas as pd

from keras.models import Sequential
from keras.layers import Dense, BatchNormalization, Dropout
from keras.callbacks import EarlyStopping, ReduceLROnPlateau, TensorBoard, ModelCheckpoint
from sklearn.model_selection import train_test_split

IMG_SIZE = 600.0

def bbox_to_features(bbox_str):
    # bbox_str is something like '[[xmin, ymin, xmax, ymax]]'
    xmin, ymin, xmax, ymax = eval(bbox_str)[0]
    x_c = (xmin + xmax) / 2.0
    y_c = (ymin + ymax) / 2.0
    w = (xmax - xmin)
    h = (ymax - ymin)
    return [x_c / IMG_SIZE, y_c / IMG_SIZE, w / IMG_SIZE, h / IMG_SIZE]

def main():
    # Load dataset
    df = pd.read_csv('../dataset/annotations.csv')
    df = df.dropna()  # drop frames without detections

    X = np.array([bbox_to_features(b) for b in df['bbox']])
    y = np.isfinite(df['distance']).astype(np.float32).values  # 1 = in-lane (finite), 0 = out-of-lane

    # Train/val split (explicit so we can save indices if needed)
    X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.30, random_state=42, shuffle=True, stratify=y)

    # Model: small MLP with BatchNorm + dropout
    model = Sequential([
        Dense(64, input_dim=4, activation='relu'),
        BatchNormalization(),
        Dropout(0.2),
        Dense(32, activation='relu'),
        BatchNormalization(),
        Dropout(0.15),
        Dense(16, activation='relu'),
        Dense(1, activation='sigmoid'),
    ])

    opt = 'adam'
    model.compile(loss='binary_crossentropy', optimizer=opt, metrics=['accuracy'])

    modelname = "in_lane_model"
    os.makedirs("training_logs", exist_ok=True)

    earlyStopping = EarlyStopping(monitor='val_loss', patience=100, verbose=1, mode='min', restore_best_weights=True)
    reduce_lr = ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=10, verbose=1, min_delta=1e-4, mode='min')
    tensorboard = TensorBoard(log_dir=f"training_logs/{modelname}")
    checkpoint = ModelCheckpoint(filepath=f'{modelname}.h5', monitor='val_accuracy', save_best_only=True, mode='max', verbose=1)

    model.fit(
        X_train, y_train,
        validation_data=(X_val, y_val),
        epochs=1000,
        batch_size=256,
        callbacks=[earlyStopping, reduce_lr, checkpoint, tensorboard],
        verbose=2,
        shuffle=True
    )

    # Save a small metadata file describing preprocessing
    meta = {
        "img_size": IMG_SIZE,
        "features": ["x_center/img_size", "y_center/img_size", "width/img_size", "height/img_size"]
    }
    with open('in_lane_preproc.json', 'w') as f:
        json.dump(meta, f)

if __name__ == '__main__':
    main()
