# AutoDock Vina Docking Script

This script automates the process of running molecular docking simulations using AutoDock Vina. It takes a protein PDB file and a directory of ligand PDB files, converts them to PDBQT format, performs docking, and reports the binding affinities.

## Features

*   Converts protein and ligand PDB files to PDBQT format using Open Babel.
*   Runs AutoDock Vina for multiple ligands against a single protein.
*   Parses Vina output to extract binding affinities.
*   Identifies and reports the ligand with the best (lowest) binding affinity.

## Prerequisites

Before running the script, ensure you have the following installed and accessible in your system's PATH:

1.  **Python 3:** The script is written in Python 3.
2.  **AutoDock Vina:** The `vina` executable must be available in your system's PATH.
3.  **Open Babel:** The `obabel` executable must be available in your system's PATH.

You can check if these tools are available by opening your terminal and typing `python3 --version`, `vina --version`, and `obabel --version`.

## Usage

To run the script, navigate to the root directory of your project (`kit_Protein_Ligands/`) and execute the `run_docking.py` script with the required arguments:

```bash
python src/run_docking.py \
    --protein data/2_Docking/Protein/COX2.pdb \
    --ligands_dir data/2_Docking/Ligand/ \
    --config data/2_Docking/config.txt \
    --output_dir docking_results
```

### Arguments:

*   `--protein <path_to_protein.pdb>`: **(Required)** Path to the protein PDB file.
*   `--ligands_dir <path_to_ligands_directory>`: **(Required)** Path to the directory containing ligand PDB files. The script will process all `.pdb` files found in this directory.
*   `--config <path_to_config.txt>`: **(Required)** Path to the AutoDock Vina configuration file. This file defines the docking box parameters (center and size) and other Vina settings.
*   `--output_dir <output_directory_name>`: (Optional) Name of the directory where all intermediate (PDBQT files) and final results (Vina output PDBQT, log files) will be saved. Defaults to `docking_results`.

## Input Files

### Protein PDB File

A standard Protein Data Bank (.pdb) file for your receptor.
Example: `data/2_Docking/Protein/COX2.pdb`

### Ligand PDB Files

One or more standard Protein Data Bank (.pdb) files for your ligands, located in the specified `--ligands_dir`.
Example: `data/2_Docking/Ligand/salicylcarnosine.pdb`

### Vina Configuration File (`config.txt`)

A text file specifying the docking parameters for AutoDock Vina.
**Example `data/2_Docking/config.txt` content:**

```
receptor = COA.pdbqt
ligand = O.pdbqt
out = out.pdbqt

center_x= 44.196379
center_y= 22.583440
center_z= 239.417701

size_x= 30
size_y= 30
size_z= 30

exhaustiveness = 36
```
**Note:** The `receptor`, `ligand`, and `out` parameters in the `config.txt` will be overridden by the script's arguments. The important parameters are `center_x`, `center_y`, `center_z`, `size_x`, `size_y`, `size_z`, and `exhaustiveness`.

## Output

The script will create an `output_dir` (default: `docking_results`) containing:

*   Converted PDBQT files for the protein and each ligand.
*   Vina output PDBQT files for each docked ligand (e.g., `ligand_name_out.pdbqt`).
*   Log files for each docking run (e.g., `ligand_name_log.txt`), containing detailed Vina output.

The script will also print a summary to the console, listing each ligand and its binding affinity, and highlighting the ligand with the best (most negative) binding affinity.
