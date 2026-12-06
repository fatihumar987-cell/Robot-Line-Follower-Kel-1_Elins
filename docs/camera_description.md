# Camera description — LF V3 (proposal for integration)

ROS 2 Humble + Gazebo Classic 11.10.2. Branch feat/camera-description. The V3 manual drive was tested by the user; this camera extension is not runtime-tested. The group's final map and line-following controller remain separate tasks.

## Design
- Virtual RGB camera with simple visible housing and mast; no camera collision, estimated camera mass 8 g. Existing wheel geometry, collision, joints and drive plugin unchanged; camera adds mass, so retest motion.
- Fixed pose relative to base_link: xyz = (0.165, 0, 0.080) m, rpy = (0, 0.6981317, 0) rad. Nominal lens height 0.112 m above level ground after settling; pitch 40 degrees downward, center ray hits the floor approximately 0.133 m ahead of lens. Pose moved forward and up from the placeholder to reduce occlusion by the arc and electronics. Actual image must be checked.
- Camera RGB 640x480, 30 Hz target, HFOV 90 degrees, near/far 0.02/3.0 m. Vertical FOV approximately 73.7 degrees for square pixels. Actual frequency depends on simulation and rendering.
- camera_link: x forward along viewing direction, y left, z up relative to its own axes. camera_optical_frame: z forward, x right, y down. Sensor frame matches optical transform.
- Gazebo plugin libgazebo_ros_camera.so; camera_name camera, root namespace. Expected topics: /camera/image_raw (sensor_msgs/msg/Image), /camera/camera_info (sensor_msgs/msg/CameraInfo). Verify topic names and QoS in runtime. Controller subscribes image with sensor-data QoS and publishes /cmd_vel Twist, linear.x m/s angular.z rad/s.

## Install and test (existing Windows/Docker environment)
Download ZIP from feat/camera-description or git switch that branch. Extract into Downloads. Stop old server/client or docker restart line_follower_sim (only if no other work is running). In PowerShell:
```powershell
$repo = "$env:USERPROFILE\Downloads\Robot-Line-Follower-Kel-1_Elins-feat-camera-description"
Test-Path "$repo\robot\lf_description\package.xml"
docker cp "$repo\robot\lf_description" line_follower_sim:/root/lf_test_ws/src/
docker exec -it line_follower_sim bash
```
Adjust $repo to the actual extracted folder if Test-Path returns False. Inside container:
```bash
source /opt/ros/humble/setup.bash
cd /root/lf_test_ws
ls /opt/ros/humble/lib/libgazebo_ros_camera.so
colcon build --symlink-install --packages-select lf_description
source install/setup.bash
export GAZEBO_MODEL_PATH=/root/lf_test_ws/install/lf_description/share:$GAZEBO_MODEL_PATH
export DISPLAY=host.docker.internal:0.0
export LIBGL_ALWAYS_SOFTWARE=1
export QT_X11_NO_MITSHM=1
mkdir -p /tmp/runtime-root && chmod 700 /tmp/runtime-root
export XDG_RUNTIME_DIR=/tmp/runtime-root
ros2 launch lf_description map.launch.py gui:=false world:=/root/lf_test_ws/install/lf_description/share/lf_description/worlds/camera_test.world.sdf
```
Keep VcXsrv running; server needs rendering support for camera even with GUI false. Test world contains a straight black stripe only, not the final map. In another terminal inside container with Humble sourced:
```bash
ros2 topic list | grep camera
ros2 topic info /camera/image_raw -v
ros2 topic hz /camera/image_raw
# Ctrl+C after measuring
ros2 topic echo /camera/camera_info --once --qos-reliability best_effort
ros2 run tf2_ros tf2_echo base_link camera_optical_frame
```
Use rqt_image_view if installed, with DISPLAY and software-rendering variables set, choose /camera/image_raw. If absent, install ros-humble-rqt-image-view in the container (if network/permissions allow) or use an existing ROS image viewer. If rendering fails inspect gzserver logs and X server; if no topics verify plugin and sensor conversion. If line obstructed adjust camera_mount_joint xyz/rpy and rebuild. For actual map use map.launch.py with world and start pose per member 2.

## Acceptance and handoff
Verify image shows line centered at start, visible at left/right offsets, no severe chassis occlusion, valid CameraInfo and optical TF, stable manual movement. Member 2 owns camera/map validation; member 3 owns image processing and control tuning. No automatic following is implemented here. Agree on image topics/QoS and pose before merging to main.

Reference: https://github.com/ros-simulation/gazebo_ros_pkgs/wiki/ROS-2-Migration:-Camera
