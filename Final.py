#!/usr/bin/env python3
"""
Final Pipeline Script

Orchestrates the complete text analysis pipeline by running:
1. Code/extract.py - Web content extraction
2. Code/analyze.py - Text analysis and metrics calculation
"""

import subprocess
import sys
from pathlib import Path


def run_script(script_path: str, script_name: str) -> bool:
    """Run a Python script and return success status."""
    print(f"\n{'='*60}")
    print(f"Running {script_name}...")
    print(f"{'='*60}")
    
    try:
        # Run the script using subprocess
        result = subprocess.run([sys.executable, script_path], 
                              capture_output=False, 
                              text=True, 
                              check=True)
        
        print(f"\n✓ {script_name} completed successfully!")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"\n✗ {script_name} failed with exit code {e.returncode}")
        return False
    except FileNotFoundError:
        print(f"\n✗ Script not found: {script_path}")
        return False
    except Exception as e:
        print(f"\n✗ Unexpected error running {script_name}: {e}")
        return False


def main():
    """Run the complete pipeline."""
    print("Text Analysis Pipeline")
    print("=" * 60)
    print("This script will run the complete text analysis pipeline:")
    print("1. Extract web content from URLs")
    print("2. Analyze extracted text for sentiment and readability")
    
    # Define script paths
    extract_script = Path("Code/extract.py")
    analyze_script = Path("Code/analyze.py")
    
    # Check if scripts exist
    if not extract_script.exists():
        print(f"\n✗ Error: {extract_script} not found!")
        return False
    
    if not analyze_script.exists():
        print(f"\n✗ Error: {analyze_script} not found!")
        return False
    
    # Run extraction script
    success = run_script(str(extract_script), "Web Content Extraction")
    if not success:
        print("\n✗ Pipeline stopped due to extraction failure.")
        return False
    
    # Run analysis script
    success = run_script(str(analyze_script), "Text Analysis")
    if not success:
        print("\n✗ Pipeline stopped due to analysis failure.")
        return False
    
    # Pipeline completed successfully
    print(f"\n{'='*60}")
    print("🎉 PIPELINE COMPLETED SUCCESSFULLY!")
    print("=" * 60)
    print("Results are available in:")
    print("- extracted_texts/ (extracted web content)")
    print("- output/ (analysis results)")
    print("- logs/ (extraction logs)")
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)