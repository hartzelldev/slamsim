import os
import shutil
import sys

DATA_DIR = 'data'
EVENTS_DATA_SUBDIR = os.path.join(DATA_DIR, 'events')
INCLUDES_DIR = 'includes' # New constant for includes directory
TMP_DIR = os.path.join(INCLUDES_DIR, 'tmp') # Updated TMP_DIR path
LEAGUE_LOGO_FILENAME = 'league_logo.png' # New constant for logo filename

# New constants for static site generation
STATIC_SITE_OUTPUT_DIR_NAME = 'static_export'
STATIC_SITE_ZIP_DIR_NAME = 'static_site_zips'

# List of all primary data files to be deleted. prefs.json is excluded.
DATA_FILES = [
    'belts.json', 'belt_history.json', 'divisions.json', 
    'events.json', 'news.json', 'tagteams.json', 'wrestlers.json'
]

def get_project_root():
    """Helper function to get the project's root directory."""
    return os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

def get_data_dir():
    """Returns the absolute path to the data directory, creating it if necessary."""
    if getattr(sys, "frozen", False):
        base_dir = os.path.dirname(os.path.abspath(sys.executable))
    else:
        base_dir = get_project_root()
    data_dir = os.path.join(base_dir, DATA_DIR)
    os.makedirs(data_dir, exist_ok=True)
    return data_dir

def get_data_path(*parts):
    """Returns absolute path for files/directories inside the data directory."""
    return os.path.join(get_data_dir(), *parts)

def get_includes_dir():
    """Returns the absolute path to the includes directory."""
    if getattr(sys, "frozen", False):
        base_dir = getattr(sys, "_MEIPASS", None)
        if not base_dir:
            base_dir = os.path.dirname(os.path.abspath(sys.executable))
    else:
        base_dir = get_project_root()
    return os.path.join(base_dir, INCLUDES_DIR)

def get_includes_path(*parts):
    """Returns absolute path for files/directories inside the includes directory."""
    return os.path.join(get_includes_dir(), *parts)

def get_league_logo_path():
    """Returns the full path to the league logo file."""
    return get_includes_path(LEAGUE_LOGO_FILENAME)

def delete_all_league_data():
    """Deletes all user-generated data files and directories for a complete reset."""
    # 1. Delete individual data files
    for file_name in DATA_FILES:
        file_path = get_data_path(file_name)
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except OSError as e:
                print(f"Error removing file {file_path}: {e}")

    # 2. Wipe and recreate the data/events subdirectory
    events_dir_path = get_data_path('events')
    if os.path.exists(events_dir_path):
        try:
            shutil.rmtree(events_dir_path)
            os.makedirs(events_dir_path, exist_ok=True)
        except OSError as e:
            print(f"Error clearing directory {events_dir_path}: {e}")

    # 3. Wipe and recreate the includes/tmp directory
    delete_all_temporary_files()
    
    # 4. Optionally delete the league logo if it exists (not part of core data, but good for full reset)
    logo_path = get_league_logo_path()
    if os.path.exists(logo_path):
        try:
            os.remove(logo_path)
        except OSError as e:
            print(f"Error removing league logo {logo_path}: {e}")
            
    return True

def delete_all_temporary_files():
    """Deletes all generated summary files from the temporary directory."""
    tmp_dir_path = get_includes_path('tmp')
    if os.path.exists(tmp_dir_path):
        try:
            shutil.rmtree(tmp_dir_path)
            os.makedirs(tmp_dir_path, exist_ok=True) # Recreate the empty directory, ensure parent exists
            return True
        except OSError as e:
            print(f"Error clearing directory {tmp_dir_path}: {e}")
            return False
    else:
        # If it doesn't exist, create it
        os.makedirs(tmp_dir_path, exist_ok=True) # Ensure parent 'includes' also exists
        return True

