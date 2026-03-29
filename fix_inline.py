import os, re
pattern = r"\[\[(.*?)\]\]"

def replacer(match):
    inner = match.group(1).strip()
    
    # Check if already containing ${ or ' (like strings)
    if inner.startswith('$') or inner.startswith("'") or inner.startswith('"'):
        return match.group(0)
    
    # Handle Django filters
    if '|default:' in inner:
        parts = inner.split('|default:')
        var = parts[0].strip()
        default_val = parts[1].strip()
        return f"[[${{{var} ?: {default_val}}}]]"
    elif '|title' in inner:
        var = inner.replace('|title', '').strip()
        return f"[[${{#strings.capitalize({var})}}]]"
    elif '|safe' in inner:
        var = inner.replace('|safe', '').strip()
        return f"[[${{{var}}}]]"
    else:
        # e.g. form.username.errors.0 -> form.username.errors[0]
        inner = re.sub(r'\.(\d+)', r'[\1]', inner)
        return f"[[${{{inner}}}]]"

d = r'c:\Users\user\Desktop\Waste management\java\src\main\resources\templates'
for root, _, files in os.walk(d):
    for f in files:
        if f.endswith('.html'):
            p = os.path.join(root, f)
            with open(p, 'r', encoding='utf-8') as file:
                c = file.read()
            
            new_c = re.sub(pattern, replacer, c)
            
            # also replace layout:decorate="~{base.html}" with layout:decorate="~{base}" just in case
            new_c = new_c.replace('layout:decorate="~{base.html}"', 'layout:decorate="~{base}"')

            with open(p, 'w', encoding='utf-8') as file:
                file.write(new_c)

print("Fix completed.")
