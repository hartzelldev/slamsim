import re
from src.wrestlers import get_wrestler_by_id, find_wrestler, generate_wrestler_id
from src.tagteams import get_tagteam_by_id, find_tagteam, generate_tagteam_id

print("Wrestler by ID:", get_wrestler_by_id('w_allison-katt-etl3')['Name'])
print("Wrestler by name fallback:", find_wrestler(name='Allison Katt')['ID'])
print("Wrestler invalid ID fallback to name:", find_wrestler(wrestler_id='invalid', name='Allison Katt')['Name'])
print("Tag team by ID:", get_tagteam_by_id('t_the-happy-faces-0owf')['Name'])
print("Tag team by name fallback:", find_tagteam(name='The Happy Faces')['ID'])
print("Nonexistent:", find_wrestler('invalid'))

# ID generation tests
w_id = generate_wrestler_id("René Émile & Tests!!!")
print("Tricky wrestler ID generated:", w_id)
assert w_id.startswith("w_rene-emile-tests-")

t_id = generate_tagteam_id("@#$%^")
print("Fallback tagteam ID generated:", t_id)
assert t_id.startswith("t_tagteam-")

# Uniqueness check
mock_roster = [{'ID': 'w_test-1234'}, {'ID': 'w_test-5678'}]
gen_id = generate_wrestler_id('Test', wrestlers=mock_roster)
assert gen_id not in {'w_test-1234', 'w_test-5678'}
print("Uniqueness test passed:", gen_id)
