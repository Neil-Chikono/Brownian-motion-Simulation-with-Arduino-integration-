import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import serial
import time 


#initalising varibles

particles = 10000
steps = 1000

dt = 0.01

mu = 0.2
sigma = 0.5



X = np.zeros(particles)

history = [X[:100].copy()]

time_axis = [0]

current_time = 0 


theoretical_mean = 0
theoretical_variance = 0



# Connect to Arduino
arduino = serial.Serial(
    "/dev/cu.usbmodem143201",
    115200,
    timeout=1
)

time.sleep(2)


def update(frame):

    global X, current_time, mu, sigma, theoretical_mean, theoretical_variance

    if arduino.in_waiting > 0:
        data = arduino.readline().decode("utf-8").strip()

        values = data.split(",")

        try:
            pot1 = int(values[0])
            pot2 = int(values[1])

            mu = np.interp(pot1, [0, 1023], [-1.0, 1.0])
            sigma = np.interp(pot2, [0, 1023], [0, 2.0])

        except (ValueError, IndexError):
            pass

    z = np.random.normal(0, 1, particles)

    dx = mu * dt + sigma * np.sqrt(dt) * z

    

    #contains all the current postions of all 10,000 particles 

    X += dx  

    #mean averages for monte carlo

    mean = np.mean(X)

    variance = np.var(X)

    std = np.std(X)

    current_time += dt


    theoretical_mean += mu * dt
    theoretical_variance += sigma**2 * dt

    time_axis.append(current_time)


    #histroy contains the postion all the trajectories of the first 100 particles

    history.append(X[:100].copy())

    if len(history) > 1000:
        history.pop(0)
        time_axis.pop(0)

    postions = np.array(history)


    for i, line in enumerate(lines):
        line.set_data(time_axis, postions[:, i])

    ax.set_xlim(
    max(0, current_time - 1000 * dt),
    max(1000 * dt, current_time)
)
    
    #update text display
    stats_text.set_text(
        f"Mean: {mean:.4f} | "
        f"Variance: {variance:.4f} | "
        f"STD: {std:.4f} | "
        f"Theoretical Mean: {theoretical_mean:.4f} | "
        f"Theoretical Variance: {theoretical_variance:.4f} | "
)
         

    return lines + [stats_text]



#animation 

fig, ax = plt.subplots(figsize=(10, 6)) 
ax.set_xlim(0, steps * dt)
ax.set_ylim(-20, 20)

ax.set_title("Interactive Brownian Motion")
ax.set_xlabel("Time")
ax.set_ylabel("Particle Position")

# my calculations for mean, var, std etc

fig.subplots_adjust(bottom=0.20)

stats_text = fig.text(
    0.5, 0.05, "",
    ha="center",
    fontsize=12
)


#trajectories 


lines = []

for i in range(100):
    line, = ax.plot([], [], alpha=0.3, linewidth=0.8)
    lines.append(line)



ani = FuncAnimation(
    fig,
    update,
    interval=50,
    cache_frame_data=False
)

plt.show()
