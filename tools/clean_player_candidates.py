with open('research/player_candidates.cpp', 'r', encoding='utf-8') as f:
    text = f.read()

idx = text.find('// Batch 36: Combat, Player & Environment Subsystem')
if idx != -1:
    pos = text.rfind('// =', 0, idx)
    clean_text = text[:pos].rstrip() + '\n\n} // extern "C"\n'
    with open('research/player_candidates.cpp', 'w', encoding='utf-8') as f:
        f.write(clean_text)
    print('Truncated player_candidates.cpp before Batch 36! New length:', len(clean_text))
else:
    print('Batch 36 not found!')
