import os, re

d = r'c:\Users\user\Desktop\Waste management\java\src\main\resources\templates'

property_map = {
    'resident_name': 'residentName',
    'collection_date': 'collectionDate',
    'truck_route': 'truckRoute',
    'plate_number': 'plateNumber',
    'driver_name': 'driverName',
    'start_point': 'startPoint',
    'end_point': 'endPoint',
    's_name': 'name',
    'c_name': 'name',
    'd_name': 'name'
}

for root, _, files in os.walk(d):
    for f in files:
        if f.endswith('.html'):
            p = os.path.join(root, f)
            with open(p, 'r', encoding='utf-8') as file:
                c = file.read()
            
            # 1. Fix session variables in sidebar & topbar
            c = c.replace('${user != null}', '${session.user != null}')
            c = c.replace('${user == null}', '${session.user == null}')
            c = c.replace('${user != null ?', '${session.user != null ?')
            c = c.replace('${user.username}', '${session.user.username}')
            c = c.replace('${role != null', '${session.role != null')
            
            # 2. Fix dynamic URLs: th:href="@{/districts/${district.id}/edit}" -> th:href="@{|/districts/${district.id}/edit|}"
            def fix_url(m):
                path = m.group(1)
                return f'th:{m.group(0).split("=")[0].split(":")[-1]}="@|{path}|"'
                
            c = re.sub(r'th:(href|action)=[\'"]@\{(.*?\$\{.*?\}.*?)\}["\']', 
                       lambda m: f'th:{m.group(1)}="@{{|{m.group(2)}|}}"', c)
            
            # 3. Replace snake case properties inside [[${...}]]
            def fix_props(m):
                inner = m.group(1)
                for old, new in property_map.items():
                    # Only replace as whole words (property boundaries)
                    inner = re.sub(r'\b' + old + r'\b', new, inner)
                return f'[[${{{inner}}}]]'
                
            c = re.sub(r'\[\[\$\{(.*?)\}\]\]', fix_props, c)
            
            with open(p, 'w', encoding='utf-8') as file:
                file.write(c)

print("Template links and properties successfully globally patched.")
