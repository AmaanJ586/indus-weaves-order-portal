from flask import Flask, request, session, redirect, render_template_string
import sqlite3

app = Flask(__name__)
app.secret_key = "indus-lab-secret"   # intentionally weak - lab only

def db():
    conn = sqlite3.connect("portal.db")
    conn.row_factory = sqlite3.Row
    return conn

LAYOUT = """<!doctype html><title>Indus Weaves Portal</title>
<style>body{font-family:Arial;margin:30px}table{border-collapse:collapse}
td,th{border:1px solid #ccc;padding:6px 10px}.lab{background:#fff3cd;padding:6px}</style>
<div class="lab">Indus Weaves Exports - sample portal (LAB ONLY, generated data)</div>
{% if session.get('user') %}<p>Logged in as <b>{{ session['user'] }}</b> ({{ session['role'] }}) |
<a href="/orders">Orders</a>{% if session['role']=='admin' %} | <a href="/admin">Admin</a>{% endif %}
| <a href="/logout">Logout</a></p>{% endif %}"""

def page(body, **ctx):
    return render_template_string(LAYOUT + body, **ctx)

@app.route("/")
def index():
    return redirect("/orders" if session.get("user") else "/login")

@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        row = db().execute("SELECT * FROM users WHERE username=? AND password=?",
                           (request.form["username"], request.form["password"])).fetchone()
        if row:
            session.update(user=row["username"], uid=row["id"], role=row["role"])
            return redirect("/orders")
        error = "Invalid username or password"
    return page("""<h2>Login</h2><p style="color:red">{{ error }}</p>
    <form method="post">Username: <input name="username"><br><br>
    Password: <input name="password" type="password"><br><br>
    <button>Login</button></form>""", error=error)

@app.route("/orders")
def orders():
    if not session.get("user"):
        return redirect("/login")
    q = request.args.get("q", "")
    # intentionally unsafe string-built query (lab only)
    if session["role"] == "admin":
        sql = f"SELECT id, customer, product, status FROM orders WHERE customer LIKE '%{q}%'"
    else:
        sql = (f"SELECT id, customer, product, status FROM orders "
               f"WHERE owner_id={session['uid']} AND customer LIKE '%{q}%'")
    try:
        rows = db().execute(sql).fetchall()
    except Exception as e:
        return page("<h3>Database error</h3><pre>{{ e }}</pre>", e=str(e))
    return page("""<h2>Orders</h2>
    <form>Search customer: <input name="q" value="{{ q }}"><button>Search</button></form><br>
    <table><tr><th>ID</th><th>Customer</th><th>Product</th><th>Status</th></tr>
    {% for r in rows %}<tr><td><a href="/orders/{{ r[0] }}">{{ r[0] }}</a></td>
    <td>{{ r[1] }}</td><td>{{ r[2] }}</td><td>{{ r[3] }}</td></tr>{% endfor %}</table>""",
                rows=rows, q=q)

@app.route("/orders/<int:order_id>")
def order_detail(order_id):
    if not session.get("user"):
        return redirect("/login")
    # intentionally no ownership check (lab only)
    o = db().execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
    if not o:
        return page("<h3>Order not found</h3>"), 404
    return page("""<h2>Order #{{ o['id'] }}</h2><table>
    <tr><th>Customer</th><td>{{ o['customer'] }}</td></tr>
    <tr><th>Product</th><td>{{ o['product'] }}</td></tr>
    <tr><th>Quantity</th><td>{{ o['quantity'] }}</td></tr>
    <tr><th>Amount</th><td>{{ o['amount'] }}</td></tr>
    <tr><th>Status</th><td>{{ o['status'] }}</td></tr>
    <tr><th>Date</th><td>{{ o['order_date'] }}</td></tr>
    <tr><th>Notes</th><td>{{ o['notes'] }}</td></tr></table>""", o=o)

@app.route("/admin")
def admin():
    if session.get("role") != "admin":
        return page("<h3>403 - Admins only</h3>"), 403
    conn = db()
    users = conn.execute("SELECT id, username, role FROM users").fetchall()
    total = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    return page("""<h2>Admin</h2><p>Total orders: {{ total }}</p>
    <table><tr><th>ID</th><th>Username</th><th>Role</th></tr>
    {% for u in users %}<tr><td>{{ u[0] }}</td><td>{{ u[1] }}</td><td>{{ u[2] }}</td></tr>{% endfor %}</table>""",
                users=users, total=total)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)