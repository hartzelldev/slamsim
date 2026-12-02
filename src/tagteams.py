import json
import os
import random
import re
import string
import unicodedata
from src.system import get_data_path
from src.wrestlers import get_wrestler_by_name

def _get_members_list_from_team_data(team_data):
    """
    Extracts a list of member names from team data, handling both string (pipe-separated)
    and list formats for the 'Members' field.
    """
    members_data = team_data.get('Members')
    if isinstance(members_data, list):
        return members_data
    elif isinstance(members_data, str):
        return [m.strip() for m in members_data.split('|') if m.strip()]
    return []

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

def _get_tagteams_file_path():
    """Constructs the absolute path to the tagteams data file."""
    return get_data_path('tagteams.json')

def load_tagteams():
    """Loads tag-team data from the JSON file and ensures 'Members' is a string."""
    filepath = _get_tagteams_file_path()
    if not os.path.exists(filepath) or os.path.getsize(filepath) == 0:
        return []
    with open(filepath, 'r', encoding='utf-8') as f:
        tagteams = json.load(f)
    
    # Ensure 'Members', 'Moves', and 'Awards' fields are always lists after loading
    for team in tagteams:
        team['Members'] = _get_list_from_data_field(team.get('Members'))
        team['Moves'] = _get_list_from_data_field(team.get('Moves'))
        team['Awards'] = _get_list_from_data_field(team.get('Awards'))
    return tagteams

def save_tagteams(tagteams_list):
    """Saves tag-team data to the JSON file, ensuring 'Members' is a '|' separated string and IDs exist."""
    filepath = _get_tagteams_file_path()
    
    tagteams_to_save = []
    for team in tagteams_list:
        team_copy = team.copy()
        
        if not team_copy.get('ID'):
            new_id = generate_tagteam_id(team_copy.get('Name'), tagteams=tagteams_list)
            team_copy['ID'] = new_id
            team['ID'] = new_id

        # Convert 'Members', 'Moves', and 'Awards' lists back to pipe-separated strings for saving
        for field in ['Members', 'Moves', 'Awards']:
            data = team_copy.get(field)
            if isinstance(data, list):
                team_copy[field] = '|'.join(data)
            elif not isinstance(data, str):
                team_copy[field] = '' # Ensure it's a string even if empty

        tagteams_to_save.append(team_copy)

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(tagteams_to_save, f, indent=4)

def _slugify(value, fallback='tagteam'):
    """Normalizes string, converts to lowercase, removes non-alphanumeric, converts spaces/runs to hyphens."""
    if not value:
        return fallback
    value = unicodedata.normalize('NFKD', str(value)).encode('ascii', 'ignore').decode('ascii')
    value = re.sub(r'[^\w\s-]', '', value.lower())
    slug = re.sub(r'[-\s]+', '-', value).strip('-')
    return slug if slug else fallback

def generate_tagteam_id(name, tagteams=None):
    """Generates a unique tag team ID in the format t_<slug>-<random>."""
    if tagteams is None:
        tagteams = load_tagteams()
    existing_ids = {tt.get('ID') for tt in tagteams if tt.get('ID')}
    slug = _slugify(name, fallback='tagteam')
    
    while True:
        rand_suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=4))
        new_id = f"t_{slug}-{rand_suffix}"
        if new_id not in existing_ids:
            return new_id

def get_tagteam_by_name(name, tagteams=None):
    """Retrieves a single tag-team by its name (or ID as fallback)."""
    if not name:
        return None
    if tagteams is None:
        tagteams = load_tagteams()
    return next((tt for tt in tagteams if tt.get('Name') == name or tt.get('ID') == name), None)

def get_tagteam_by_id(team_id, tagteams=None):
    """Retrieves a single tag-team by its unique ID."""
    if not team_id:
        return None
    if tagteams is None:
        tagteams = load_tagteams()
    return next((tt for tt in tagteams if tt.get('ID') == team_id), None)

def find_tagteam(identifier=None, team_id=None, name=None, tagteams=None):
    """
    Finds a tag team by ID first, then by name.
    
    Accepts explicit `team_id` and/or `name`, or a general `identifier` which
    can be either an ID or a Name.
    """
    if tagteams is None:
        tagteams = load_tagteams()

    target_id = team_id or identifier
    if target_id:
        found = get_tagteam_by_id(target_id, tagteams=tagteams)
        if found:
            return found

    target_name = name or identifier
    if target_name:
        return get_tagteam_by_name(target_name, tagteams=tagteams)

    return None

def add_tagteam(tagteam_data):
    """Adds a new tag-team to the list."""
    if not tagteam_data:
        return
    tagteams = load_tagteams()
    if 'ID' not in tagteam_data or not tagteam_data['ID']:
        tagteam_data['ID'] = generate_tagteam_id(tagteam_data.get('Name'), tagteams=tagteams)
    if any((tt.get('ID') and tt.get('ID') == tagteam_data.get('ID')) or (tt.get('Name') and tt.get('Name') == tagteam_data.get('Name')) for tt in tagteams):
        return
    tagteams.append(tagteam_data)
    save_tagteams(tagteams)

def update_tagteam(original_identifier, updated_data):
    """Updates an existing tag-team's data by ID or name."""
    if not original_identifier or not updated_data:
        return
    tagteams = load_tagteams()
    target = find_tagteam(identifier=original_identifier, tagteams=tagteams)
    if not target:
        return
    index_to_update = tagteams.index(target)

    new_name = updated_data.get('Name')
    if new_name and new_name != target.get('Name'):
        if any(tt.get('Name') == new_name for i, tt in enumerate(tagteams) if i != index_to_update):
            return

    if target.get('ID') and not updated_data.get('ID'):
        updated_data['ID'] = target['ID']
    elif not updated_data.get('ID'):
        updated_data['ID'] = generate_tagteam_id(updated_data.get('Name', ''), tagteams=tagteams)

    tagteams[index_to_update] = updated_data
    save_tagteams(tagteams)

def delete_tagteam(identifier):
    """Deletes a tag-team by its ID or name."""
    if not identifier:
        return
    tagteams = load_tagteams()
    target = find_tagteam(identifier=identifier, tagteams=tagteams)
    if not target:
        return
    tagteams_after = [
        tt for tt in tagteams
        if tt.get('ID') != target.get('ID') and tt.get('Name') != target.get('Name')
    ]
    if len(tagteams_after) < len(tagteams):
        save_tagteams(tagteams_after)

def get_wrestler_names():
    """Returns a list of all wrestler names."""
    from src.wrestlers import load_wrestlers
    return sorted([w['Name'] for w in load_wrestlers()])

def _calculate_tagteam_weight(member_names):
    """Calculates the combined weight of tag team members."""
    from src.wrestlers import find_wrestler, load_wrestlers # Import here to avoid circular dependency
    all_wrestlers = load_wrestlers()
    total_weight = 0
    for member_name in member_names:
        if member_name:
            wrestler = find_wrestler(identifier=member_name, wrestlers=all_wrestlers)
            if wrestler:
                    # Extract only numeric part if weight includes units (e.g., "250 lbs")
                    # Ensure weight is treated as an integer for calculation
                    weight_str = str(wrestler.get('Weight', '0')).split(' ')[0]
                    try:
                        total_weight += int(weight_str)
                    except ValueError:
                        # Handle cases where weight is not a valid number, treat as 0
                        pass
    return str(total_weight) if total_weight > 0 else ''

def recalculate_all_tagteam_weights():
    """
    Recalculates the weight for all tag teams based on their current members
    and updates the tagteam data.
    """
    all_tagteams = load_tagteams()
    updated_count = 0
    for team in all_tagteams:
        member_names = _get_members_list_from_team_data(team)
        
        if member_names:
            new_weight = _calculate_tagteam_weight(member_names)
            if team.get('Weight') != new_weight:
                team['Weight'] = new_weight
                updated_count += 1
        elif team.get('Weight') != '': # If no members, weight should be empty
            team['Weight'] = ''
            updated_count += 1
            
    if updated_count > 0:
        save_tagteams(all_tagteams)
    return updated_count

def get_active_members_status(member_names):
    """Checks if all specified members are active."""
    from src.wrestlers import find_wrestler
    for member_name in member_names:
        if member_name:
            wrestler = find_wrestler(identifier=member_name)
            if wrestler and wrestler.get('Status') != 'Active':
                return False
    return True

def update_tagteam_record(team_identifier, result, delta=1):
    """
    Updates a tag team's win/loss/draw record.
    Use delta=-1 to reverse a previously applied result. Stats never go below 0.
    """
    if not team_identifier:
        return False
    field = {'Win': 'Wins', 'Loss': 'Losses', 'Draw': 'Draws'}.get(result)
    all_tagteams = load_tagteams()
    team = find_tagteam(identifier=team_identifier, tagteams=all_tagteams)
    if team:
        if field:
            try:
                current = int(team.get(field, 0) or 0)
            except (TypeError, ValueError):
                current = 0
            team[field] = str(max(0, current + delta))
        save_tagteams(all_tagteams)
        return True
    return False

def reset_all_tagteam_records():
    """Sets all win/loss/draw records for every tag team to 0."""
    all_tagteams = load_tagteams()
    for team in all_tagteams:
        team['Wins'] = '0'
        team['Losses'] = '0'
        team['Draws'] = '0'
    save_tagteams(all_tagteams)

