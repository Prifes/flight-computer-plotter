import numpy as np
import matplotlib.pyplot as plt
import utils
import os

# Default print to separate console outputs
print(" ")

# Specify the name of the input file in the Data folder
input = "20250808_data.txt"

# Refine the input if it hasn't been done yet by removing junk lines
input_file = "Data/" + input
refined_file = "Data/Refined/" + input
if not os.path.exists(refined_file):
    with open(input_file, "r") as in_file:
        with open(refined_file, "w") as ref_file:
            for line in in_file:
                values = line.strip().split(',')
                try:
                    int(values[0])
                except:
                    continue
                else:
                    ref_file.write(line)

# Look for state changes
with open(refined_file, "r") as ref_file:
    for line in ref_file:
        values = line.strip().split(',')
        if len(values) == 3 and values[1] == "STATE" and values[2] == "THRUSTING":
            liftoff = float(values[0]) / 100000
            print(f"Liftoff at {liftoff}")
        if len(values) == 3 and values[1] == "STATE" and values[2] == "FALLING":
            apogee = float(values[0]) / 100000 - liftoff
            print(f"Apogee at T+{apogee}")
        if len(values) == 3 and values[1] == "STATE" and values[2] == "LANDED":
            landing = float(values[0]) / 100000 - liftoff
            print(f"Landed at T+{landing}")


# Acquire data
altitude_time_baro, altitude_data_baro = [], []
altitude_time_env, altitude_data_env = [], []
acc_time, acc_x, acc_y, acc_z = [], [], [], []
gyro_time, gyro_x, gyro_y, gyro_z = [], [], [], []
mag_time, mag_x, mag_y, mag_z = [], [], [], []
with open(refined_file) as f:
    for line in f:
        values = line.strip().split(',')
        if len(values) < 2:
            continue
        timestamp = float(values[0])/100000 - liftoff
        if timestamp < - 1:
            continue
        if timestamp > 85: # Hardcoded landing time
            break
        
        # MS561101BA03
        if len(values) == 4 and values[1] == "BAROMETER":
            if float(values[2]) < 60000:
                continue
            altitude_time_baro.append(timestamp)
            altitude_data_baro.append(utils.altitude_from_pressure(float(values[2]),float(values[3])))
    
        # BME280
        if len(values) == 5 and values[1] == "ENVIRONMENT":
            if float(values[2]) < 60000:
                continue
            altitude_time_env.append(timestamp)
            altitude_data_env.append(utils.altitude_from_pressure(float(values[2]),float(values[3])))
            
        # BMI088
        if len(values) == 8 and values[1] == "IMU":
            acc_time.append(timestamp)
            acc_x.append(float(values[2])/9.81)
            acc_y.append(float(values[3])/9.81)
            acc_z.append(float(values[4])/9.81)
            gyro_time.append(timestamp)
            gyro_x.append(float(values[5]))
            gyro_y.append(float(values[6]))
            gyro_z.append(float(values[7]))
            
        # MMC5983MA
        if len(values) == 5 and values[1] == "MAGNETOMETER":
            mag_time.append(timestamp)
            mag_x.append(float(values[2]))
            mag_y.append(float(values[3]))
            mag_z.append(float(values[4]))
            
# Plots for the entire flight =============================================
plt.plot(altitude_time_baro, altitude_data_baro, label="MS561101")
plt.plot(altitude_time_env, altitude_data_env, label="BME280")
plt.title("Altitude ASL")
plt.xlabel("Time [s]")
plt.ylabel("Altitude [m]")
plt.grid(True)
plt.legend()
plt.savefig("Exports/Full_AltitudeASL.png", dpi=500)
plt.close()

plt.plot(acc_time, acc_x, label="acc_x")
plt.plot(acc_time, acc_y, label="acc_y")
plt.plot(acc_time, acc_z, label="acc_z")
plt.title("Accelerometer")
plt.xlabel("Time [s]")
plt.ylabel("Accelaration [G]")
plt.grid(True)
plt.legend()
plt.savefig("Exports/Full_Accelerometer.png", dpi=500)
plt.close()

plt.plot(gyro_time, gyro_x, label="gyro_x")
plt.plot(gyro_time, gyro_y, label="gyro_y")
plt.plot(gyro_time, gyro_z, label="gyro_z")
plt.title("Gyroscope")
plt.xlabel("Time [s]")
plt.ylabel("Rotation rate [°/s]")
plt.grid(True)
plt.legend()
plt.savefig("Exports/Full_Gyroscope.png", dpi=500)
plt.close()

plt.plot(mag_time, mag_x, label="mag_x")
plt.plot(mag_time, mag_y, label="mag_y")
plt.plot(mag_time, mag_z, label="mag_z")
plt.title("Magnetometer")
plt.xlabel("Time [s]")
plt.ylabel("Magnetic field strenght [mG]")
plt.grid(True)
plt.legend()
plt.savefig("Exports/Full_Magnetometer.png", dpi=500)
plt.close()

vvel_time_baro, vvel_data_baro = [], []
vvel_time_env, vvel_data_env = [], []
for i in range(1, len(altitude_time_baro)):
    vvel_time_baro.append(altitude_time_baro[i])
    vvel_data_baro.append((altitude_data_baro[i] - altitude_data_baro[i-1]) / (altitude_time_baro[i] - altitude_time_baro[i-1]))
for i in range(1, len(altitude_time_env)):
    vvel_time_env.append(altitude_time_env[i])
    vvel_data_env.append((altitude_data_env[i] - altitude_data_env[i-1]) / (altitude_time_env[i] - altitude_time_env[i-1]))
# plt.plot(vvel_time_baro, vvel_data_baro, label="From MS561101")
plt.plot(vvel_time_env, vvel_data_env, label="From BME280")
plt.title("Vertical Velocity")
plt.xlabel("Time [s]")
plt.ylabel("Velocity [m/s]")
plt.grid(True)
plt.legend()
plt.savefig("Exports/Full_VerticalVelocity.png", dpi=500)
# plt.show()
plt.close()

# Plots at Liftoff ========================================================
liftoff_altitude_time_baro, liftoff_altitude_data_baro = [], []
liftoff_altitude_time_env, liftoff_altitude_data_env = [], []
for i in range(len(altitude_time_baro)):
    if altitude_time_baro[i] > - 0.25 and altitude_time_baro[i] < 3:
        liftoff_altitude_time_baro.append(altitude_time_baro[i])
        liftoff_altitude_data_baro.append(altitude_data_baro[i])
for i in range(len(altitude_time_env)):
    if altitude_time_env[i] > - 0.25 and altitude_time_env[i] < 3:
        liftoff_altitude_time_env.append(altitude_time_env[i])
        liftoff_altitude_data_env.append(altitude_data_env[i])
plt.plot(liftoff_altitude_time_baro, liftoff_altitude_data_baro, label="MS561101")
plt.plot(liftoff_altitude_time_env, liftoff_altitude_data_env, label="BME280")
plt.title("Altitude ASL at Liftoff")
plt.xlabel("Time [s]")
plt.ylabel("Altitude [m]")
plt.grid(True)
plt.legend()
plt.savefig("Exports/Liftoff_AltitudeASL.png", dpi=500)
# plt.show()
plt.close()

liftoff_vvel_time_baro, liftoff_vvel_data_baro = [], []
liftoff_vvel_time_env, liftoff_vvel_data_env = [], []
for i in range(len(vvel_time_baro)):
    if vvel_time_baro[i] > - 0.25 and vvel_time_baro[i] < 3:
        liftoff_vvel_time_baro.append(vvel_time_baro[i])
        liftoff_vvel_data_baro.append(vvel_data_baro[i])
for i in range(len(vvel_time_env)):
    if vvel_time_env[i] > - 0.25 and vvel_time_env[i] < 3:
        liftoff_vvel_time_env.append(vvel_time_env[i])
        liftoff_vvel_data_env.append(vvel_data_env[i])
# plt.plot(liftoff_vvel_time_baro, liftoff_vvel_data_baro, label="From MS561101")
plt.plot(liftoff_vvel_time_env, liftoff_vvel_data_env, label="From BME280")
plt.title("Vertical velocity at Liftoff")
plt.xlabel("Time [s]")
plt.ylabel("Velocity [m/s]")
plt.grid(True)
plt.legend()
plt.savefig("Exports/Liftoff_VerticalVelocity.png", dpi=500)
# plt.show()
plt.close()

liftoff_acc_time, liftoff_acc_x, liftoff_acc_y, liftoff_acc_z = [], [], [], []
for i in range(len(acc_time)):
    if acc_time[i] > - 0.25 and acc_time[i] < 3:
        liftoff_acc_time.append(acc_time[i])
        liftoff_acc_x.append(acc_x[i])
        liftoff_acc_y.append(acc_y[i])
        liftoff_acc_z.append(acc_z[i])
plt.plot(liftoff_acc_time, liftoff_acc_x, label="acc_x")
plt.plot(liftoff_acc_time, liftoff_acc_y, label="acc_y")
plt.plot(liftoff_acc_time, liftoff_acc_z, label="acc_z")
plt.title("Accelerometer at Liftoff")
plt.xlabel("Time [s]")
plt.ylabel("Accelaration [G]")
plt.grid(True)
plt.legend()
plt.savefig("Exports/Liftoff_Accelerometer.png", dpi=500)
# plt.show()
plt.close()

# Plots at Parachute Opening ==============================================
apogee_altitude_time_baro, apogee_altitude_data_baro = [], []
apogee_altitude_time_env, apogee_altitude_data_env = [], []
for i in range(len(altitude_time_baro)):
    if altitude_time_baro[i] > apogee and altitude_time_baro[i] < apogee + 15:
        apogee_altitude_time_baro.append(altitude_time_baro[i])
        apogee_altitude_data_baro.append(altitude_data_baro[i])
for i in range(len(altitude_time_env)):
    if altitude_time_env[i] > apogee and altitude_time_env[i] < apogee + 15:
        apogee_altitude_time_env.append(altitude_time_env[i])
        apogee_altitude_data_env.append(altitude_data_env[i])
plt.plot(apogee_altitude_time_baro, apogee_altitude_data_baro, label="MS561101")
plt.plot(apogee_altitude_time_env, apogee_altitude_data_env, label="BME280")
plt.title("Altitude ASL at Apogee")
plt.xlabel("Time [s]")
plt.ylabel("Altitude [m]")
plt.grid(True)
plt.legend()
plt.savefig("Exports/Apogee_AltitudeASL.png", dpi=500)
# plt.show()
plt.close()

apogee_vvel_time_baro, apogee_vvel_data_baro = [], []
apogee_vvel_time_env, apogee_vvel_data_env = [], []
for i in range(len(vvel_time_baro)):
    if vvel_time_baro[i] > apogee and vvel_time_baro[i] < apogee + 15:
        apogee_vvel_time_baro.append(vvel_time_baro[i])
        apogee_vvel_data_baro.append(vvel_data_baro[i])
for i in range(len(vvel_time_env)):
    if vvel_time_env[i] > apogee and vvel_time_env[i] < apogee + 15:
        apogee_vvel_time_env.append(vvel_time_env[i])
        apogee_vvel_data_env.append(vvel_data_env[i])
# plt.plot(apogee_vvel_time_baro, apogee_vvel_data_baro, label="From MS561101")
plt.plot(apogee_vvel_time_env, apogee_vvel_data_env, label="From BME280")
plt.title("Vertical velocity at Apogee")
plt.xlabel("Time [s]")
plt.ylabel("Velocity [m/s]")
plt.grid(True)
plt.legend()
plt.savefig("Exports/Apogee_VerticalVelocity.png", dpi=500)
# plt.show()
plt.close()

apogee_acc_time, apogee_acc_x, apogee_acc_y, apogee_acc_z = [], [], [], []
for i in range(len(acc_time)):
    if acc_time[i] > apogee and acc_time[i] < apogee + 15:
        apogee_acc_time.append(acc_time[i])
        apogee_acc_x.append(acc_x[i])
        apogee_acc_y.append(acc_y[i])
        apogee_acc_z.append(acc_z[i])
plt.plot(apogee_acc_time, apogee_acc_x, label="acc_x")
plt.plot(apogee_acc_time, apogee_acc_y, label="acc_y")
plt.plot(apogee_acc_time, apogee_acc_z, label="acc_z")
plt.title("Accelerometer at Apogee")
plt.xlabel("Time [s]")
plt.ylabel("Accelaration [G]")
plt.grid(True)
plt.legend()
plt.savefig("Exports/Apogee_Accelerometer.png", dpi=500)
# plt.show()
plt.close()

# Trim down to landing ====================================================
landing_altitude_time_baro, landing_altitude_data_baro = [], []
landing_altitude_time_env, landing_altitude_data_env = [], []
for i in range(len(altitude_time_baro)):
    if altitude_time_baro[i] > 80 and altitude_time_baro[i] < 95:
        landing_altitude_time_baro.append(altitude_time_baro[i])
        landing_altitude_data_baro.append(altitude_data_baro[i])
for i in range(len(altitude_time_env)):
    if altitude_time_env[i] > 80 and altitude_time_env[i] < 95:
        landing_altitude_time_env.append(altitude_time_env[i])
        landing_altitude_data_env.append(altitude_data_env[i])
plt.plot(landing_altitude_time_baro, landing_altitude_data_baro, label="MS561101")
plt.plot(landing_altitude_time_env, landing_altitude_data_env, label="BME280")
plt.title("Altitude ASL at Landing")
plt.xlabel("Time [s]")
plt.ylabel("Altitude [m]")
plt.grid(True)
plt.legend()
plt.savefig("Exports/Landing_AltitudeASL.png", dpi=500)
# plt.show()
plt.close()

landing_vvel_time_baro, landing_vvel_data_baro = [], []
landing_vvel_time_env, landing_vvel_data_env = [], []
for i in range(len(vvel_time_baro)):
    if vvel_time_baro[i] > 80 and vvel_time_baro[i] < 95:
        landing_vvel_time_baro.append(vvel_time_baro[i])
        landing_vvel_data_baro.append(vvel_data_baro[i])
for i in range(len(vvel_time_env)):
    if vvel_time_env[i] > 80 and vvel_time_env[i] < 95:
        landing_vvel_time_env.append(vvel_time_env[i])
        landing_vvel_data_env.append(vvel_data_env[i])
# plt.plot(landing_vvel_time_baro, landing_vvel_data_baro, label="From MS561101")
plt.plot(landing_vvel_time_env, landing_vvel_data_env, label="From BME280")
plt.title("Vertical Velocity at Landing")
plt.xlabel("Time [s]")
plt.ylabel("Velocity [m/s]")
plt.grid(True)
plt.legend()
plt.savefig("Exports/Landing_VerticalVelocity.png", dpi=500)
# plt.show()
plt.close()

landing_acc_time, landing_acc_x, landing_acc_y, landing_acc_z = [], [], [], []
for i in range(len(acc_time)):
    if acc_time[i] > 80 and acc_time[i] < 95:
        landing_acc_time.append(acc_time[i])
        landing_acc_x.append(acc_x[i])
        landing_acc_y.append(acc_y[i])
        landing_acc_z.append(acc_z[i])
plt.plot(landing_acc_time, landing_acc_x, label="acc_x")
plt.plot(landing_acc_time, landing_acc_y, label="acc_y")
plt.plot(landing_acc_time, landing_acc_z, label="acc_z")
plt.title("Accelerometer at Landing")
plt.xlabel("Time [s]")
plt.ylabel("Accelaration [G]")
plt.grid(True)
plt.legend()
plt.savefig("Exports/Landing_Accelerometer.png", dpi=500)
# plt.show()
plt.close()