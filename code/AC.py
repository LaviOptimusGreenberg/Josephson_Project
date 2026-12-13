import pandas as pd
import matplotlib.pyplot as plt
import os
import sys
import argparse
from pathlib import Path
from scipy.signal import find_peaks, savgol_filter

def analyze_and_save_plots(file_path, save_dir):
    """
    Processes a single JJ measurement: applies noise filtering, 
    detects Shapiro steps with strict criteria to avoid false positives.
    """
    try:
        # Load the data, skipping the first line with metadata
        df = pd.read_csv(file_path, sep='\t', skiprows=1)
        df.columns = df.columns.str.strip()

        # Extract required columns
        current = df['dI/dV Current']
        voltage = df['dI/dV Voltage']
        didv = df['dI/dV']

        # --- UPGRADE 1: STRONGER NOISE FILTERING ---
        # Increased window_length to 51 to aggressively smooth high-frequency noise
        # while preserving the structural "humps" of the Shapiro steps.
        didv_smooth = savgol_filter(didv, window_length=51, polyorder=3)

        # --- UPGRADE 2: STRICTER PEAK DETECTION ---
        # prominence=0.006: Ignores small wiggles that are likely just noise.
        # distance=20: Prevents marking multiple points on the same jagged peak.
        # width=5: Ensures the peak has a physical 'base' and isn't just a single-point spike.
        # height=didv_smooth.mean(): Optional—only looks for peaks above the average conductance.
        indices, _ = find_peaks(didv_smooth, 
                                prominence=0.006, 
                                distance=20, 
                                width=5)
        
        step_I = current.iloc[indices]
        step_V = voltage.iloc[indices]
        step_didv = didv_smooth[indices]

        # Common marker style
        marker_style = {'color': 'black', 'marker': 'x', 's': 100, 'zorder': 10, 'label': 'Steps'}

        # --- Plot 1: Voltage vs Current ---
        plt.figure(figsize=(8, 6))
        plt.plot(current, voltage, 'b-', alpha=0.4, label='I-V Data')
        plt.scatter(step_I, step_V, **marker_style)
        plt.xlabel('Current (A)')
        plt.ylabel('Voltage (V)')
        plt.title(f'I-V Characteristic: {os.path.basename(file_path)}')
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        plt.savefig(os.path.join(save_dir, '1_voltage_vs_current.png'), dpi=300)
        plt.close()

        # --- Plot 2: dI/dV vs Current ---
        plt.figure(figsize=(8, 6))
        plt.plot(current, didv, 'r-', alpha=0.15, label='Raw dI/dV')
        plt.plot(current, didv_smooth, 'r-', linewidth=1.5, label='Filtered')
        plt.scatter(step_I, step_didv, **marker_style)
        plt.xlabel('Current (A)')
        plt.ylabel('dI/dV (S)')
        plt.title('Differential Conductance vs Current')
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        plt.savefig(os.path.join(save_dir, '2_didv_vs_current.png'), dpi=300)
        plt.close()

        # --- Plot 3: dI/dV vs Voltage ---
        plt.figure(figsize=(8, 6))
        plt.plot(voltage, didv, 'g-', alpha=0.15)
        plt.plot(voltage, didv_smooth, 'g-', linewidth=1.5, label='Filtered')
        plt.scatter(step_V, step_didv, **marker_style)
        plt.xlabel('Voltage (V)')
        plt.ylabel('dI/dV (S)')
        plt.title('Differential Conductance vs Voltage')
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        plt.savefig(os.path.join(save_dir, '3_didv_vs_voltage.png'), dpi=300)
        plt.close()

        return len(indices)

    except Exception as e:
        print(f"   Error processing {os.path.basename(file_path)}: {e}")
        return 0

def batch_process_folder(input_folder, dest_path):
    if not os.path.exists(dest_path):
        os.makedirs(dest_path)
        print(f"Created main destination folder: {dest_path}")

    files = [f for f in os.listdir(input_folder) if f.endswith('.txt')]
    if not files:
        print(f"No .txt files found in: {input_folder}")
        return

    print(f"Found {len(files)} files. Starting processing...\n")

    for filename in files:
        file_path = os.path.join(input_folder, filename)
        subfolder_name = os.path.splitext(filename)[0]
        save_dir = os.path.join(dest_path, subfolder_name)

        if not os.path.exists(save_dir):
            os.makedirs(save_dir)

        num_steps = analyze_and_save_plots(file_path, save_dir)
        print(f"Processing: {filename} -> Found {num_steps} steps. Saved to: {subfolder_name}/")

    print("\nAll files have been processed successfully!")

if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description="Process AC (microwave-frequency) Josephson junction measurements."
    )
    parser.add_argument(
        "input",
        nargs="?",
        type=Path,
        default=project_root / "Data" / "22GHz",
        help="Folder containing tab-separated .txt measurements",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=project_root / "Graphs" / "22GHz",
        help="Folder where generated plots will be saved",
    )
    args = parser.parse_args()

    batch_process_folder(str(args.input), str(args.output))