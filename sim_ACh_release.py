import numpy as np
from scipy.ndimage import gaussian_filter
import tifffile

# Create a 512x512 array filled with zeros
grid_size = 512
concentration = np.zeros((grid_size, grid_size))

# Create a list to store all time steps
all_frames = []

# Add 5 seconds of baseline (all zeros)
baseline_frames = 5  # 5 seconds of baseline
for step in range(baseline_frames):
    # Save baseline frame (all zeros)
    all_frames.append(concentration.copy())
    print(f"Baseline {step+1}: Max concentration = {np.max(concentration):.2f} mM")

# Randomly select 10000 release sites
num_sites = 100000
release_sites_x = np.random.randint(0, grid_size, num_sites)
release_sites_y = np.random.randint(0, grid_size, num_sites)

# Set concentration at release sites (10 mM) after baseline period
for x, y in zip(release_sites_x, release_sites_y):
    concentration[x, y] = 10.0  # 10 mM

# Save the frame immediately after release
all_frames.append(concentration.copy())
print(f"Release: Max concentration = {np.max(concentration):.2f} mM")

# Function to simulate diffusion using Gaussian filter
def simulate_diffusion(concentration, sigma=1.0):
    return gaussian_filter(concentration, sigma=sigma)

# Function to simulate ACh hydrolysis by acetylcholinesterase (AChE)
def simulate_hydrolysis(concentration, rate=0.1):
    """
    Simulate ACh hydrolysis
    rate: hydrolysis rate constant (fraction of ACh hydrolyzed per time step)
    """
    # Michaelis-Menten kinetics for hydrolysis
    Km = 0.05  # mM
    Vmax = rate  # mM per time step
    
    # Calculate hydrolysis using Michaelis-Menten equation
    hydrolysis = (Vmax * concentration) / (Km + concentration)
    
    # Return concentration after hydrolysis
    return concentration - hydrolysis

# Run simulation after release
num_steps = 50  # Adjust number of time steps as needed
for step in range(num_steps):
    # Simulate diffusion
    concentration = simulate_diffusion(concentration)
    
    # Simulate hydrolysis (clearance)
    concentration = simulate_hydrolysis(concentration)
    
    # Save current frame
    all_frames.append(concentration.copy())
    
    print(f"Post-release step {step+1}: Max concentration = {np.max(concentration):.2f} mM")

# Convert list to numpy array
all_frames = np.array(all_frames)

# Save as multipage TIFF
tifffile.imwrite('ACh_diffusion_with_baseline.tiff', all_frames, photometric='minisblack')

