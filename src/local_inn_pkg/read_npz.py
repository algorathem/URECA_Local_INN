import numpy as np
import matplotlib.pyplot as plt

def visualize_lidar(file_path):
    # 1. Load the data
    data = np.load(file_path, allow_pickle=True)
    record = data['scan_record'].item()
    
    # Convert list of scans to a 2D numpy array
    # Shape: (Number of Timesteps, Number of LiDAR Beams)
    scans = np.array(record['scan'])
    
    if scans.size == 0 or scans.ndim < 2:
        print(f"Error: No scan data found. Current shape: {scans.shape}")
        return

    print(f"Loaded {scans.shape[0]} scans with {scans.shape[1]} beams each.")

    # --- Plot 1: LiDAR Heatmap (Distance over Time) ---
    plt.figure(figsize=(10, 5))
    plt.imshow(scans, aspect='auto', cmap='plasma')
    plt.colorbar(label='Distance (m)')
    plt.xlabel('Laser Beam Index')
    plt.ylabel('Time (Frame Number)')
    plt.title('LiDAR Scan Intensity Map')

    # --- Plot 2: Polar Plot (The "Robot's Eye View" of the last frame) ---
    plt.figure(figsize=(8, 8))
    ax = plt.subplot(111, projection='polar')
    
    # Create angles for the beams (Assuming 360 degrees or 270 degrees)
    # Adjust np.pi * 2 if your LiDAR has a different Field of View
    angles = np.linspace(0, 2 * np.pi, scans.shape[1])
    
    # Plot the very last scan captured
    last_scan = scans[-1]
    ax.plot(angles, last_scan, color='lime', linewidth=1)
    ax.fill(angles, last_scan, alpha=0.2, color='lime')
    
    ax.set_title('Final LiDAR Scan Snapshot (Polar)')
    plt.show()

# Run it
visualize_lidar('scan_record(1).npz')