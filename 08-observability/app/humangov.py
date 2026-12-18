import os, uuid
import boto3
from flask import Flask, request, redirect, render_template_string

app = Flask(__name__)
REGION = os.environ.get("AWS_REGION", "us-east-1")
BUCKET = os.environ.get("AWS_BUCKET")
TABLE = os.environ.get("AWS_DYNAMODB_TABLE")
STATE = os.environ.get("US_STATE", "unknown").title()

s3 = boto3.client("s3", region_name=REGION)
table = boto3.resource("dynamodb", region_name=REGION).Table(TABLE) if TABLE else None

PAGE = """<!doctype html><html><head><title>HumanGov - {{state}}</title>
<style>body{font-family:Arial;margin:40px;max-width:900px}table{border-collapse:collapse;width:100%}
td,th{border:1px solid #ccc;padding:6px}th{background:#1f3a5f;color:#fff}</style></head><body>
<h1>HumanGov &mdash; {{state}}</h1>
<h3>Cadastrar funcionário</h3>
<form method="post" action="/add" enctype="multipart/form-data">
Nome <input name="first_name" required> Sobrenome <input name="last_name" required><br><br>
Cargo <input name="role" required> Salário <input name="salary" type="number" required><br><br>
Documento (PDF) <input name="pdf" type="file" accept="application/pdf"> <button>Salvar</button></form>
<h3>Funcionários</h3><table><tr><th>Nome</th><th>Cargo</th><th>Salário</th><th>Documento</th></tr>
{% for e in employees %}<tr><td>{{e.first_name}} {{e.last_name}}</td><td>{{e.role}}</td><td>{{e.salary}}</td><td>{{e.get('pdf_key','-')}}</td></tr>{% endfor %}
</table></body></html>"""

@app.route("/")
def index():
    employees = table.scan().get("Items", []) if table else []
    return render_template_string(PAGE, state=STATE, employees=employees)

@app.route("/add", methods=["POST"])
def add():
    item = {"id": str(uuid.uuid4()), **{k: request.form[k] for k in ("first_name", "last_name", "role", "salary")}}
    f = request.files.get("pdf")
    if f and f.filename:
        key = f"{item['id']}-{f.filename}"
        s3.upload_fileobj(f, BUCKET, key)
        item["pdf_key"] = key
    table.put_item(Item=item)
    return redirect("/")

@app.route("/health")
def health():
    return "ok", 200
