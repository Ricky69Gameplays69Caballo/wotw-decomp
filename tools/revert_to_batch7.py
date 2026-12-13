with open('research/environment_candidates.cpp', 'r', encoding='utf-8') as f:
    text = f.read()

idx = text.find('ENVIRONMENT BATCH 8')
pos = text.rfind('// =', 0, idx)
text = text[:pos] + '} // extern "C"\n'

with open('research/environment_candidates.cpp', 'w', encoding='utf-8') as f:
    f.write(text)

print('Reverted! New len:', len(text))
