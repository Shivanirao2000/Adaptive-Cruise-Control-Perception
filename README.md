Mini-Project 2: Perception-based Adaptive Cruise Control in CARLA
=========================================

## Overview

In this part of the mini-project, we will estimate the distance between the host car and the lead car from video data and pass these estimated values to the ACC module created in Mini-Project 1.

The video data is already passed into the predictor model class. The image at each frame is a numpy array of size (600,600,3). Here are three examples:
<!-- ![example](camera_images/dist_6.3_ego_ado.png =200) ![example](camera_images/dist_25.8_ego_ado.png){:height="36px" width="36px"} -->
<p align="center">
<img src="camera_images/dist_25.8_ego_ado.png" title="example1" width="200" height="150"><img src="camera_images/dist_6.3_ego_ado.png" title="example2" width="200" height="150"><img src="camera_images/dist_4.3_ego_ado.png" title="example3" width="200" height="150">
</p>


## Project Structure
```
csci513-miniproject2                    # root directory
  ├── camera_images                     # sample images to pass to distance NN
  ├── Carla.def                         # Definition file for Singularity
  ├── Carla.Dockerfile                  # Dockerfile to set up the CARLA simulator
  ├── dataset
  │   └── annotations.csv               # Directory with training data
  ├── HPC-Instructions.md
  ├── Makefile                          # Makefile to easily run things
  ├── mp2_controller
  │  ├── __init__.py
  │  └── controller.py                  # Copy the file you edited in Mini-Project 1. May need some updates.
  ├── mp2_distance_predictor
  │   ├── __init__.py
  │   ├── detect.py
  │   ├── distance_predictor.py
  │   ├── in_lane_predictor.py
  │   ├── train_distance_model.py       # THE FILE YOU NEED TO EDIT
  │   ├── train_in_lane_model.py        # THE FILE YOU NEED TO EDIT
  │   └── yolo.h5                       # Where detection model is stored
  ├── mp2_evaluation
  │   ├── __init__.py
  │   ├── __main__.py                   # Scripts to evaluate your controller
  ├── mp2_simulator
  │  ├── __init__.py
  │  ├── __main__.py                    # The test runner
  │  ├── misc.py
  │  ├── render.py
  │  └── simulator.py                   # An interface to the simulator
  ├── pyproject.toml
  ├── README.md
  ├── setup.cfg
  ├── setup.py
```

## Task
Instead of the exact distance to the lead car your ACC controller now receives an estimated value inferred from an on-car camera image.
In each step of the simulation, the simulator will take the data from the camera sensor on-board the ego car, and pass it onto your `mp2_distance_predictor` module. The predicted distance is then passed back to the controller you designed in Mini-Project 1 (or a modified one) to safely control the vehicle.

In order to simplify the inference process, we've included an object detection model – YOLOv3 – that processes the latest camera image and tries to identify a bounding box for the car in frame. The resulting bounding box, if present, is then passed onto two models you need to design and train.

The first model is a classifier that, given a bounding box, predicts whether or not the corresponding car is in ego lane. In case it's not, an `inf` distance is given to the controller, consistent with first part of the project.

The second model is a regression model predicting the distance when given the same bounding box. This model is only used if the car in the image was first successfully detected and then determined to be in ego lane. The output of this model is then given as distance value to the controller.

To train these models you're provided a dataset `dataset/annotations.csv` containing a collection
of bounding boxes detected in this exact setting along with the corresponding ground truth distance values.

You tasks:
  1. Modify `mp2_distance_predictor/train_in_lane_model.py` to define and train an appropriate lane classification model.
  2. Modify `mp2_distance_predictor/train_distance_model.py` to define and train an appropriate distance regression model.

The goal remains the same, your controller – now relying on your perception pipeline – should satisfy given specifications in given test scenarios. Your submission should include:
  1. `controller.py` with your old (or updated) controller.
  2. `in_lane_model.h5` with your lane classifier.
  3. `distance_model.h5` with your distance predictor.

Some useful resources:

- [Deep Learning In 60
  Minutes](https://pytorch.org/tutorials/beginner/deep_learning_60min_blitz.html)
- [Training an Object
  Detector](https://www.pyimagesearch.com/2021/11/01/training-an-object-detector-from-scratch-in-pytorch/)


## Setup

In all instances you need to have the following prerequisite packages installed:

1. Python 3.10
2. Pip >= 25

Use the same setup as in Part A for CARLA.

There are new required libraries for the project, so we need to update the python environment. 
From the current project directory, run

```shell
$ pip install -e .
```
This command will install the project dependencies, and allow you to run the simulations
easily.

## Running the simulations.

1. Start Carla, either from a terminal window (using Docker or otherwise) or by simply
   launching the CarlaUE4 executable.

```shell
$ ./CarlaUE4.sh -RenderOffScreen
```

2. In the other terminal, start the controller:
```shell
$ python3 -m mp2_simulator --n-episodes 1
```

You can also run the following to see what options you have for the test runner. 
```shell
$ python3 -m mp2_simulator --help
```

When you run the script, for every episode run by the script, it will save a CSV file in
the `logs/` directory. These CSV files (or _traces_) are a recording of the simulation
consisting of only the state variables we deem necessary for evaluating your design.

## Evaluating your design

In this assignment, we will use Signal Temporal Logic (STL) requirements to ensure the
correctness of the controller. To do this, we use the [RT-AMT][rtamt] package (installed
automatically) to define offline monitors for your controller.

[rtamt]: https://github.com/nickovic/

To evaluate the traces you've captured for your controller, simply run the following
command:
```shell
$ python3 -m mp2_evaluation <list of log files>
```
where `<list of log files>` is a placeholder for all the CSV files you need to evaluate.
An example (assuming you are saving the files in `logs/` directory) would be:
```shell
$ python3 -m mp2_evaluation logs/*
```
which will evaluate all the files in that directory.
