## 1. ros2 bag info fails on converted bag
- Symptom: yaml-cpp: error at line 26, column 7: bad conversion
- Diagnosis: Inspected metadata.yaml. rosbags 0.11.11 wrote offered_qos_profiles as a list, but Humble expects a string.
- Fix: Backed up metadata.yaml and set offered_qos_profiles to an empty string for every topic.