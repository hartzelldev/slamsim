import json
import os
import random
import re
import string
import unicodedata
from src.system import get_data_path

def _get_list_from_data_field(data_field):
    """
    Extracts a list of items from a data field, handling both string (pipe-separated)
    and list formats. Returns an empty list if the field is None or empty.
    """
    if isinstance(data_field, list):
        return data_field
    elif isinstance(data_field, str):
        return [item.strip() for item in data_field.split('|') if item.strip()]
    return []

def _get_wrestlers_file_path():
    """Constructs the absolute path to the wrestlers data file."""
    return get_data_path('wrestlers.json')

def load_wrestlers():
    """Loads wrestler data from the JSON file and ensures 'Name' is a string."""
    file_path = _get_wrestlers_file_path()
    if not os.path.exists(file_path) or os.path.getsize(file_path) == 0:
        return []
    with open(file_path, 'r', encoding='utf-8') as f:
        wrestlers = json.load(f)
    
    # Ensure 'Name', 'Moves', 'Awards', and 'Salary' fields are always lists after loading
    for wrestler in wrestlers:
        name = wrestler.get('Name')
        if isinstance(name, list):
            wrestler['Name'] = ' '.join(name) # Join list elements into a string
        elif not isinstance(name, str):
            wrestler['Name'] = '' # Default to empty string if not list or string
        
        wrestler['Moves'] = _get_list_from_data_field(wrestler.get('Moves'))
        wrestler['Awards'] = _get_list_from_data_field(wrestler.get('Awards'))
        wrestler['Salary'] = _get_list_from_data_field(wrestler.get('Salary'))
    return wrestlers

def save_wrestlers(wrestlers_list):
    """Saves wrestler data to the JSON file, ensuring list fields are '|' separated strings."""
    file_path = _get_wrestlers_file_path()
    
    wrestlers_to_save = []
    for wrestler in wrestlers_list:
        wrestler_copy = wrestler.copy()
        
        # Convert 'Moves', 'Awards', and 'Salary' lists back to pipe-separated strings for saving
        for field in ['Moves', 'Awards', 'Salary']:
            data = wrestler_copy.get(field)
            if isinstance(data, list):
                wrestler_copy[field] = '|'.join(data)
            elif not isinstance(data, str):
                wrestler_copy[field] = '' # Ensure it's a string even if empty

        wrestlers_to_save.append(wrestler_copy)

    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(wrestlers_to_save, f, indent=4)

def _slugify(value, fallback='wrestler'):
    """Normalizes string, converts to lowercase, removes non-alphanumeric, converts spaces/runs to hyphens."""
    if not value:
        return fallback
    value = unicodedata.normalize('NFKD', str(value)).encode('ascii', 'ignore').decode('ascii')
    value = re.sub(r'[^\w\s-]', '', value.lower())
    slug = re.sub(r'[-\s]+', '-', value).strip('-')
    return slug if slug else fallback

def generate_wrestler_id(name, wrestlers=None):
    """Generates a unique wrestler ID in the format w_<slug>-<random>."""
    if wrestlers is None:
        wrestlers = load_wrestlers()
    existing_ids = {w.get('ID') for w in wrestlers if w.get('ID')}
    slug = _slugify(name, fallback='wrestler')
    
    while True:
        rand_suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=4))
        new_id = f"w_{slug}-{rand_suffix}"
        if new_id not in existing_ids:
            return new_id

def get_wrestler_by_name(name, wrestlers=None):
    """Retrieves a wrestler by their unique name."""
    if not name:
        return None
    if wrestlers is None:
        wrestlers = load_wrestlers()
    return next((w for w in wrestlers if w.get('Name') == name), None)

def get_wrestler_by_id(wrestler_id, wrestlers=None):
    """Retrieves a wrestler by their unique ID."""
    if not wrestler_id:
        return None
    if wrestlers is None:
        wrestlers = load_wrestlers()
    return next((w for w in wrestlers if w.get('ID') == wrestler_id), None)

def find_wrestler(identifier=None, wrestler_id=None, name=None, wrestlers=None):
    """
    Finds a wrestler by ID first, then by name.
    
    Accepts explicit `wrestler_id` and/or `name`, or a general `identifier` which
    can be either an ID or a Name.
    """
    if wrestlers is None:
        wrestlers = load_wrestlers()

    target_id = wrestler_id or identifier
    if target_id:
        found = get_wrestler_by_id(target_id, wrestlers=wrestlers)
        if found:
            return found

    target_name = name or identifier
    if target_name:
        return get_wrestler_by_name(target_name, wrestlers=wrestlers)

    return None

def add_wrestler(wrestler_data):
    """Adds a new wrestler to the data."""
    wrestlers = load_wrestlers()
    if any(w.get('Name') == wrestler_data.get('Name') for w in wrestlers):
        return False
    if 'ID' not in wrestler_data or not wrestler_data['ID']:
        wrestler_data['ID'] = generate_wrestler_id(wrestler_data.get('Name'), wrestlers=wrestlers)
    wrestlers.append(wrestler_data)
    save_wrestlers(wrestlers)
    return True

def update_wrestler(original_name, updated_data):
    """Updates an existing wrestler's data."""
    wrestlers = load_wrestlers()
    index_to_update = next((i for i, w in enumerate(wrestlers) if w.get('Name') == original_name or w.get('ID') == original_name), -1)
    if index_to_update != -1:
        existing_wrestler = wrestlers[index_to_update]
        new_name = updated_data.get('Name')
        if new_name and new_name != existing_wrestler.get('Name') and any(w.get('Name') == new_name for i, w in enumerate(wrestlers) if i != index_to_update):
            return False
        if 'ID' in existing_wrestler and 'ID' not in updated_data:
            updated_data['ID'] = existing_wrestler['ID']
        wrestlers[index_to_update] = updated_data
        save_wrestlers(wrestlers)
        return True
    return False

def delete_wrestler(name):
    """Deletes a wrestler by their unique name or ID."""
    wrestlers = load_wrestlers()
    wrestlers_after = [w for w in wrestlers if w.get('Name') != name and w.get('ID') != name]
    if len(wrestlers_after) < len(wrestlers):
        save_wrestlers(wrestlers_after)
        return True
    return False

def update_wrestler_record(wrestler_name, match_class, result, delta=1):
    """
    Updates a wrestler's win/loss/draw record for a given match type.
    Use delta=-1 to reverse a previously applied result. Stats never go below 0.
    """
    result_suffixes = {'Win': 'Wins', 'Loss': 'Losses', 'Draw': 'Draws'}
    if match_class == 'singles':
        prefix = 'Singles_'
    elif match_class in ['tag', 'other', 'battle_royal']:
        prefix = 'Tag_'
    else:
        prefix = None
    suffix = result_suffixes.get(result)

    all_wrestlers = load_wrestlers()
    wrestler_found = False
    for wrestler in all_wrestlers:
        if wrestler.get('Name') == wrestler_name or wrestler.get('ID') == wrestler_name:
            wrestler_found = True
            if prefix and suffix:
                field = f'{prefix}{suffix}'
                try:
                    current = int(wrestler.get(field, 0) or 0)
                except (TypeError, ValueError):
                    current = 0
                wrestler[field] = str(max(0, current + delta))
            break
    if wrestler_found:
        save_wrestlers(all_wrestlers)
    return wrestler_found

def update_wrestler_team_affiliation(wrestler_name, team_name):
    """Sets or clears a wrestler's team affiliation."""
    all_wrestlers = load_wrestlers()
    for wrestler in all_wrestlers:
        if wrestler.get('Name') == wrestler_name or wrestler.get('ID') == wrestler_name:
            wrestler['Team'] = team_name
            break
    save_wrestlers(all_wrestlers)

def reset_all_wrestler_records():
    """Sets all win/loss/draw records for every wrestler to 0."""
    all_wrestlers = load_wrestlers()
    for wrestler in all_wrestlers:
        wrestler['Singles_Wins'] = '0'
        wrestler['Singles_Losses'] = '0'
        wrestler['Singles_Draws'] = '0'
        wrestler['Tag_Wins'] = '0'
        wrestler['Tag_Losses'] = '0'
        wrestler['Tag_Draws'] = '0'
    save_wrestlers(all_wrestlers)

