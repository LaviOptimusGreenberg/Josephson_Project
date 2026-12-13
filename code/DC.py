import pandas as pd
import matplotlib.pyplot as plt
import os
import argparse
from pathlib import Path

def save_individual_plots(file_path, save_dir):
    """
    Reads a single data file and saves three separate plot images 
    into the specified directory.
    """
    try:
        # Load the data, skipping the first line with metadata (as in original)
        df = pd.read_csv(file_path, sep='\t', skiprows=1)
        
        # Clean up column names just in case
        df.columns = df.columns.str.strip()

        # Extract the required columns
        # Ensure these column names match your .txt file headers exactly
        current = df['dI/dV Current']
        voltage = df['dI/dV Voltage']
        didv = df['dI/dV']

        # --- Plot 1: Voltage vs Current ---
        plt.figure(figsize=(8, 6))
        plt.plot(current, voltage, 'b.-', markersize=3)
        plt.xlabel('Current (A)')
        plt.ylabel('Voltage (V)')
        plt.title('Voltage vs Current')
        plt.grid(True)
        plt.tight_layout()
        plt.savefig(os.path.join(save_dir, 'voltage_vs_current.png'), dpi=300)
        plt.close() # Close figure to free memory

        # --- Plot 2: dI/dV vs Current ---
        plt.figure(figsize=(8, 6))
        plt.plot(current, didv, 'r.-', markersize=3)
        plt.xlabel('Current (A)')
        plt.ylabel('dI/dV')
        plt.title('dI/dV vs Current')
        plt.grid(True)
        plt.tight_layout()
        plt.savefig(os.path.join(save_dir, 'didv_vs_current.png'), dpi=300)
        plt.close()

        # --- Plot 3: dI/dV vs Voltage ---
        plt.figure(figsize=(8, 6))
        plt.plot(voltage, didv, 'g.-', markersize=3)
        plt.xlabel('Voltage (V)')
        plt.ylabel('dI/dV')
        plt.title('dI/dV vs Voltage')
        plt.grid(True)
        plt.tight_layout()
        plt.savefig(os.path.join(save_dir, 'didv_vs_voltage.png'), dpi=300)
        plt.close()

    except Exception as e:
        print(f"   Error processing {os.path.basename(file_path)}: {e}")

def batch_process_folder(input_folder, dest_path):
    """
    Iterates through all .txt files in input_folder and saves 
    plots into subfolders within dest_path.
    """
    # Create the main destination directory if it doesn't exist
    if not os.path.exists(dest_path):
        os.makedirs(dest_path)
        print(f"Created main destination folder: {dest_path}")

    # Filter for .txt files only
    files = [f for f in os.listdir(input_folder) if f.endswith('.txt')]
    
    if not files:
        print(f"No .txt files found in: {input_folder}")
        return

    print(f"Found {len(files)} files. Starting processing...\n")

    for filename in files:
        file_path = os.path.join(input_folder, filename)
        
        # Create a subfolder name based on the filename (removing the .txt extension)
        subfolder_name = os.path.splitext(filename)[0]
        save_dir = os.path.join(dest_path, subfolder_name)

        # Ensure the subfolder exists
        if not os.path.exists(save_dir):
            os.makedirs(save_dir)

        print(f"Processing: {filename} -> Saving to: {subfolder_name}/")
        save_individual_plots(file_path, save_dir)

    print("\nAll files have been processed successfully!")

if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description="Process DC Josephson junction measurements."
    )
    parser.add_argument(
        "input",
        nargs="?",
        type=Path,
        default=project_root / "Data" / "DC sym",
        help="Folder containing tab-separated .txt measurements",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=project_root / "Graphs" / "DC sym",
        help="Folder where generated plots will be saved",
    )
    args = parser.parse_args()

    batch_process_folder(str(args.input), str(args.output))