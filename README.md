# Robot Safety Controller

This ROS 2 package implements a safety monitor node for a differential drive robot. It ensures the robot stops immediately when any obstacle is detected within a defined safety radius using LIDAR data.

## Features

- **Real-time Monitoring:** Processes **LaserScan** data at high frequency.
- **Robust Filtering:** Safely handles **inf** and **NaN** values in sensor data.
- **Active Safety:** Overrides teleoperation commands by enforcing a zero-velocity command when in danger.
- **Configurable:** The safety distance is defined as a ROS parameter (default: 0.5m).

## Design Decisions


### 1. Alternative Considered: Directional Safety Filter (Discarded)
I initially considered implementing a sector-based filter (Front/Rear) to allow the robot to reverse away from obstacles.
- **Reason for Rejection:** This approach requires complex topic remapping. It introduces higher complexity and potential race conditions. I decided to discard it in favor of a strictly safer, fail-safe architecture.

### 2. Selected Strategy: Strict Safety Stop (Override)
I chose a robust "Override" approach using a State Machine logic.
- **Mechanism:** The node monitors the closest valid point. If min_dist <= 0.5m, it transitions to a Danger state and continuously publishes 0.0 velocity.
- **Compliance & Simplicity:** This strictly follows the requirement *"ensures the robot stops"*. By prioritizing absolute safety over maneuverability, I not only guarantee collision avoidance but also **minimize architectural complexity**. This design eliminates the need for intermediate topic remapping, ensuring a reliable "plug-and-play" deployment without configuration risks.

### 3. Extensible State Machine (Enum)
I utilized Python Enum to define robot states (Free, Warning, Danger). 
- **Current Logic:** The implementation currently enforces a strict stop (transitioning directly to Danger).
- **Future Proofing:** This architecture allows for easy extension. For example, a "Warning" state could be implemented later to trigger a "Slow Down" behavior (e.g., reducing speed by 50%) before a full stop, without rewriting the core logic.

### 4. Continuous Feedback Logging
The node is designed to provide continuous logging when an obstacle is detected, rather than logging only on state changes.
- **Reasoning:** In critical situations, the operator needs to know the exact distance to the obstacle in real-time. Continuous logs (e.g., Collision imminent! 0.48m, 0.45m...) confirm that the safety override is active and reacting to dynamic environment changes.

## Build & Run Instructions

### 1. Setup Workspace
Ensure you have a ROS 2 workspace (e.g., ros2_ws).

```bash
cd ~/ros2_ws
colcon build --packages-select robot_safety_controller
source install/setup.bash
ros2 run robot_safety_controller safety_monitor
```

### 2. Test with Teleop
Open a new terminal, source the workspace, and run the teleop node to drive the robot:

```bash
source install/setup.bash
ros2 run my_diff_robot simple_teleop.py
```