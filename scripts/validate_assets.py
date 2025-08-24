#!/usr/bin/env python3
"""
Game Asset Validation Script

Validates asset files against the naming conventions defined in game_asset_conventions.md
Checks for proper naming patterns, folder placement, and file extensions.
"""

import os
import re
import json
from pathlib import Path
from typing import List, Dict, Tuple, Optional

# Configuration based on game_asset_conventions.md
CATEGORY_PREFIXES = {
    'ui': 'Images/UI',
    'char': 'Images/Characters',
    'env': 'Images/Environments',
    'fx': 'Images/Effects',
    'item': 'Images/Items',
    'tex': 'Images/Textures',
    'mus': 'Audio/Music',
    'sfx': 'Audio/SFX',
    'vo': 'Audio/Voice',
    'loop': 'Audio/Loops'
}

APPROVED_EXTENSIONS = {
    'images': ['.png', '.jpg', '.jpeg', '.tga', '.psd'],
    'audio': ['.wav', '.ogg', '.mp3', '.flac'],
    'video': ['.mp4', '.mov', '.avi']
}

SIZE_INDICATORS = ['_xs', '_sm', '_md', '_lg', '_xl']
STATE_VARIANTS = ['_idle', '_active', '_hover', '_disabled', '_damaged', '_alt']

# Naming pattern: [category]_[subcategory]_[descriptor]_[variant]_[size]_[version].[extension]
NAMING_PATTERN = re.compile(
    r'^([a-z]+)_([a-z0-9]+)_([a-z0-9_]+?)(?:_([a-z]+))?(?:_(xs|sm|md|lg|xl))?(?:_(v\d{2,}))?\.([a-z0-9]+)$'
)

class AssetValidator:
    def __init__(self, base_path: str = '../'):
        self.base_path = Path(base_path).resolve()
        self.errors = []
        self.warnings = []
        self.validated_files = []
        
    def validate_filename(self, filename: str) -> Tuple[bool, List[str]]:
        """Validate a filename against naming conventions."""
        issues = []
        
        # Check length
        if len(filename) > 64:
            issues.append(f"Filename too long ({len(filename)} > 64 characters)")
            
        # Check for invalid characters
        if not re.match(r'^[a-z0-9_\.]+$', filename):
            issues.append("Contains invalid characters (use only lowercase, numbers, underscores, dots)")
            
        # Check naming pattern
        match = NAMING_PATTERN.match(filename)
        if not match:
            issues.append("Does not follow naming pattern: [category]_[subcategory]_[descriptor]_[variant]_[size]_[version].[ext]")
            return False, issues
            
        category, subcategory, descriptor, variant, size, version, extension = match.groups()
        
        # Validate category prefix
        if category not in CATEGORY_PREFIXES:
            issues.append(f"Invalid category prefix '{category}'. Valid prefixes: {list(CATEGORY_PREFIXES.keys())}")
            
        # Validate extension
        ext_with_dot = f'.{extension}'
        valid_ext = False
        for ext_category, extensions in APPROVED_EXTENSIONS.items():
            if ext_with_dot in extensions:
                valid_ext = True
                break
        if not valid_ext:
            issues.append(f"Invalid extension '.{extension}'. Valid extensions: {[ext for exts in APPROVED_EXTENSIONS.values() for ext in exts]}")
            
        # Check version format
        if version and not re.match(r'^v\d{2,}$', version):
            issues.append("Version must be in format 'v01', 'v02', etc. (zero-padded)")
            
        return len(issues) == 0, issues
        
    def validate_folder_placement(self, file_path: Path) -> Tuple[bool, List[str]]:
        """Validate that file is in correct folder based on category prefix."""
        issues = []
        filename = file_path.name
        
        # Extract category from filename
        match = re.match(r'^([a-z]+)_', filename)
        if not match:
            issues.append("Cannot determine category from filename")
            return False, issues
            
        category = match.group(1)
        if category not in CATEGORY_PREFIXES:
            issues.append(f"Unknown category '{category}'")
            return False, issues
            
        expected_folder = CATEGORY_PREFIXES[category]
        
        # Get relative path from base
        try:
            rel_path = file_path.relative_to(self.base_path)
            current_folder = str(rel_path.parent)
            
            # Check if file is in correct folder or subfolder
            if not current_folder.startswith(expected_folder):
                issues.append(f"File should be in '{expected_folder}/' folder or subfolder, but is in '{current_folder}/'")
                return False, issues
                
        except ValueError:
            issues.append("File is outside the project directory")
            return False, issues
            
        return True, issues
        
    def scan_assets(self) -> None:
        """Scan all asset files and validate them."""
        print(f"Scanning assets in: {self.base_path}")
        print("=" * 60)
        
        # Define patterns to match asset files
        asset_patterns = [
            '**/*.png', '**/*.jpg', '**/*.jpeg', '**/*.tga',
            '**/*.wav', '**/*.ogg', '**/*.mp3', '**/*.flac',
            '**/*.mp4', '**/*.mov', '**/*.avi'
        ]
        
        total_files = 0
        valid_files = 0
        
        for pattern in asset_patterns:
            for file_path in self.base_path.glob(pattern):
                # Skip hidden files and archive folders
                if any(part.startswith('.') or part == 'Archive' for part in file_path.parts):
                    continue
                    
                total_files += 1
                filename = file_path.name
                rel_path = file_path.relative_to(self.base_path)
                
                print(f"Validating: {rel_path}")
                
                # Validate filename
                filename_valid, filename_issues = self.validate_filename(filename)
                
                # Validate folder placement
                placement_valid, placement_issues = self.validate_folder_placement(file_path)
                
                all_issues = filename_issues + placement_issues
                
                if filename_valid and placement_valid:
                    valid_files += 1
                    self.validated_files.append(str(rel_path))
                    print(f"  ✅ VALID")
                else:
                    self.errors.append({
                        'file': str(rel_path),
                        'issues': all_issues
                    })
                    print(f"  ❌ INVALID:")
                    for issue in all_issues:
                        print(f"    - {issue}")
                        
                print()
        
        # Summary
        print("=" * 60)
        print("VALIDATION SUMMARY")
        print("=" * 60)
        print(f"Total files scanned: {total_files}")
        print(f"Valid files: {valid_files}")
        print(f"Invalid files: {len(self.errors)}")
        
        if self.errors:
            print("\nERRORS FOUND:")
            print("-" * 40)
            for error in self.errors:
                print(f"\n📁 {error['file']}")
                for issue in error['issues']:
                    print(f"   ❌ {issue}")
                    
            # Suggest corrections
            print("\nSUGGESTED CORRECTIONS:")
            print("-" * 40)
            for error in self.errors:
                filename = Path(error['file']).name
                suggested = self.suggest_correction(filename)
                if suggested != filename:
                    print(f"  {filename} → {suggested}")
        else:
            print("\n🎉 All assets follow naming conventions!")
            
    def suggest_correction(self, filename: str) -> str:
        """Suggest a corrected filename based on common issues."""
        corrected = filename.lower()
        
        # Replace spaces with underscores
        corrected = re.sub(r'\s+', '_', corrected)
        
        # Remove special characters except underscores and dots
        corrected = re.sub(r'[^a-z0-9_\.]', '', corrected)
        
        # Fix version numbers
        corrected = re.sub(r'_v(\d)\.', r'_v0\1.', corrected)
        corrected = re.sub(r'_v(\d)_', r'_v0\1_', corrected)
        
        # Remove duplicate underscores
        corrected = re.sub(r'_{2,}', '_', corrected)
        
        return corrected
        
    def export_report(self, output_file: str = 'asset_validation_report.json') -> None:
        """Export validation results to JSON file."""
        from datetime import datetime
        report = {
            'timestamp': datetime.now().isoformat(),
            'base_path': str(self.base_path),
            'total_files': len(self.validated_files) + len(self.errors),
            'valid_files': len(self.validated_files),
            'invalid_files': len(self.errors),
            'errors': self.errors,
            'valid_files_list': self.validated_files
        }
        
        with open(output_file, 'w') as f:
            json.dump(report, f, indent=2)
        print(f"\n📄 Detailed report saved to: {output_file}")

def main():
    """Main entry point for the validation script."""
    import sys
    
    # Allow custom base path
    base_path = sys.argv[1] if len(sys.argv) > 1 else '../'
    
    validator = AssetValidator(base_path)
    validator.scan_assets()
    
    # Export detailed report
    validator.export_report()
    
    # Exit with error code if validation failed
    if validator.errors:
        sys.exit(1)
    else:
        sys.exit(0)

if __name__ == '__main__':
    main()
