# Josephson Junction Project

Analysis and visualization of DC and microwave-frequency measurements from a Josephson junction experiment.

## Project overview

The repository contains:

- **DC measurements** in `Data/DC - +`, `Data/DC rev + -`, and `Data/DC sym`
- **AC microwave measurements** in `Data/22GHz` through `Data/30GHz`
- **Python analysis scripts** in `code/`
- **Generated plots** in `Graphs/`
- **A laboratory report** at [`Josephson_Junction.pdf`](Josephson_Junction.pdf)

The AC workflow applies Savitzky-Golay smoothing and detects Shapiro steps in differential conductance. The DC workflow produces I-V and differential conductance plots for symmetric and asymmetric current sweeps.

## Project page

A static project page is available in [`docs/index.html`](docs/index.html). It can be published with GitHub Pages by selecting **Deploy from a branch**, **main**, and `/docs` in repository Settings.

## Setup

Python 3 with `pandas`, `matplotlib`, and `scipy` is required.

```bash
python -m pip install -r requirements.txt
```

## Run the scripts

The default input and output folders are relative to the repository.

```bash
# DC symmetric sweeps
python code/DC.py

# AC measurements at 22 GHz
python code/AC.py
```

To analyze another dataset, pass an input folder and optional output folder:

```bash
python code/DC.py "Data/DC - +" --output "Graphs/DC - +"
python code/AC.py "Data/24GHz" --output "Graphs/24GHz"
```

Input files should be tab-separated text files containing at least `dI/dV Current`, `dI/dV Voltage`, and `dI/dV` columns.