#!/usr/bin/env python3
"""
Game Asset Organization Script
Analyzes and organizes files from Raw folder according to game asset conventions.
"""

import os
import shutil
import json
import re
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple, Optional

class AssetOrganizer:
    def __init__(self, base_path: str):
        self.base_path = Path(base_path)
        self.raw_path = self.base_path / "Raw"
        self.organized_path = self.base_path
        
        # Category mappings based on folder names and file content analysis
        self.category_mappings = {
            # UI Elements
            'Panel_Buttons': ('ui', 'button'),
            'Fillbars': ('ui', 'fillbar'),
            'FrameIcons': ('ui', 'icon'),
            'Icons': ('ui', 'icon'),
            'Frames': ('ui', 'frame'),
            'Screens': ('ui', 'screen'),
            
            # Game Elements
            'Ability': ('fx', 'ability'),
            'Effects': ('fx', 'particle'),
            'Currency': ('item', 'currency'),
            'Gems': ('item', 'gem'),
            'Loadout': ('item', 'equipment'),
            'TalentTrees': ('ui', 'talenttree'),
            
            # Environment
            'Skybox': ('env', 'skybox'),
            'Textures': ('tex', 'material'),
            
            # Development
            'Pallets': ('ui', 'palette'),
            'Other': ('ui', 'misc')
        }
        
        # File type specific mappings
        self.file_specific_mappings = {
            'GemSlotIcon': ('ui', 'icon'),
            'TremusTech': ('ui', 'logo'),
            'InfiniteRecursion': ('ui', 'background')
        }
        
        # Size mappings based on typical dimensions
        self.size_mappings = {
            (16, 32): 'xs',
            (32, 64): 'sm', 
            (64, 256): 'md',
            (256, 1024): 'lg',
            (1024, float('inf')): 'xl'
        }
        
        # State/variant mappings based on filename keywords
        self.variant_mappings = {
            'hover': 'hover',
            'active': 'active',
            'disabled': 'disabled',
            'pressed': 'active',
            'idle': 'idle',
            'normal': 'idle',
            'background': 'bg',
            'frame': 'frame',
            'fill': 'fill',
            'icon': 'icon',
            'button': 'btn',
            'menu': 'menu'
        }

    def analyze_file(self, file_path: Path) -> Dict:
        """Analyze a file to determine its proper category and naming."""
        relative_path = file_path.relative_to(self.raw_path)
        parent_folder = relative_path.parent.name if relative_path.parent.name != "Images" else None
        filename = file_path.stem
        extension = file_path.suffix.lower()
        
        # Determine category and subcategory
        category, subcategory = self._determine_category(parent_folder, filename)
        
        # Generate descriptor
        descriptor = self._generate_descriptor(filename, parent_folder)
        
        # Determine variant
        variant = self._determine_variant(filename)
        
        # Determine size (if image)
        size = self._determine_size(file_path)
        
        # Generate new filename
        new_filename = self._generate_filename(category, subcategory, descriptor, variant, size, extension)
        
        # Determine destination folder
        dest_folder = self._determine_destination_folder(category, subcategory)
        
        return {
            'original_path': file_path,
            'original_name': file_path.name,
            'category': category,
            'subcategory': subcategory,
            'descriptor': descriptor,
            'variant': variant,
            'size': size,
            'new_filename': new_filename,
            'destination_folder': dest_folder,
            'destination_path': self.organized_path / dest_folder / new_filename
        }

    def _determine_category(self, parent_folder: str, filename: str) -> Tuple[str, str]:
        """Determine category and subcategory from folder and filename."""
        # Check file-specific mappings first
        for key, (cat, subcat) in self.file_specific_mappings.items():
            if key.lower() in filename.lower():
                return cat, subcat
        
        # Check folder mappings
        if parent_folder and parent_folder in self.category_mappings:
            return self.category_mappings[parent_folder]
        
        # Fallback analysis based on filename keywords
        filename_lower = filename.lower()
        
        if any(word in filename_lower for word in ['button', 'menu', 'panel', 'ui']):
            return 'ui', 'button'
        elif any(word in filename_lower for word in ['icon', 'symbol']):
            return 'ui', 'icon'
        elif any(word in filename_lower for word in ['frame', 'border']):
            return 'ui', 'frame'
        elif any(word in filename_lower for word in ['ability', 'spell', 'skill']):
            return 'fx', 'ability'
        elif any(word in filename_lower for word in ['gem', 'crystal']):
            return 'item', 'gem'
        elif any(word in filename_lower for word in ['coin', 'currency', 'money']):
            return 'item', 'currency'
        elif any(word in filename_lower for word in ['texture', 'material']):
            return 'tex', 'material'
        elif any(word in filename_lower for word in ['effect', 'particle']):
            return 'fx', 'particle'
        elif any(word in filename_lower for word in ['skybox', 'sky']):
            return 'env', 'skybox'
        elif any(word in filename_lower for word in ['screen', 'loading']):
            return 'ui', 'screen'
        else:
            return 'ui', 'misc'

    def _generate_descriptor(self, filename: str, parent_folder: str) -> str:
        """Generate a clean descriptor from filename."""
        # Start with filename, remove common prefixes/suffixes
        descriptor = filename.lower()
        
        # Remove common prefixes
        prefixes = ['icon_', 'status_icon_', 'slot_', 'frame_', 'texture_', 'ability_']
        for prefix in prefixes:
            if descriptor.startswith(prefix):
                descriptor = descriptor[len(prefix):]
                break
        
        # Remove common suffixes
        suffixes = ['_icon', '_frame', '_texture', '_ability', '_set', '_button']
        for suffix in suffixes:
            if descriptor.endswith(suffix):
                descriptor = descriptor[:-len(suffix)]
                break
        
        # Clean up the descriptor
        descriptor = re.sub(r'[^a-z0-9_]', '_', descriptor)
        descriptor = re.sub(r'_+', '_', descriptor)
        descriptor = descriptor.strip('_')
        
        # Handle special cases
        if not descriptor or descriptor == '':
            if parent_folder:
                descriptor = parent_folder.lower()
            else:
                descriptor = 'unnamed'
        
        return descriptor

    def _determine_variant(self, filename: str) -> Optional[str]:
        """Determine variant from filename."""
        filename_lower = filename.lower()
        
        for keyword, variant in self.variant_mappings.items():
            if keyword in filename_lower:
                return variant
        
        # Check for numbered variants
        number_match = re.search(r'_(\d+)$', filename_lower)
        if number_match:
            return f"v{number_match.group(1).zfill(2)}"
        
        return None

    def _determine_size(self, file_path: Path) -> Optional[str]:
        """Determine size category for images."""
        if file_path.suffix.lower() not in ['.png', '.jpg', '.jpeg', '.tga', '.webp']:
            return None
        
        try:
            from PIL import Image
            with Image.open(file_path) as img:
                width, height = img.size
                max_dim = max(width, height)
                
                for (min_size, max_size), size_code in self.size_mappings.items():
                    if min_size <= max_dim < max_size:
                        return size_code
        except:
            # If we can't determine size, default to medium
            return 'md'
        
        return 'md'

    def _generate_filename(self, category: str, subcategory: str, descriptor: str, 
                          variant: Optional[str], size: Optional[str], extension: str) -> str:
        """Generate new filename following the naming convention."""
        parts = [category, subcategory, descriptor]
        
        if variant:
            parts.append(variant)
        
        if size:
            parts.append(size)
        
        # Add version if not already present
        if not any('v' in part for part in parts):
            parts.append('v01')
        
        filename = '_'.join(parts) + extension
        
        # Ensure filename is not too long
        if len(filename) > 64:
            # Truncate descriptor if needed
            excess = len(filename) - 64
            if len(descriptor) > excess:
                descriptor = descriptor[:-excess]
                parts[2] = descriptor
                filename = '_'.join(parts) + extension
        
        return filename

    def _determine_destination_folder(self, category: str, subcategory: str) -> str:
        """Determine the destination folder based on category."""
        folder_mappings = {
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
        
        base_folder = folder_mappings.get(category, 'Images/UI')
        
        # Add subcategory subfolders
        subcategory_mappings = {
            ('ui', 'button'): 'Buttons',
            ('ui', 'icon'): 'Icons', 
            ('ui', 'frame'): 'HUD',
            ('ui', 'fillbar'): 'HUD',
            ('ui', 'screen'): 'Menus',
            ('ui', 'talenttree'): 'Menus',
            ('ui', 'palette'): 'Menus',
            ('ui', 'misc'): 'Menus',
            ('ui', 'logo'): 'Menus',
            ('ui', 'background'): 'Menus',
            ('fx', 'ability'): 'Magic',
            ('fx', 'particle'): 'Particles',
            ('item', 'gem'): 'Collectibles',
            ('item', 'currency'): 'Collectibles',
            ('item', 'equipment'): 'Equipment',
            ('tex', 'material'): 'Materials',
            ('env', 'skybox'): 'Backgrounds'
        }
        
        subfolder = subcategory_mappings.get((category, subcategory), '')
        if subfolder:
            return f"{base_folder}/{subfolder}"
        
        return base_folder

    def organize_file(self, file_info: Dict, dry_run: bool = True) -> bool:
        """Organize a single file."""
        try:
            dest_path = file_info['destination_path']
            
            if not dry_run:
                # Create destination directory if it doesn't exist
                dest_path.parent.mkdir(parents=True, exist_ok=True)
                
                # Move the file
                shutil.move(str(file_info['original_path']), str(dest_path))
                
                print(f"✓ Moved: {file_info['original_name']} → {file_info['new_filename']}")
            else:
                print(f"📋 Would move: {file_info['original_name']} → {file_info['destination_folder']}/{file_info['new_filename']}")
            
            return True
        except Exception as e:
            print(f"❌ Error organizing {file_info['original_name']}: {e}")
            return False

    def scan_raw_folder(self) -> List[Dict]:
        """Scan the raw folder and analyze all files."""
        files_to_organize = []
        
        for root, dirs, files in os.walk(self.raw_path):
            for file in files:
                if file.startswith('.'):
                    continue
                
                file_path = Path(root) / file
                if file_path.suffix.lower() in ['.png', '.jpg', '.jpeg', '.tga', '.webp', '.wav', '.ogg', '.mp3']:
                    file_info = self.analyze_file(file_path)
                    files_to_organize.append(file_info)
        
        return files_to_organize

    def generate_report(self, files_to_organize: List[Dict]) -> str:
        """Generate a detailed report of the organization plan."""
        report = f"""
# Asset Organization Report
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Summary
- Total files to organize: {len(files_to_organize)}
- Categories found: {len(set(f['category'] for f in files_to_organize))}

## Files by Category:
"""
        
        # Group by category
        by_category = {}
        for file_info in files_to_organize:
            category = file_info['category']
            if category not in by_category:
                by_category[category] = []
            by_category[category].append(file_info)
        
        for category, files in by_category.items():
            report += f"\n### {category.upper()} ({len(files)} files)\n"
            for file_info in files:
                report += f"- {file_info['original_name']} → {file_info['new_filename']}\n"
                report += f"  Destination: {file_info['destination_folder']}\n"
        
        return report

def main():
    base_path = "/Users/nicholasosto/GameAssets"
    organizer = AssetOrganizer(base_path)
    
    print("🔍 Scanning Raw folder for assets...")
    files_to_organize = organizer.scan_raw_folder()
    
    print(f"📊 Found {len(files_to_organize)} files to organize")
    
    # Generate report
    report = organizer.generate_report(files_to_organize)
    report_path = Path(base_path) / "AI_VS_CODE" / "asset_organization_plan.md"
    with open(report_path, 'w') as f:
        f.write(report)
    
    print(f"📄 Organization plan saved to: {report_path}")
    
    # Ask for confirmation
    response = input("\n🤔 Do you want to proceed with organizing the files? (y/N): ")
    
    if response.lower() in ['y', 'yes']:
        print("\n🚀 Organizing files...")
        success_count = 0
        for file_info in files_to_organize:
            if organizer.organize_file(file_info, dry_run=False):
                success_count += 1
        
        print(f"\n✅ Successfully organized {success_count}/{len(files_to_organize)} files")
        
        # Update validation after organization
        print("\n🔄 Running asset validation...")
        import subprocess
        subprocess.run([
            f"{base_path}/AI_VS_CODE/.venv/bin/python",
            f"{base_path}/AI_VS_CODE/scripts/validate_assets.py"
        ])
    else:
        print("👋 Organization cancelled. You can review the plan in asset_organization_plan.md")

if __name__ == "__main__":
    main()
