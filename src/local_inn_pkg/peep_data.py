import numpy as np

def peek_raw_head(file_path, num_entries=50):
    # 1. Load the data
    data = np.load(file_path, allow_pickle=True)
    
    # 2. Unpack the main dictionary
    main_key = data.files[0]
    record = data[main_key].item()
    
    print(f"--- PEAKING AT TOP {num_entries} ENTRIES OF {file_path} ---")
    
    # 3. Iterate through keys and show the "Raw" look
    for key in record.keys():
        raw_list = record[key]
        
        print(f"\nKEY: '{key}'")
        print(f"Total points in file: {len(raw_list)}")
        
        # Show the first few raw entries
        for i in range(min(num_entries, len(raw_list))):
            entry = raw_list[i]
            
            # If it's a LiDAR scan (a list of 270+ numbers), just show the first 5 beams
            if isinstance(entry, (list, np.ndarray)) and len(entry) > 10:
                short_view = list(entry[:50])
                print(f"  [{i}] {short_view} ... (plus {len(entry)-50} more beams)")
            else:
                print(f"  [{i}] {entry}")

# Run it
peek_raw_head('pf_record.npz')
