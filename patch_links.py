import os

d = r'c:\Users\user\Desktop\Waste management\java\src\main\resources\templates'
for root, _, files in os.walk(d):
    for f in files:
        if f.endswith('.html'):
            p = os.path.join(root, f)
            with open(p, 'r', encoding='utf-8') as file:
                c = file.read()
            
            c = c.replace('href="@{', 'th:href="@{')
            c = c.replace('action="@{', 'th:action="@{')
            c = c.replace('src="@{', 'th:src="@{')
            
            # Revert any accidental double definitions
            c = c.replace('th:th:href', 'th:href')
            c = c.replace('th:th:action', 'th:action')
            c = c.replace('th:th:src', 'th:src')
            
            with open(p, 'w', encoding='utf-8') as file:
                file.write(c)
            
print("Link attributes patched.")
