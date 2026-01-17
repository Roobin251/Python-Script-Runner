import os
import shutil

DATA_DIR = "data"

# Ensure data directory exists
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

def list_files():
    """Lists all files in the data directory recursively."""
    file_list = []
    for root, dirs, files in os.walk(DATA_DIR):
        for file in files:
            # Create a relative path for display/access
            rel_path = os.path.relpath(os.path.join(root, file), DATA_DIR)
            file_list.append({
                "name": file,
                "path": rel_path,
                "type": os.path.splitext(file)[1].lower() or "unknown"
            })
    return file_list

def get_file_path(filename):
    """Returns absolute path for a requested file."""
    # Security check to prevent path traversal
    safe_name = os.path.basename(filename)
    return os.path.abspath(os.path.join(DATA_DIR, safe_name))

def clean_data():
    """Removes all files in the data directory."""
    for filename in os.listdir(DATA_DIR):
        file_path = os.path.join(DATA_DIR, filename)
        try:
            if os.path.isfile(file_path) or os.path.islink(file_path):
                os.unlink(file_path)
            elif os.path.isdir(file_path):
                shutil.rmtree(file_path)
        except Exception as e:
            print(f"Failed to delete {file_path}. Reason: {e}")
