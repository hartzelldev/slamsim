from src.wrestlers import get_wrestler_by_id, find_wrestler
from src.tagteams import get_tagteam_by_id, find_tagteam

print("Wrestler by ID:", get_wrestler_by_id('w_allison-katt-etl3')['Name'])
print("Wrestler by name fallback:", find_wrestler(name='Allison Katt')['ID'])
print("Wrestler invalid ID fallback to name:", find_wrestler(wrestler_id='invalid', name='Allison Katt')['Name'])
print("Tag team by ID:", get_tagteam_by_id('t_the-happy-faces-0owf')['Name'])
print("Tag team by name fallback:", find_tagteam(name='The Happy Faces')['ID'])
print("Nonexistent:", find_wrestler('invalid'))
