from coppeliasim_zmqremoteapi_client import RemoteAPIClient
import time

def move_smoothly_to_pose(sim_handle, target_obj, goal_pose, duration):
    start_pose = sim_handle.getObjectPose(target_obj, -1)
    steps = int(duration / 0.02)
    if steps == 0: steps = 1
    for i in range(steps + 1):
        alpha = i / steps
        intermediate_pose = []
        for j in range(len(start_pose)):
            intermediate_pose.append(start_pose[j] + (goal_pose[j] - start_pose[j]) * alpha)
        sim_handle.setObjectPose(target_obj, -1, intermediate_pose)
        time.sleep(0.02)


client = RemoteAPIClient('localhost', 23000)
sim = client.getObject('sim')

staubli   = sim.getObject('/staubli_tx90_super')
ik_target = sim.getObject('/staubli_tx90_super/target')
sensor    = sim.getObject('/ConveyorBelt/conveyorBelt_sensor')
cube      = sim.getObject('/Spawn_cuboid')

print("Bağlanti tamam")

sim.startSimulation()
time.sleep(0.5)

print("Sensor_bekleniyor")
while True:
    result, dist, point, detectedObj, normal = sim.readProximitySensor(sensor)
    if result > 0 and detectedObj == cube:
        break
    time.sleep(0.05)

# PICK
cube_pose = [-1.78227, -1.33906, 0.19981, 0, 1, 0, 0]

# 1) Küpün biraz üstüne git (15 cm yukarıda)
above_box_pose = cube_pose.copy()
above_box_pose[2] += 0.15
move_smoothly_to_pose(sim, ik_target, above_box_pose, 1.5) 

# 2) Küpü almak için alçal
at_box_pose = cube_pose.copy()
at_box_pose[2] += 0.05
move_smoothly_to_pose(sim, ik_target, at_box_pose, 1) 


sim.setInt32Signal('vacuum_active', 1)
time.sleep(2)


move_smoothly_to_pose(sim, ik_target, above_box_pose, 1)

place_pose = [-1.2, -0.8, 0.25, 0, 1, 0, 0]

move_smoothly_to_pose(sim, ik_target, place_pose, 2.0) 


sim.setInt32Signal('vacuum_active', 0)
time.sleep(3)

# --- Görev Sonu ---
time.sleep(3)
sim.stopSimulation()