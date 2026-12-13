with open('research/environment_candidates.cpp', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix line 1164: void func_800b8b68 -> u32 func_800b8b68
content = content.replace(
    'void func_800b8b68(void *renderer, void *model);',
    'u32 func_800b8b68(void *renderer, void *model);'
)

# Remove conflicting declarations from batch 8 header
content = content.replace('f32 func_800037c0(void *);\n', '')
content = content.replace('u32 func_800b8b68(void *, void *);\n', '')
content = content.replace('u32 StartLevelSound__6CAudioi(void *, void *, u32);\n', '')

with open('research/environment_candidates.cpp', 'w', encoding='utf-8') as f:
    f.write(content)

print('Updated declarations in environment_candidates.cpp successfully!')
