# HPC Instructions

## Discovery cluster information 
We will use CARC’s general-use HPC cluster "Discovery".

There are 2 ways to access this cluster: 
- SSH to the Discovery Cluster: You need to SSH from your terminal to the remote cluster. Please read the following [guide](https://www.carc.usc.edu/user-guides/hpc-systems/discovery/getting-started-discovery)
- OnDemand: This provides a graphical, browser-based access. Please read the following [guide](https://www.carc.usc.edu/user-guides/carc-ondemand/ondemand-overview)

## Connect to the USC network or Research VPN. [guide](https://www.carc.usc.edu/user-guides/hpc-systems/discovery/getting-started-discovery#connecting-to-the-usc-network-or-research-vpn)
You will have to either be connected to the `USC Secure Wireless` network or use the [USC VPN](https://www.carc.usc.edu/user-guides/quick-start-guides/anyconnect-vpn-setup) to connect to the cluster.

## Log in to Discovery node and access the terminal:
There are 2 ways:
- SSH to the Discovery Cluster: Refer to the [instructions](https://www.carc.usc.edu/user-guides/hpc-systems/discovery/getting-started-discovery#logging-in) based on your OS. 
- OnDemand: 
    1. Login using USC NetID.
    2. Click on Home Directory
    3. Open the terminal in the Home Directory. 
    
In both ways, you should get `[username@discovery* ~]` prompt in the terminal.

**Note: It is important to be familiar with how to use the shell for each case, and also how to transfer files.**

## Conventions:
In the rest of the document, we will assume the following convention:

- In code blocks, lines that start with `$` are shell commands. Copy the text after the `$`.
- In code blocks, lines that start with `#` are either outputs or comments.
- Output code in `<...>` are placeholders. In output lines that start with `#` just refers to text we don't necessarily care about.

## Initial Setup

Before you can run the experiments, you will have to setup the environment for the HPC.

### Python/Anaconda setup

Run the following in the shell:

```shell
$ module load conda
$ conda init bash
$ conda config --set auto_activate_base false # This will prevent the base environment from being loaded
$ source ~/.bashrc
```

This will load the [Anaconda](https://docs.conda.io/en/latest/) module. So, you will have to create your own environment:

```shell
$ conda create -n carla python=3.10 conda -c conda-forge
```

This will create the `carla` environment with Python 3.8. To use this environment, run:

```shell
$ conda activate carla
```

To verify that you have the correct environment loaded, make sure the command line prompt begins with `(carla)` and the following commands output correctly:

```shell
$ python --version
# Python 3.10.<*>
$ which python
# ~/.conda/envs/carla/bin/python
```

### Code transfer

Transfer Mini project 2 archive to you home directory and unpack it

```shell
$ unzip csci513-miniproject2.zip
```

This will create a `csci513-miniproject2` directory in your home directory.
You can use the file transfer methods described in the linked guides above to update the controller in this directory with your code as needed.

### Acquire a compute node

Run the following command to acquire a compute "node" with a GPU:

```shell
$ salloc --time=2:00:00 --cpus-per-task=8 --mem=32GB --account=jdeshmuk_786 --partition=gpu --gres=gpu:1
# salloc: Granted job allocation <job id>
# salloc: Waiting for resource configuration
# salloc: Nodes <node-name> are ready for job
```

Run the command `nvidia-smi` to ensure the GPU drivers were loaded properly:

```shell
$ nvidia-smi
```

Load necessary dependencies

```shell
$ module load apptainer
$ module load cuda
$ module load cudnn
$ export XLA_FLAGS="--xla_gpu_cuda_data_dir=$CUDA_HOME"
```

### Carla setup

Activate carla environment

```shell
$ source ~/.bashrc
$ conda activate carla
```

Install dependencies

```shell
$ cd ~/csci513-miniproject2
$ python3 -m pip install -U -e .
```

This time we will run a carla server inside the singularity container while staying outside of it

```shell
$ singularity exec --nv /project/jdeshmuk_786/carla-0.9.15_4.11.sif bash /home/carla/CarlaUE4.sh -nosound -vulkan -RenderOffScreen &
```

Now you can finally run the project scripts! On consecutive connections to HPC you can skip creating a conda environment and installing python dependencies.