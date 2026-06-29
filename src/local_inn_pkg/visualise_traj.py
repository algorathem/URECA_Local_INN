import numpy as np
import matplotlib.pyplot as plt

def visualize_trajectory(file_path):
    # 1. Load the file
    data = np.load(file_path, allow_pickle=True)
    
    # Get the top-level record (likely 'trajectory_record')
    top_key = data.files[0]
    record = data[top_key].item()
    
    # 2. Extract the 'state' data
    if 'state' not in record:
        print(f"Error: 'state' not found. Keys are: {record.keys()}")
        return
    
    # Convert list of states into a 2D NumPy array
    # If each state is [x, y, theta], state_data will be (28418, 3)
    state_data = np.vstack(record['state'][1:]) 
    
    print(f"Successfully loaded {state_data.shape[0]} points.")
    print(f"State vector size: {state_data.shape[1]} (likely [x, y, theta])")

    # 3. Plotting
    plt.figure(figsize=(10, 10))
    
    # Column 0 is X, Column 1 is Y
    x = state_data[:, 0]
    y = state_data[:, 1]
    
    plt.plot(x, y, color='blue', label='Robot Trajectory', linewidth=1.5)
    
    # Mark Start and End
    plt.scatter(x[0], y[0], color='green', s=100, label='Start (0,0?)', zorder=5)
    plt.scatter(x[-1], y[-1], color='red', s=100, marker='X', label='End', zorder=5)

    # 4. Formatting
    plt.axis('equal') # Keeps the geometry from being squashed
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.xlabel('X Position (m)')
    plt.ylabel('Y Position (m)')
    plt.title(f'Trajectory Visualization: {file_path}')
    plt.legend()
    
    plt.show()

# Run it
visualize_trajectory('data_collected_raw/local_inn_record.npz')
