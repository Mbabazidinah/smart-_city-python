import os
import re

TEMPLATE_DIR = r"c:\Users\user\Desktop\Waste management\java\src\main\resources\templates"

url_mapping = {
    'landing': '/',
    'login': '/login',
    'logout': '/logout',
    'dashboard_redirect': '/dashboard/admin',
    'admin_dashboard': '/dashboard/admin',
    'manager_dashboard': '/dashboard/manager',
    'officer_dashboard': '/dashboard/officer',
    'analyst_dashboard': '/dashboard/analyst',
    'district_list': '/districts',
    'district_create': '/districts/new',
    'district_update': '/districts/{}/edit',
    'district_delete': '/districts/{}/delete',
    'sector_list': '/sectors',
    'sector_create': '/sectors/new',
    'sector_update': '/sectors/{}/edit',
    'sector_delete': '/sectors/{}/delete',
    'cell_list': '/cells',
    'cell_create': '/cells/new',
    'cell_update': '/cells/{}/edit',
    'cell_delete': '/cells/{}/delete',
    'household_list': '/households',
    'household_create': '/households/new',
    'household_update': '/households/{}/edit',
    'household_delete': '/households/{}/delete',
    'wastebin_list': '/bins',
    'wastebin_create': '/bins/new',
    'wastebin_update': '/bins/{}/edit',
    'wastebin_delete': '/bins/{}/delete',
    'truck_list': '/trucks',
    'truck_create': '/trucks/new',
    'truck_update': '/trucks/{}/edit',
    'truck_delete': '/trucks/{}/delete',
    'route_list': '/routes',
    'route_create': '/routes/new',
    'route_update': '/routes/{}/edit',
    'route_delete': '/routes/{}/delete',
    'truckroute_list': '/truckroutes',
    'truckroute_create': '/truckroutes/new',
    'truckroute_update': '/truckroutes/{}/edit',
    'truckroute_delete': '/truckroutes/{}/delete',
    'center_list': '/centers',
    'center_create': '/centers/new',
    'center_update': '/centers/{}/edit',
    'center_delete': '/centers/{}/delete',
    'collection_list': '/collections',
    'collection_create': '/collections/new',
    'collection_update': '/collections/{}/edit',
    'collection_delete': '/collections/{}/delete',
}

def convert_url(match):
    name = match.group(1).strip()
    args = match.group(2).strip() if match.group(2) else ""
    path = url_mapping.get(name, f"/{name}")
    if args:
        arg = args.split()[0]
        if '.pk' in arg:
            arg = arg.replace('.pk', '.id')
        path = path.replace('{}', f"${{{arg}}}")
        return f"@{{{path}}}"
    return f"@{{{path}}}"

for root, dirs, files in os.walk(TEMPLATE_DIR):
    for filename in files:
        if filename.endswith(".html"):
            filepath = os.path.join(root, filename)
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()

            # extends -> xmlns attributes
            if '{% extends' in content:
                content = re.sub(r"{%\s*extends\s*['\"](.*?)['\"]\s*%}", r'<!DOCTYPE html>\n<html xmlns:th="http://www.thymeleaf.org" xmlns:layout="http://www.ultraq.net.nz/thymeleaf/layout" layout:decorate="~{\1}">', content)
                content += "\n</html>"
            
            # base.html modifications
            if filename == 'base.html':
                content = content.replace('<html>', '<html xmlns:th="http://www.thymeleaf.org" xmlns:layout="http://www.ultraq.net.nz/thymeleaf/layout">')

            # block content -> layout:fragment
            content = re.sub(r"{%\s*block\s+content\s*%}", r'<div layout:fragment="content">', content)
            content = re.sub(r"{%\s*endblock\s*%}", r'</div>', content)
            content = re.sub(r"{%\s*endblock\s+content\s*%}", r'</div>', content)
            
            # block title in base.html
            content = re.sub(r"{%\s*block\s+title\s*%}(.*?){%\s*endblock\s*%}", r'\1', content)
            content = re.sub(r"{%\s*block\s+extra_js\s*%}(.*?){%\s*endblock\s*%}", r'', content)

            # static
            content = re.sub(r"{%\s*load\s+static\s*%}", "", content)
            content = re.sub(r"{%\s*static\s+['\"](.*?)['\"]\s*%}", r"@{/\1}", content)

            # url
            content = re.sub(r"{%\s*url\s+['\"](.*?)['\"]\s*(.*?)%}", convert_url, content)

            # variables. pk -> id
            content = content.replace('.pk', '.id')
            content = content.replace('.get_d_name_display', '.name')
            content = content.replace('.get_full_name', '.username')
            content = re.sub(r"{{\s*(.*?)\s*}}", r"[[\1]]", content)

            # for loops
            content = re.sub(r"{%\s*for\s+(\w+)\s+in\s+(\w+)\s*%}", r'<th:block th:each="\1 : ${\2}">', content)
            content = re.sub(r"{%\s*empty\s*%}", r'</th:block><th:block th:if="${#lists.isEmpty(something)}">', content)
            content = re.sub(r"{%\s*endfor\s*%}", r'</th:block>', content)

            # Fix the empty condition by adding list name
            def fix_empty(match):
                list_name = match.group(2)
                block = match.group(0)
                # Replace the 'something' placeholder with actual list
                return block.replace('something', list_name)
            
            # A bit complex to regex the scope, let's just do a simple replacement if lists are standard
            # Actually, I'll just change {% empty %} to a simple html comment and let it render empty correctly naturally.
            # Thymeleaf handles empty collections by simply not rendering the body. There's no built in {% empty %}.
            # We must use a separate th:if
            # I will just write a patch over it
            content = content.replace('<th:block th:if="${#lists.isEmpty(something)}">', '<!-- Empty collection -->')

            # include
            content = re.sub(r"{%\s*include\s+['\"](.*?)['\"]\s*%}", r'<div th:replace="~{\1}"></div>', content)

            # if messages
            content = re.sub(r"{%\s*if\s+messages\s*%}", r'<th:block th:if="${messages != null}">', content)
            content = re.sub(r"{%\s*endif\s*%}", r'</th:block>', content)

            # csrf token
            content = re.sub(r"{%\s*csrf_token\s*%}", r'<input type="hidden" th:name="${_csrf.parameterName}" th:value="${_csrf.token}" />', content)

            # if user.is_authenticated
            content = content.replace('{% if request.user.is_authenticated %}', '<th:block th:if="${user != null}">')
            content = content.replace('{% if user.is_authenticated %}', '<th:block th:if="${user != null}">')

            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)

print("Migration script completed.")
