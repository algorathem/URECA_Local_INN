import numpy as np

# Load the trajectory file
data = np.load('traj_record.npz', allow_pickle=True)
print("Keys in traj_record:", data.files)

# Access the data (replace 'state' with the actual key found above)
states = data['trajectory_record']
print("Shape of states:", states.shape)