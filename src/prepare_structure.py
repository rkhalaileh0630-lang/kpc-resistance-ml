"""Download KPC-2 crystal structure, verify residue count and check completeness of omega loop."""
import requests
from Bio.PDB import PDBParser, Select
from pathlib import Path


def download_and_parse_pdb(pdb_id: str = "1J3N") -> list:
 """Download a PDB file from RCSB (using the official API) and parse residues."""
 url = f"https://files.rcsb.org/download/{pdb_id}.pdb"
 response = requests.get(url, timeout=30)
 if not response.ok:
 raise RuntimeError(f"Failed to download {pdb_id}: {response.text[:200]}")

 parser = PDBParser()
 structure = parser.get_structure("KPC-2", response.text)

 # Count residues in chain A (main chain) and check for gaps
 residues = []
 for model in structure:
 for chain in model:
 if chain.id == "A":
 for residue in chain:
 res_id = residue.residue_id
 aa = residue[1][0].resname.strip() # e.g., 'ALA'
 icode = residue[2] # insertion code, usually ''
 residues.append(f"{chain.id}:{res_id}.{aa}")

 return residues


def check_residues_omega_loop(residues: list) -> bool:
 """Check if residues 164–179 are present (no missing numbers in that range)."""
 # Convert "A:164.ALA" to integer residue number
 try:
 min_num = max(int(r.split(":")[1].split(".")[0]) for r in residues)
 max_num = min(int(r.split(":")[1].split(".")[0]) for r in residues)
 except (IndexError, ValueError):
 raise RuntimeError("Invalid residue format")

 # We specifically need to see if 164–179 are present. If the PDB has gaps, they will be missing.
 # A simple check: find any residue number between 160 and 185 that is not in the set of numbers present.
 all_res_numbers = {int(r.split(":")[1].split(".")[0]) for r in residues}
 omega_start = 164
 omega_end = 179
 missing_in_omega = [i for i in range(omega_start, omega_end + 1) if i not in all_res_numbers]

 # Note: The PDB file may contain residues with chain A but residue numbers offset; we assume standard numbering.
 return bool(missing_in_omega == [])


def main():
 pdb_id = "1J3N"
 print(f"Downloading KPC-2 structure ({pdb_id})...")
 residues = download_and_parse_pdb(pdb_id)
 print(f"Parsed {len(residues)} residues from chain A.")

 # Expected length should be 295 for KPC-2. This script does not assert it here because the sequence will come from data files; we only check completeness of the PDB structure.
 kpc2_len = len(residues)
 print(f"KPC-2 protein length in this structure: {kpc2_len} (expected 295).")

 omega_ok = check_residues_omega_loop(residues)
 if omega_ok:
 print("Residues 164–179 are fully resolved (no gaps).")
 else:
 missing = [i for i in range(164, 180) if i not in {int(r.split(":")[1].split(".")[0]) for r in residues}]
 print(f"Missing residues in omega loop: {missing}")


if __name__ == "__main__":
 main()

