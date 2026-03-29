import os, re

d = r'c:\Users\user\Desktop\Waste management\java\src\main\resources\templates'
for root, _, files in os.walk(d):
    for f in files:
        if f.endswith('.html'):
            p = os.path.join(root, f)
            with open(p, 'r', encoding='utf-8') as file:
                c = file.read()
            
            if '<!-- Empty collection -->' in c:
                parts = c.split('<!-- Empty collection -->')
                for i in range(len(parts) - 1):
                    # Find list name from nearest previous th:each
                    each_matches = re.findall(r'th:each=".*?:\s*\${(.*?)}"', parts[i])
                    if each_matches:
                        list_name = each_matches[-1]
                        parts[i] += f'<th:block th:if="${{#lists.isEmpty({list_name})}}">'
                    else:
                        parts[i] += '<th:block th:if="${true}">'
                c = "".join(parts)
                
                with open(p, 'w', encoding='utf-8') as file:
                    file.write(c)

print("Empty tags fixed.")
