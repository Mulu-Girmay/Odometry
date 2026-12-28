# FAST-LIO2 on liosam_1 (LIO-SAM Park sequence)

## Setup
- HP EliteBook 840 G5, Intel Core i5-8365U, 8 GB RAM, Intel UHD 620
- Ubuntu 22.04.5 LTS, ROS 2 Humble
- [Livox-SDK2](https://github.com/Livox-SDK/Livox-SDK2) and [livox_ros_driver2](https://github.com/Livox-SDK/livox_ros_driver2)
- [FAST_LIO_ROS2](https://github.com/SaxionMechatronics/FAST_LIO_ROS2), branch `ros2`, commit `60c76192e83c078e5817f57aed05af2e2edfa23d`
- rosbags 0.11.11, evo 1.38.0

## Build
Install both Livox packages as their READMEs describe, clone FAST_LIO_ROS2 with `--recursive` into `~/ws/src`, then:

```bash
cd ~/ws
rosdep install --from-paths src --ignore-src -y
MAKEFLAGS="-j2" colcon build --symlink-install --packages-select fast_lio
```

## Data
Download `park_dataset.bag` from the [LIO-SAM README](https://github.com/TixiaoShan/LIO-SAM) into `~/datasets`, then:

```bash
pip install rosbags==0.11.11
cd ~/datasets
~/.local/bin/rosbags-convert --src park_dataset.bag --dst park_ros2
```

Humble cannot read the converted metadata. Fix it (see problems.md):

```bash
python3 - <<'EOF'
import yaml
p = 'park_ros2/metadata.yaml'
d = yaml.safe_load(open(p))
for t in d['rosbag2_bagfile_information']['topics_with_message_count']:
    t['topic_metadata']['offered_qos_profiles'] = ''
yaml.safe_dump(d, open(p, 'w'), sort_keys=False)
EOF
```

## Run
Clone this repository to `~/Odometry`. In every terminal, source `/opt/ros/humble/setup.bash` and `~/ws/install/setup.bash`.

```bash
cp ~/Odometry/config/velodyne_park.yaml ~/ws/src/FAST_LIO_ROS2/config/velodyne.yaml

# Terminal 1
ros2 launch fast_lio mapping_rviz.launch.py config_file:=velodyne.yaml use_sim_time:=true rviz_cfg:=$HOME/Odometry/config/park.rviz

# Terminal 2 (use a new output name, then pass it to the script)
cd ~/Odometry/results && ros2 bag record /Odometry -o full_run

# Terminal 3
ros2 bag play ~/datasets/park_ros2 --clock
```

Stop terminals 2 and 1 when playback ends.

## Evaluate
```bash
python3 ~/Odometry/scripts/extract_trajectories.py
python3 -m venv ~/evo-venv && source ~/evo-venv/bin/activate
pip install evo==1.38.0
evo_config set plot_backend Agg
cd ~/Odometry/results
evo_ape tum gps.tum fastlio.tum -va --t_max_diff 0.1 --plot_mode xy --save_plot ape.png
evo_ape tum gps.tum fastlio.tum -va --t_max_diff 0.1 --project_to_plane xy
evo_rpe tum gps.tum fastlio.tum -va --t_max_diff 0.1 -r point_distance -d 10 -u m --all_pairs --plot_mode xy --save_plot rpe.png
evo_ape tum gps.tum fastlio.tum -va --n_to_align 200 --t_max_diff 0.1
```

## Results
| Metric | Value |
|---|---|
| ATE RMSE (3D) | 0.530 m |
| ATE RMSE (horizontal) | 0.362 m |
| RPE RMSE (distance over 10 m) | 0.088 m |
| ATE RMSE, aligned on first 200 points | 14.00 m |
| Average time per scan (RViz off) | 23.1 ms |

Timing was a separate run with `runtime_pos_log_enable: true` and `rviz:=false`.