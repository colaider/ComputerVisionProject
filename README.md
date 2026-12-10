# Computer Vision Project

Oleksandr Minaiev and Taras-Mykola Fliorko

- Simulation code: [`swarm/`](swarm/)
- Real drone code: [`GNNSDenaiedDrone/controll/`](GNNSDenaiedDrone/controll/)

Full project folder: [`GenesisDroneEnv/`](GenesisDroneEnv/)

- Simulation: [`GenesisDroneEnv/swarm/`](GenesisDroneEnv/swarm/)
- Real drone control: [`GenesisDroneEnv/GNNSDenaiedDrone/controll/`](GenesisDroneEnv/GNNSDenaiedDrone/controll/)
- RB3 ROS 2 packages: [`GenesisDroneEnv/GNNSDenaiedDrone/rb3/`](GenesisDroneEnv/GNNSDenaiedDrone/rb3/)
- Drone GUI: [`GenesisDroneEnv/drone_gui/`](GenesisDroneEnv/drone_gui/)
- Camera drivers: [`GenesisDroneEnv/drivers/`](GenesisDroneEnv/drivers/)
- Setup and calibration scripts: [`GenesisDroneEnv/scripts/`](GenesisDroneEnv/scripts/)
- Axis check: [`GenesisDroneEnv/axis_check/`](GenesisDroneEnv/axis_check/)
- Genesis drone environments: [`GenesisDroneEnv/genesis_drones/`](GenesisDroneEnv/genesis_drones/)
- CAD parts: [`GenesisDroneEnv/cad/`](GenesisDroneEnv/cad/)
- Report figures: [`GenesisDroneEnv/figures/`](GenesisDroneEnv/figures/)
- Report LaTeX: [`GenesisDroneEnv/report-latex/`](GenesisDroneEnv/report-latex/)

## Run the simulation

From this folder:

```bash
pip install -r swarm/requirements.txt
python -m swarm.main
```

## Run on the real drone

On the drone:

```bash
sudo systemctl start drone-stereo drone-rb3
source /opt/ros/<distro>/setup.bash
export ROS_DOMAIN_ID=42
cd GNNSDenaiedDrone/controll
python3 main.py
```

On the PC, to watch the drone:

```bash
cd drone_gui
python -m drone_gui --host <drone-ip> --open
```
