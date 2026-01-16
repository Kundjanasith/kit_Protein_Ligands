
import os
import subprocess
import argparse
import re
from shutil import which

def check_tool(name):
    """Check whether `name` is on PATH and marked as executable."""
    return which(name) is not None

def prepare_receptor(protein_pdb_path, output_dir):
    """Converts a protein PDB to PDBQT format."""
    print(f"Preparing receptor: {protein_pdb_path}")
    if not os.path.exists(protein_pdb_path):
        print(f"Error: Protein file not found at {protein_pdb_path}")
        return None

    protein_name = os.path.basename(protein_pdb_path).replace('.pdb', '')
    receptor_pdbqt_path = os.path.join(output_dir, f"{protein_name}.pdbqt")

    # Using pdbqt conversion options for receptors
    cmd = [
        'obabel',
        protein_pdb_path,
        '-O', receptor_pdbqt_path,
        '-xr' # Add hydrogens and remove non-receptor atoms
    ]
    
    try:
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        print(f"Successfully converted {protein_pdb_path} to {receptor_pdbqt_path}")
        return receptor_pdbqt_path
    except subprocess.CalledProcessError as e:
        print(f"Error during receptor preparation for {protein_pdb_path}:")
        print(e.stderr)
        return None

def prepare_ligand(ligand_pdb_path, output_dir):
    """Converts a ligand PDB to PDBQT format."""
    print(f"Preparing ligand: {ligand_pdb_path}")
    if not os.path.exists(ligand_pdb_path):
        print(f"Error: Ligand file not found at {ligand_pdb_path}")
        return None

    ligand_name = os.path.basename(ligand_pdb_path).replace('.pdb', '')
    ligand_pdbqt_path = os.path.join(output_dir, f"{ligand_name}.pdbqt")

    cmd = [
        'obabel',
        ligand_pdb_path,
        '-O', ligand_pdbqt_path,
        '-h' # Add hydrogens
    ]

    try:
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        print(f"Successfully converted {ligand_pdb_path} to {ligand_pdbqt_path}")
        return ligand_pdbqt_path
    except subprocess.CalledProcessError as e:
        print(f"Error during ligand preparation for {ligand_pdb_path}:")
        print(e.stderr)
        return None

def run_vina(receptor_pdbqt, ligand_pdbqt, config_path, output_dir):
    """Runs AutoDock Vina docking."""
    ligand_name = os.path.basename(ligand_pdbqt).replace('.pdbqt', '')
    output_pdbqt_path = os.path.join(output_dir, f"{ligand_name}_out.pdbqt")
    log_path = os.path.join(output_dir, f"{ligand_name}_log.txt")

    print(f"Running Vina for {ligand_name}...")

    cmd = [
        'vina',
        '--receptor', receptor_pdbqt,
        '--ligand', ligand_pdbqt,
        '--config', config_path,
        '--out', output_pdbqt_path
    ]

    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        with open(log_path, 'w') as f:
            f.write(result.stdout)
        print(f"Vina docking completed for {ligand_name}.")
        return log_path
    except subprocess.CalledProcessError as e:
        print(f"Error running Vina for {ligand_name}:")
        print(e.stderr)
        # also write stdout to log for debugging
        with open(log_path, 'w') as f:
            f.write(e.stdout)
        return None

def parse_vina_log(log_path):
    """Parses the Vina log file to get the best binding affinity."""
    if not log_path or not os.path.exists(log_path):
        return None

    with open(log_path, 'r') as f:
        content = f.read()
        # Regex to find the best binding affinity
        match = re.search(r"   1\s+([-\d\.]+)", content)
        if match:
            return float(match.group(1))
    return None

def main():
    parser = argparse.ArgumentParser(description="Run AutoDock Vina on a protein and a directory of ligands.")
    parser.add_argument('--protein', required=True, help="Path to the protein PDB file.")
    parser.add_argument('--ligands_dir', required=True, help="Path to the directory containing ligand PDB files.")
    parser.add_argument('--config', required=True, help="Path to the Vina config file.")
    parser.add_argument('--output_dir', default='docking_results', help="Directory to save results.")
    
    args = parser.parse_args()

    # Check for required tools
    if not check_tool('vina'):
        print("Error: AutoDock Vina is not installed or not in your PATH.")
        return
    if not check_tool('obabel'):
        print("Error: Open Babel is not installed or not in your PATH.")
        return

    # Create output directory
    os.makedirs(args.output_dir, exist_ok=True)
    
    # Prepare receptor
    receptor_pdbqt = prepare_receptor(args.protein, args.output_dir)
    if not receptor_pdbqt:
        return

    # Process each ligand
    results = {}
    ligand_files = [f for f in os.listdir(args.ligands_dir) if f.endswith('.pdb')]

    for ligand_file in ligand_files:
        ligand_path = os.path.join(args.ligands_dir, ligand_file)
        
        # Prepare ligand
        ligand_pdbqt = prepare_ligand(ligand_path, args.output_dir)
        if not ligand_pdbqt:
            continue

        # Run Vina
        log_file = run_vina(receptor_pdbqt, ligand_pdbqt, args.config, args.output_dir)
        
        # Parse results
        binding_affinity = parse_vina_log(log_file)
        if binding_affinity is not None:
            results[ligand_file] = binding_affinity

    # Print results
    if results:
        print("\n--- Docking Results ---")
        # Sort results by binding affinity (lower is better)
        sorted_results = sorted(results.items(), key=lambda item: item[1])
        
        for ligand, affinity in sorted_results:
            print(f"{ligand}: {affinity} kcal/mol")
            
        print(f"\nBest ligand: {sorted_results[0][0]} with a binding affinity of {sorted_results[0][1]} kcal/mol.")
    else:
        print("\nNo docking results to display.")

if __name__ == "__main__":
    main()
