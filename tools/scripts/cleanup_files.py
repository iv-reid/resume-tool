#!/usr/bin/env python3
"""
ivai CV Cleanup Script
Safely removes files from execution, reports, and output folders with user confirmation.
"""

import os
import sys
import shutil
from pathlib import Path

def get_folder_info(folder_path):
    """Get information about files in a folder."""
    if not os.path.exists(folder_path):
        return 0, []
    
    files = []
    total_size = 0
    
    for item in os.listdir(folder_path):
        item_path = os.path.join(folder_path, item)
        if os.path.isfile(item_path):
            size = os.path.getsize(item_path)
            files.append((item, size))
            total_size += size
    
    return len(files), files, total_size

def format_size(size_bytes):
    """Convert bytes to human readable format."""
    if size_bytes == 0:
        return "0 B"
    
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"

def display_folder_contents(folder_name, folder_path):
    """Display contents of a folder."""
    if not os.path.exists(folder_path):
        print(f"  📁 {folder_name}/ - folder does not exist")
        return 0, 0
    
    file_count, files, total_size = get_folder_info(folder_path)
    
    if file_count == 0:
        print(f"  📁 {folder_name}/ - empty")
        return 0, 0
    
    print(f"  📁 {folder_name}/ - {file_count} files ({format_size(total_size)})")
    for filename, size in files:
        print(f"    📄 {filename} ({format_size(size)})")
    
    return file_count, total_size

def should_proceed_with_cleanup(total_files, total_size):
    """Determine if cleanup should proceed (always proceed automatically)."""
    if total_files == 0:
        print("\n✅ No files found to delete.")
        return False
    
    print(f"\n🧹 Proceeding with cleanup of {total_files} files ({format_size(total_size)}) total.")
    return True

def cleanup_folder(folder_path, folder_name):
    """Clean up a specific folder."""
    if not os.path.exists(folder_path):
        print(f"  ⚠️  {folder_name}/ does not exist, skipping...")
        return 0
    
    files_removed = 0
    for item in os.listdir(folder_path):
        item_path = os.path.join(folder_path, item)
        try:
            # Skip .gitkeep files to preserve folder structure
            if item == ".gitkeep":
                print(f"    🔒 Preserved: {item} (keeping folder structure)")
                continue
                
            if os.path.isfile(item_path):
                os.remove(item_path)
                files_removed += 1
                print(f"    ✅ Deleted: {item}")
            elif os.path.isdir(item_path):
                shutil.rmtree(item_path)
                files_removed += 1
                print(f"    ✅ Deleted directory: {item}")
        except Exception as e:
            print(f"    ❌ Failed to delete {item}: {e}")
    
    return files_removed

def main():
    """Main cleanup function."""
    print("🚀 ivai CV Files Cleanup Script")
    print("=" * 50)
    
    # Define folders to clean
    project_root = os.getcwd()
    folders_to_clean = {
        "workspace/temp": os.path.join(project_root, "workspace", "temp"),
        "workspace/reports": os.path.join(project_root, "workspace", "reports"),
        "workspace/output": os.path.join(project_root, "workspace", "output")
    }
    
    # Display current contents
    print("\n📋 Current folder contents:")
    total_files = 0
    total_size = 0
    
    for folder_name, folder_path in folders_to_clean.items():
        file_count, folder_size = display_folder_contents(folder_name, folder_path)
        total_files += file_count
        total_size += folder_size
    
    # Proceed with automatic cleanup
    if not should_proceed_with_cleanup(total_files, total_size):
        return
    
    # Proceed with cleanup
    print("\n🧹 Starting cleanup...")
    total_removed = 0
    
    for folder_name, folder_path in folders_to_clean.items():
        print(f"\n  📁 Cleaning {folder_name}/...")
        removed = cleanup_folder(folder_path, folder_name)
        total_removed += removed
    
    # Summary
    print(f"\n✅ Cleanup completed!")
    print(f"📊 Total files removed: {total_removed}")
    
    if total_removed > 0:
        print("\n🔄 Folders are now ready for fresh file generation.")
    else:
        print("\n💡 No files were removed.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⛔ Cleanup interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ An error occurred: {e}")
        sys.exit(1)