import os, glob, re

base = r'c:\Users\user\Desktop\Waste management\java\src\main'
controllers = glob.glob(os.path.join(base, 'java/com/wastemanagement/controller/*Controller.java'))

for c in controllers:
    name = os.path.basename(c).replace('Controller.java', '')
    if name in ['Main', 'RecyclingCenter', 'Route']: continue
    
    model_path = os.path.join(base, 'java/com/wastemanagement/model', name + '.java')
    if not os.path.exists(model_path): continue
    
    fields_html = ""
    for line in open(model_path, 'r', encoding='utf-8'):
        m = re.search(r'private\s+([A-Za-z0-9_<>]+)\s+([A-Za-z0-9_]+);', line)
        if m:
            t, f = m.groups()
            if f == 'id' or t.startswith('List'): continue
            
            is_relation = t not in ['String', 'Long', 'Integer', 'BigDecimal', 'Double', 'LocalDate', 'Boolean']
            
            input_type = 'number' if t in ['Long', 'Integer', 'BigDecimal', 'Double'] else 'date' if t == 'LocalDate' else 'text'
            
            if is_relation:
                fields_html += f'''
                    <div class="mb-4">
                        <label class="form-label text-muted small fw-bold mb-1">{f.capitalize()} ID (Foreign Key) <span class="text-danger">*</span></label>
                        <input type="number" class="form-control px-3 py-2" name="{f}.id" th:value="${{obj.{f}?.id}}" required>
                    </div>'''
            else:
                fields_html += f'''
                    <div class="mb-4">
                        <label class="form-label text-muted small fw-bold mb-1">{f.capitalize()} <span class="text-danger">*</span></label>
                        <input type="{input_type}" class="form-control px-3 py-2" th:field="*{{{f}}}" required>
                    </div>'''
            
    form_html = f'''<!DOCTYPE html>
<html xmlns:th="http://www.thymeleaf.org" xmlns:layout="http://www.ultraq.net.nz/thymeleaf/layout" layout:decorate="~{{base}}">
<div layout:fragment="content">
<div class="row justify-content-center pt-4">
    <div class="col-md-8 col-lg-6">
        <div class="d-flex align-items-center mb-4">
            <a href="javascript:history.back()" class="btn btn-outline-secondary rounded-circle me-3"><i class="fa-solid fa-arrow-left"></i></a>
            <h3 class="mb-0 fw-bold">[[${{title}}]]</h3>
        </div>
        <div class="card shadow-sm border-0 rounded-4">
            <div class="card-body p-4 p-md-5">
                <form method="POST" th:object="${{obj}}">
                    <input type="hidden" th:name="${{_csrf.parameterName}}" th:value="${{_csrf.token}}" th:if="${{_csrf != null}}"/>
                    {fields_html}
                    <hr class="mt-5 mb-4 text-muted border-2">
                    <div class="d-flex justify-content-between align-items-center">
                        <button type="button" class="btn btn-light rounded-pill px-4 shadow-sm" onclick="history.back()">Cancel</button>
                        <button type="submit" class="btn btn-brand rounded-pill px-5 shadow-sm">
                            <i class="fa-solid fa-floppy-disk me-2"></i> Save Record
                        </button>
                    </div>
                </form>
            </div>
        </div>
    </div>
</div>
</div>
</html>'''
    out_path = os.path.join(base, 'resources/templates/crud', f'{name.lower()}_form.html')
    open(out_path, 'w', encoding='utf-8').write(form_html)
    print(f"Generated {out_path}")
    
    c_content = open(c, 'r', encoding='utf-8').read()
    c_content = c_content.replace('"crud/household_form"', f'"crud/{name.lower()}_form"')
    open(c, 'w', encoding='utf-8').write(c_content)
