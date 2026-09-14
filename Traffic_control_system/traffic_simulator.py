import time
from vpython import canvas, box, cylinder, color, vector, rate, label, local_light, sphere, compound

# ==========================================
# 1. INITIALIZE THE 3D PRESENTATION CANVAS
# ==========================================
scene = canvas(
    title="<b>Smart Traffic Controlling System (Ambulance Preemption Model)</b>",
    width=1024,
    height=600,
    center=vector(3000, 0, 0),
    background=color.gray(0.15)
)
scene.camera.pos = vector(3000, 1500, 2000)
scene.camera.axis = vector(0, -1500, -2000)

# Scale dimensions: 1 unit in VPython = 1 meter. 6km = 6000 meters.
ROAD_LENGTH = 6000
ROAD_WIDTH = 40
CROSS_POSITIONS = [2000, 4000, 6000] # Intersections at 2km, 4km, 6km

# ==========================================
# 2. GENERATE 3D ENVIRONMENT INFRASTRUCTURE
# ==========================================
# Main Straight Highway to the Hospital
main_road = box(pos=vector(ROAD_LENGTH/2, -1, 0), length=ROAD_LENGTH + 1000, height=2, width=ROAD_WIDTH, color=color.gray(0.3))

# The Hospital Destination Entity
hospital = box(pos=vector(ROAD_LENGTH + 400, 40, 0), length=200, height=80, width=150, color=color.white)
hospital_cross = box(pos=vector(ROAD_LENGTH + 400, 40, 76), length=20, height=60, width=5, color=color.red)
hospital_label = label(pos=vector(ROAD_LENGTH + 400, 100, 0), text="CITY GENERAL HOSPITAL", height=15, box=False)

# Cross Roads & Traffic Signals Setup
crossroads = []
traffic_lights = {} # Stores 3D light components

for i, x_pos in enumerate(CROSS_POSITIONS):
    # Left-to-Right Crossing Road
    cross_road = box(pos=vector(x_pos, -0.8, 0), length=ROAD_WIDTH, height=1.8, width=1000, color=color.gray(0.35))
    label(pos=vector(x_pos, 100, 200), text=f"Cross {i+1}", height=12, box=False, color=color.cyan)
    
    # Traffic Light Framework Structure (Poles)
    # Straight Road Signal Pole
    cylinder(pos=vector(x_pos - 50, 0, -30), axis=vector(0, 100, 0), radius=3, color=color.gray(0.6))
    st_box = box(pos=vector(x_pos - 50, 100, -30), length=15, height=35, width=15, color=color.black)
    
    # Left-to-Right Cross Road Signal Pole
    cylinder(pos=vector(x_pos - 30, 0, 50), axis=vector(0, 100, 0), radius=3, color=color.gray(0.6))
    cr_box = box(pos=vector(x_pos - 30, 100, 50), length=15, height=35, width=15, color=color.black)
    
    # Visual Light Emitters (Spheres)
    st_light = sphere(pos=vector(x_pos - 50, 100, -20), radius=8, color=color.green)
    cr_light = sphere(pos=vector(x_pos - 30, 100, 40), radius=8, color=color.red)
    
    traffic_lights[i+1] = {
        "straight": st_light,
        "cross": cr_light,
        "simulated_traffic": []
    }

# ==========================================
# 3. VEHICLE GENERATION ENGINE (AMBULANCE & TRAFFIC)
# ==========================================
# The Emergency Vehicle (Ambulance)
ambulance = compound([
    box(pos=vector(0, 15, 0), length=50, height=25, width=20, color=color.white),
    box(pos=vector(20, 10, 0), length=12, height=16, width=19.8, color=color.cyan), # Windshield
    cylinder(pos=vector(-15, 28, 0), axis=vector(0, 5, 0), radius=4, color=color.red) # Siren Base
])
siren_bulb = sphere(pos=vector(-15, 33, 0), radius=4, color=color.red)
amb_label = label(pos=ambulance.pos + vector(0, 60, 0), text="AMBULANCE", height=12, box=False)

# Generating Ambient Obstructive Traffic to demonstrate solutions
# Cross 1: Free Road Scenario (Condition 1)
# Cross 2: Heavy Traffic Scenario (Condition 2)
# Cross 3: Heavy Traffic Scenario (Condition 2)
for i, x_pos in enumerate(CROSS_POSITIONS):
    if i == 0:
        continue # Leave Cross 1 clear to demonstrate Condition 1
        
    # Inject heavy blocking traffic right before Cross 2 and Cross 3 on the straight road
    for d in range(150, 450, 70):
        traffic_car = box(pos=vector(x_pos - d, 8, 0), length=35, height=15, width=18, color=color.orange)
        traffic_lights[i+1]["simulated_traffic"].append(traffic_car)

# HUD/Dashboard Text for Investors
hud = label(pos=vector(3000, 400, -400), text="System Status: Initializing Journey...", height=20, color=color.yellow, box=True)

# ==========================================
# 4. REAL-TIME PRIORITY MANAGEMENT EXECUTION
# ==========================================
ambulance_x = 0
velocity = 25 # Speed configuration (meters per second)
detection_threshold = 400 # Preemption trigger zone (400 meters before crossroad)

print("🚀 Starting Smart Traffic Control System Demonstration...")

while ambulance_x < ROAD_LENGTH + 300:
    rate(60) # Frame rate execution
    
    # Advance the ambulance forward
    ambulance_x += velocity
    ambulance.pos.x = ambulance_x
    siren_bulb.pos.x = ambulance_x - 15
    amb_label.pos = ambulance.pos + vector(0, 60, 0)
    
    # Smooth dynamic camera tracking for investor visibility
    scene.center = vector(ambulance_x + 200, 0, 0)
    
    # Flash siren light animation
    siren_bulb.color = color.blue if int(time.time() * 5) % 2 == 0 else color.red
    
    # Process light sequencing algorithms for each intersection
    for step, x_pos in enumerate(CROSS_POSITIONS):
        cross_id = step + 1
        distance_to_cross = x_pos - ambulance_x
        
        # Check if the ambulance is approaching this specific crossroad within the active sensor threshold
        if 0 < distance_to_cross <= detection_threshold:
            
            if cross_id == 1:
                # CONDITION 1: Straight road is completely clear
                traffic_lights[cross_id]["straight"].color = color.green
                traffic_lights[cross_id]["cross"].color = color.red
                hud.text = f"🚨 AT CROSS 1: [Condition 1 Activated]\nRoad is free. Straight light remains GREEN.\nCrossroad forced to RED."
                
            else:
                # CONDITION 2: Traffic congestion exists ahead
                traffic_lights[cross_id]["straight"].color = color.green
                traffic_lights[cross_id]["cross"].color = color.red
                hud.text = f"🚨 AT CROSS {cross_id}: [Condition 2 Activated]\nTraffic congestion detected ahead! Clearing line...\nStraight forced to GREEN | Crossroad forced to RED."
                
                # Dynamic Traffic Displacement System: Evacuate the traffic forward to clear the lane
                for car in traffic_lights[cross_id]["simulated_traffic"]:
                    car.pos.x += velocity * 1.2 # Displace cars faster than the ambulance to open up the gridlock
                    car.color = color.green # Visual indicator that cars are safely dispersing
                    
        # Reset the intersection control algorithm to standard operations after the ambulance passes safely
        elif distance_to_cross < -50:
            traffic_lights[cross_id]["straight"].color = color.red
            traffic_lights[cross_id]["cross"].color = color.green
            
            # Remove cleared cars out of frame scope
            for car in traffic_lights[cross_id]["simulated_traffic"]:
                if car.pos.x < x_pos + 500:
                    car.pos.x += velocity * 0.5

    # Target Reached Confirmation
    if ambulance_x >= ROAD_LENGTH:
        hud.text = "🎯 SUCCESS: Destination Reached!\nAmbulance safely arrived at the Hospital\nwith zero gridlock delays."
        hud.color = color.green
        velocity = 0 # Bring vehicle to a complete stop at the ER entrance

print("🏁 Demonstration successfully concluded.")
