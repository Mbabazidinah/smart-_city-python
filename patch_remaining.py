import os

d = r'c:\Users\user\Desktop\Waste management\java\src\main\resources\templates'

p = os.path.join(d, 'crud', 'center_list.html')
c = open(p, 'r', encoding='utf-8').read()
c = c.replace("{% if request.user.is_superuser or 'Admin' in role %}", '<th:block th:if="${session.role == \'Admin\'}">')
open(p, 'w', encoding='utf-8').write(c)

p = os.path.join(d, 'crud', 'route_list.html')
c = open(p, 'r', encoding='utf-8').read()
c = c.replace("{% if r.schedule %}", '<th:block th:if="${r.schedule != null}">')
open(p, 'w', encoding='utf-8').write(c)

p = os.path.join(d, 'dashboards', 'officer.html')
c = open(p, 'r', encoding='utf-8').read()
c = c.replace('<span class="badge rounded-pill {% if col.weight > 50 %}bg-danger{% elif col.weight > 20 %}bg-warning text-dark{% else %}bg-success</th:block> shadow-sm">', '<span class="badge rounded-pill shadow-sm" th:classappend="${col.weight > 50 ? \'bg-danger\' : (col.weight > 20 ? \'bg-warning text-dark\' : \'bg-success\')}">')
open(p, 'w', encoding='utf-8').write(c)

print("Remaining Django tags patched.")
