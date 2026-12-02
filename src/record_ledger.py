import json
import os

from .wrestlers import update_wrestler_record, find_wrestler
from .tagteams import update_tagteam_record, find_tagteam

EVENTS_DATA_DIR = os.path.join('data', 'events')
RECORDABLE_RESULTS = ('Win', 'Loss', 'Draw')


def _get_project_root():
    """Returns the absolute path to the project root directory."""
    return os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))


def _get_ledger_file_path(event_slug):
    """Constructs the absolute path to the record ledger file for a given event."""
    return os.path.join(_get_project_root(), EVENTS_DATA_DIR, f'{event_slug}_record_ledger.json')


def new_ledger():
    """Creates an empty ledger."""
    return {'wrestlers': [], 'tagteams': [], 'belt_match_ids': []}


def load_ledger(event_slug):
    """Loads the record ledger for an event, returning an empty ledger if none exists."""
    ledger = new_ledger()
    file_path = _get_ledger_file_path(event_slug)
    if not os.path.exists(file_path):
        return ledger
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        if not content:
            return ledger
        data = json.loads(content)
    except (OSError, ValueError):
        return ledger
    if isinstance(data, dict):
        for key in ledger:
            if isinstance(data.get(key), list):
                ledger[key] = data[key]
    return ledger


def save_ledger(event_slug, ledger):
    """Saves the record ledger for an event."""
    file_path = _get_ledger_file_path(event_slug)
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(ledger, f, indent=4)


def delete_ledger(event_slug):
    """Deletes the record ledger file for an event if it exists."""
    file_path = _get_ledger_file_path(event_slug)
    if os.path.exists(file_path):
        os.remove(file_path)


def record_wrestler_result(event_slug, ledger, wrestler_identifier, match_class, result):
    """
    Applies a win/loss/draw to a wrestler's record and logs it in the ledger
    so it can be reversed later. Returns True if a record was applied.
    """
    if result not in RECORDABLE_RESULTS or not wrestler_identifier:
        return False
    wrestler = find_wrestler(identifier=wrestler_identifier)
    target_id = wrestler.get('ID') if wrestler else None
    target_name = wrestler.get('Name') if wrestler else str(wrestler_identifier)

    lookup_key = target_id or target_name
    if update_wrestler_record(lookup_key, match_class, result):
        entry = {
            'name': target_name,
            'match_class': match_class,
            'result': result,
        }
        if target_id:
            entry['id'] = target_id
        ledger['wrestlers'].append(entry)
        save_ledger(event_slug, ledger)
        return True
    return False


def record_team_result(event_slug, ledger, team_identifier, result):
    """
    Applies a win/loss/draw to a tag team's record and logs it in the ledger
    so it can be reversed later. Returns True if a record was applied.
    """
    if result not in RECORDABLE_RESULTS or not team_identifier:
        return False
    team = find_tagteam(identifier=team_identifier)
    target_id = team.get('ID') if team else None
    target_name = team.get('Name') if team else str(team_identifier)

    lookup_key = target_id or target_name
    if update_tagteam_record(lookup_key, result):
        entry = {'name': target_name, 'result': result}
        if target_id:
            entry['id'] = target_id
        ledger['tagteams'].append(entry)
        save_ledger(event_slug, ledger)
        return True
    return False


def reverse_ledger(ledger):
    """
    Reverses every wrestler and tag team record logged in the ledger.
    Championship match IDs are left untouched because title changes cannot be reversed.
    """
    for entry in ledger.get('wrestlers', []):
        identifier = entry.get('id') or entry.get('name')
        if identifier:
            update_wrestler_record(identifier, entry['match_class'], entry['result'], delta=-1)
    for entry in ledger.get('tagteams', []):
        identifier = entry.get('id') or entry.get('name')
        if identifier:
            update_tagteam_record(identifier, entry['result'], delta=-1)
    ledger['wrestlers'] = []
    ledger['tagteams'] = []
    return ledger
