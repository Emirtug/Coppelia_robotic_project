from coppeliasim_zmqremoteapi_client import RemoteAPIClient
import time

def move_smoothly_to_pose(sim_handle, target_obj, goal_pose, duration):
    """
    Bir objeyi mevcut pozisyonundan hedef pozisyonuna belirli bir sürede akıcı şekilde taşır.
    """
    print(f"Akıcı hareket başlatılıyor... Süre: {duration} saniye")
    start_pose = sim_handle.getObjectPose(target_obj, -1)
    
    steps = int(duration / 0.02)
    if steps == 0:
        steps = 1

    for i in range(steps + 1):
        alpha = i / steps
        intermediate_pose = []
        for j in range(len(start_pose)):
            intermediate_pose.append(start_pose[j] + (goal_pose[j] - start_pose[j]) * alpha)
            
        sim_handle.setObjectPose(target_obj, -1, intermediate_pose)
        time.sleep(0.02)
    print("Hareket tamamlandı.")


# --- Bağlantı ve Obje Tanımlamaları ---
client = RemoteAPIClient('localhost', 23000)
sim = client.getObject('sim')

# Obje yolları sahne hiyerarşisine göre güncellendi.
staubli = sim.getObject('/staubli_tx90_super')
ik_target = sim.getObject('/staubli_tx90_super/target')
# Gripper script'inin tam ve doğru yolu hiyerarşiden alındı.
gripper_script = sim.getObject('/staubli_tx90_super/ ... /vacuum_gripper_script')
spawned_cube = sim.getObject('/Spawn_cuboid/Cuboid')

print("Bağlantı tamamlandı. Sistem hazir.")

# --- Simülasyon Başlatma ---
sim.startSimulation()
time.sleep(1)

# --- Sensör Bekleme Döngüsü ---
print("Sensör tetiklenmesi bekleniyor...")
while True:
    result, dist, point, detectedObj, normal = sim.readProximitySensor(sensor)
    if result > 0 and detectedObj == spawned_cube:
        print("Sensör sinyali algılandı. Robot operasyona başlıyor.")
        break
    time.sleep(0.05)

# --- GÖREV: KUTUYU AL (PICK) ---
box_position = sim.getObjectPosition(spawned_cube, -1)
box_orientation = [0.0, 1.0, 0.0, 0.0]

# 1) Küpün biraz üstüne git (15 cm yukarıda)
above_box_pose = box_position + box_orientation
above_box_pose[2] += 0.15
print("Adım 1: Kutunun üzerine gidiliyor...")
move_smoothly_to_pose(sim, ik_target, above_box_pose, 2.5)

# 2) Küpü almak için alçal
at_box_pose = box_position + box_orientation
at_box_pose[2] += 0.01
print("Adım 2: Kutuyu almak için alçalınıyor...")
move_smoothly_to_pose(sim, ik_target, at_box_pose, 1.5)

# 3) Gripper'ı çalıştır
print("Adım 3: Vakum aktive ediliyor.")
sim.callScriptFunction('activate', gripper_script)
time.sleep(1)

# 4) Kutuyla birlikte yukarı kalk
print("Adım 4: Kutuyla birlikte yukarı kalkılıyor...")
move_smoothly_to_pose(sim, ik_target, above_box_pose, 1.5)

# --- GÖREV: KUTUYU BIRAK (PLACE) ---
place_pose = [-1.5, -0.4, 0.25, 0.0, 1.0, 0.0, 0.0]

# 5) Bırakma noktasına git
print("Adım 5: Bırakma noktasına gidiliyor...")
move_smoothly_to_pose(sim, ik_target, place_pose, 3.0)

# 6) Gripper'ı durdur
print("Adım 6: Vakum durduruluyor.")
sim.callScriptFunction('deactivate', gripper_script)
time.sleep(1)

# --- Görev Sonu ---
print("Görev başarıyla tamamlandı.")
time.sleep(3)
sim.stopSimulation()