import os
import glob

def replace_in_files(directory, old_str, new_str):
    for root, _, files in os.walk(directory):
        for file in files:
            if file.endswith('.py') or file.endswith('.tsx') or file.endswith('.ts'):
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                    if old_str in content:
                        content = content.replace(old_str, new_str)
                        with open(filepath, 'w', encoding='utf-8') as f:
                            f.write(content)
                        print(f"Updated {filepath}")
                except Exception as e:
                    pass

replace_in_files('d:\\Temp\\PER', '11111111-1111-1111-1111-11111111111a', '11111111-1111-1111-1111-11111111111a')
replace_in_files('d:\\Temp\\PER', '22222222-2222-2222-2222-22222222222a', '22222222-2222-2222-2222-22222222222a')
replace_in_files('d:\\Temp\\PER', '00000000-0000-0000-0000-00000000000a', '00000000-0000-0000-0000-00000000000a')
