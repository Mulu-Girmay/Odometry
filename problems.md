## 1. ros2 bag info fails on converted bag
- Symptom: yaml-cpp: error at line 26, column 7: bad conversion
- Diagnosis: Inspected metadata.yaml. rosbags 0.11.11 wrote offered_qos_profiles as a list, but Humble expects a string.
- Fix: Backed up metadata.yaml and set offered_qos_profiles to an empty string for every topic.
## 2. Launch file not found
- Symptom: file 'mapping.launch.py' was not found in the share directory of package 'fast_lio'
- Diagnosis: Listed the launch folder; this repository names its files differently.
- Fix: Used mapping_rviz.launch.py with config_file:=velodyne.yaml.