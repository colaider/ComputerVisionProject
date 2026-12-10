# Computer Vision Project

Oleksandr Minaiev and Taras-Mykola Fliorko

- Genesis simulation environment: [`GenesisDroneEnv/swarm/`](GenesisDroneEnv/swarm/)
- Real drone control: [`GenesisDroneEnv/GNNSDenaiedDrone/controll/`](GenesisDroneEnv/GNNSDenaiedDrone/controll/)
- Visual odometry, inside the drone control folder: [`GenesisDroneEnv/GNNSDenaiedDrone/controll/sensors/visual/`](GenesisDroneEnv/GNNSDenaiedDrone/controll/sensors/visual/)

## Run the simulation

```bash
cd GenesisDroneEnv
pip install -r swarm/requirements.txt
python -m swarm.main
```

## Run on the real drone

On the drone:

```bash
sudo systemctl start drone-stereo drone-rb3
source /opt/ros/<distro>/setup.bash
export ROS_DOMAIN_ID=42
cd GenesisDroneEnv/GNNSDenaiedDrone/controll
python3 main.py
```

On the PC, to watch the drone:

```bash
cd GenesisDroneEnv/drone_gui
python -m drone_gui --host <drone-ip> --open
```
