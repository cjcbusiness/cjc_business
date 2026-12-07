import os
import sqlite3
import uuid
import smtplib
from email.message import EmailMessage
from functools import wraps
from datetime import datetime
from urllib.parse import quote
from flask import Flask, request, redirect, url_for, session, flash, render_template_string, send_from_directory, abort
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'MUDE-ESTA-CHAVE-SECRETA-ANTES-DE-PUBLICAR')
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.environ.get('DATABASE_PATH', os.path.join(BASE_DIR, 'cjc_business.db'))
UPLOAD_DIR = os.path.join(BASE_DIR, 'uploads')
os.makedirs(UPLOAD_DIR, exist_ok=True)
ALLOWED = {'pdf', 'png', 'jpg', 'jpeg', 'webp'}
WHATSAPP = '258875233928'
WHATSAPP_GROUP = 'https://chat.whatsapp.com/DsBAD3HQfgo6U25RSaF3mV?s=cl&p=a&mlu=4&ilr=4&iam=2'
ATENDIMENTO = '875 233 928'
DIRETOR = '842 614 277 / 835 089 150'
LOCAL = 'Maputo, Hulene A, perto da paragem Casa Branca'
ADMIN_EMAIL = os.environ.get('ADMIN_EMAIL', 'admin@cjc.co.mz')
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'Cjc@2026!')
TAXA_DOMESTICOS = 250
TAXA_OUTRAS_AREAS = 450

CSS = '''
:root{--green:#087a42;--green-dark:#04552f;--red:#d51d36;--yellow:#f5d000;--ink:#17231c;--muted:#68766e;--paper:#f3f7f4;--line:#e1e9e3;--shadow:0 12px 34px rgba(16,45,28,.09)}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:radial-gradient(circle at top right,#e5f3e9 0,transparent 34%),var(--paper);color:var(--ink);font-family:Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",Arial,sans-serif;line-height:1.6}
header{position:relative;overflow:hidden;background:linear-gradient(125deg,#064d2b 0%,#087a42 58%,#119653 100%);color:#fff;padding:28px 5% 30px;text-align:center;border-bottom:7px solid var(--yellow)}header:before,header:after{content:"";position:absolute;border-radius:50%;background:#ffffff0c;pointer-events:none}header:before{width:280px;height:280px;left:-100px;top:-160px}header:after{width:360px;height:360px;right:-130px;bottom:-250px}
header h1{position:relative;margin:0;font-size:clamp(27px,4vw,42px);font-weight:850;letter-spacing:2px;text-shadow:0 2px 10px #0003}header p{position:relative;margin:5px 0 10px;color:#e4f5e9;font-size:15px}.brand-flag{position:relative;display:block;width:230px;max-width:75%;height:auto;margin:15px auto 8px;border:4px solid #fff;box-shadow:0 9px 26px #001c0d66;border-radius:8px;background:#fff}.flag-caption{position:relative;font-size:11px;letter-spacing:2px;text-transform:uppercase;font-weight:800;color:#fff}
nav{position:sticky;top:0;z-index:20;background:#101713f5;backdrop-filter:blur(12px);padding:13px 4%;display:flex;gap:8px 20px;flex-wrap:wrap;justify-content:center;border-bottom:3px solid var(--red);box-shadow:0 6px 18px #0002}nav a{color:#f5fff7;text-decoration:none;font-weight:700;font-size:13px;padding:8px 10px;border-radius:8px;transition:.2s}nav a:hover{color:var(--yellow);background:#ffffff12;transform:translateY(-1px)}
.container{width:min(1160px,92%);margin:32px auto;min-height:55vh}.card{background:#fff;border:1px solid var(--line);border-radius:18px;padding:clamp(18px,3vw,28px);margin:18px 0;box-shadow:var(--shadow);border-top:4px solid var(--green);transition:transform .2s,box-shadow .2s}.card:hover{box-shadow:0 16px 38px rgba(16,45,28,.12)}.card h2,.card h3{margin-top:0;color:var(--green-dark);line-height:1.25}h2{font-size:clamp(23px,3vw,30px);letter-spacing:-.5px}h3{font-size:20px}p{margin:9px 0 14px}
.hero{position:relative;overflow:hidden;background:linear-gradient(125deg,#075b32,#0b8a4b);color:#fff;text-align:center;padding:clamp(32px,6vw,62px) 24px;border-radius:24px;border:1px solid #ffffff40;border-bottom:7px solid var(--yellow);box-shadow:0 18px 42px #064d2b2b}.hero h2{color:#fff;font-size:clamp(27px,4vw,42px);margin:0 0 12px}.hero p{color:#e8f7ed;max-width:680px;margin:0 auto 20px}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;border:0;border-radius:10px;background:linear-gradient(135deg,#087a42,#056334);color:#fff;padding:12px 18px;text-decoration:none;cursor:pointer;font-weight:750;font-size:14px;margin:5px 4px;box-shadow:0 5px 12px #087a4225;transition:.2s}.btn:hover{filter:brightness(1.07);transform:translateY(-2px);box-shadow:0 8px 18px #087a4230}.blue{background:#17231c}.red{background:var(--red)}.orange{background:#b77905;color:#fff}
input,select,textarea{width:100%;padding:13px 14px;margin:7px 0 16px;border:1px solid #d5e0d8;border-radius:10px;background:#fbfdfb;color:var(--ink);font:inherit;font-size:15px;outline:none;transition:border .2s,box-shadow .2s}input:focus,select:focus,textarea:focus{border-color:var(--green);box-shadow:0 0 0 4px #087a4215;background:#fff}input[type=file]{padding:10px;background:#f5faf6}input[type=checkbox]{width:auto;margin-right:8px;accent-color:var(--green)}label{display:block;font-weight:750;font-size:13px;color:#34463a;margin-top:5px}form{margin-top:14px}form .btn{margin-top:8px}
table{width:100%;border-collapse:separate;border-spacing:0;background:white;border-radius:12px;overflow:hidden;border:1px solid var(--line)}th,td{padding:13px 14px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}th{background:#eaf5ed;color:#145b34;font-size:13px}tr:last-child td{border-bottom:0}
.notice{padding:14px 17px;background:#fff7d8;border:1px solid #f2df8a;border-left:5px solid var(--yellow);border-radius:12px;margin:14px 0;color:#5d4b08}.success{background:#e8f7ed;border-color:#b9e3c6;color:#145b34}.muted{color:var(--muted);font-size:14px}footer{background:linear-gradient(120deg,#101713,#1d2b22);color:#e9f4ec;padding:30px 5%;line-height:1.9;margin-top:55px;border-top:6px solid var(--green)}footer a{color:var(--yellow);font-weight:650}.price{font-size:28px;color:var(--green);font-weight:850}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));gap:18px;align-items:stretch}.grid>.card{margin:0}.tag{display:inline-flex;align-items:center;padding:5px 11px;border-radius:30px;background:#e7f5eb;color:#176139;font-size:12px;font-weight:800;border:1px solid #d0ead8}hr{border:0;border-top:1px solid var(--line);margin:25px 0}
.profile-hero{display:flex;align-items:center;gap:20px;flex-wrap:wrap;padding:22px;border-radius:16px;background:linear-gradient(120deg,#e8f5ec,#f8fcf9);border:1px solid #d8eadf;margin:18px 0}.profile-avatar{width:104px;height:104px;border-radius:22px;object-fit:cover;border:4px solid #fff;box-shadow:0 5px 16px #0002;background:#dcebe0}.profile-avatar-placeholder{width:104px;height:104px;border-radius:22px;background:linear-gradient(135deg,#087a42,#17231c);color:#fff;display:grid;place-items:center;font-size:36px;font-weight:850;border:4px solid #fff;box-shadow:0 5px 16px #0002}.dashboard-head{padding:25px;border-radius:18px;background:linear-gradient(120deg,#075b32,#0a8c4a);color:white;margin-bottom:20px;box-shadow:var(--shadow)}.dashboard-head h2{color:#fff;margin:0}.dashboard-head p{color:#e5f5e9;margin-bottom:0}.action-card{display:flex;flex-direction:column;justify-content:space-between;min-height:175px}
@media(max-width:650px){nav{position:relative;gap:5px;padding:10px}nav a{font-size:12px;padding:7px}.container{width:94%;margin:20px auto}.card{border-radius:14px;padding:18px;margin:13px 0}.hero{border-radius:17px}.brand-flag{width:190px}th,td{font-size:12px;padding:8px}.profile-hero{gap:13px}.profile-avatar,.profile-avatar-placeholder{width:82px;height:82px}}
'''

BASE = '''<!doctype html><html lang="pt"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{{ title }} | CJC BUSINESS</title><style>''' + CSS + '''</style></head><body>
<header>
<h1>CJC BUSINESS</h1>
<p>Emprego, recrutamento e preparação de candidaturas</p>
<svg class="brand-flag" viewBox="0 0 360 216" role="img" aria-label="Bandeira de Moçambique e emblema nacional estilizado">
  <rect width="360" height="216" fill="#fce100"/>
  <rect x="0" y="0" width="360" height="69" fill="#009739"/>
  <rect x="0" y="73" width="360" height="70" fill="#111111"/>
  <rect x="0" y="147" width="360" height="69" fill="#fce100"/>
  <rect x="0" y="69" width="360" height="4" fill="#ffffff"/>
  <rect x="0" y="143" width="360" height="4" fill="#ffffff"/>
  <path d="M0 0 L150 108 L0 216 Z" fill="#d21034"/>
  <path d="M66 70 L75 91 L98 92 L80 106 L87 128 L66 115 L46 128 L53 106 L35 92 L58 91 Z" fill="#fce100" stroke="#fce100" stroke-width="2"/>
  <!-- Emblema nacional estilizado: livro, enxada e espingarda -->
  <g stroke="#fce100" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" fill="none">
    <path d="M113 105 L290 130 L321 130"/>
    <path d="M155 112 L142 151 L161 155 L180 116"/>
    <path d="M225 121 L220 153 L240 157 L247 124"/>
    <path d="M197 82 L153 166"/>
    <path d="M185 78 L213 92 L202 111 L174 96 Z" fill="#fce100"/>
  </g>
  <path d="M160 166 Q180 153 200 166 L200 190 Q180 178 160 190 Z" fill="#fce100" stroke="#fce100" stroke-width="3"/>
  <path d="M200 166 Q220 153 240 166 L240 190 Q220 178 200 190 Z" fill="#fce100" stroke="#fce100" stroke-width="3"/>
  <path d="M200 166 L200 191" stroke="#d21034" stroke-width="3"/>
</svg>
<div class="flag-caption">Unidade • Trabalho • Desenvolvimento</div>
</header>
<nav><a href="{{ url_for('home') }}">Início</a><a href="{{ url_for('vacancies') }}">Vagas</a><a href="{{ url_for('worker_register') }}">Candidato</a><a href="{{ url_for('employer_register') }}">Empregador</a><a href="{{ url_for('cv_service') }}">Serviços de CV</a><a href="{{ url_for('contact') }}">Contactos</a>{% if session.get('user_id') %}<a href="{{ url_for('dashboard') }}">Minha área</a><a href="{{ url_for('logout') }}">Sair</a>{% else %}<a href="{{ url_for('login') }}">Entrar</a>{% endif %}{% if session.get('admin') %}<a href="{{ url_for('admin') }}">Administração</a>{% endif %}</nav>
<main class="container">{% with messages=get_flashed_messages() %}{% for m in messages %}<div class="notice">{{ m }}</div>{% endfor %}{% endwith %}{{ body|safe }}</main>
<footer><b>CJC BUSINESS</b><br>Localização: ''' + LOCAL + '''<br>Atendimento: ''' + ATENDIMENTO + '''<br>Director: ''' + DIRETOR + '''<br><a href="https://wa.me/''' + WHATSAPP + '''">WhatsApp CJC BUSINESS</a><br><a href="''' + WHATSAPP_GROUP + '''" target="_blank">Entrar no grupo WhatsApp</a><br><a href="/termos">Termos e condições</a><br>© CJC BUSINESS</footer></body></html>'''

def db():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    c.execute('PRAGMA foreign_keys=ON')
    return c

def init_db():
    c = db()
    c.executescript('''
    CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL, phone TEXT NOT NULL, password TEXT NOT NULL, role TEXT NOT NULL, accepted_terms INTEGER DEFAULT 0, terms_version TEXT DEFAULT '2026-12', created_at TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS worker_profiles(user_id INTEGER PRIMARY KEY, birth_date TEXT, gender TEXT, marital_status TEXT, nationality TEXT, province TEXT, city TEXT, neighborhood TEXT, education TEXT, certificates TEXT, profession TEXT, experience TEXT, skills TEXT, languages TEXT, references_info TEXT, availability TEXT, bio TEXT, photo TEXT, cv_file TEXT, bi_file TEXT, health_file TEXT, nuit TEXT, FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE);
    CREATE TABLE IF NOT EXISTS employer_profiles(user_id INTEGER PRIMARY KEY, company TEXT, responsible TEXT, address TEXT, province TEXT, city TEXT, neighborhood TEXT, business_area TEXT, nuit TEXT, FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE);
    CREATE TABLE IF NOT EXISTS vacancies(id INTEGER PRIMARY KEY AUTOINCREMENT, employer_id INTEGER NOT NULL, title TEXT NOT NULL, area TEXT NOT NULL, category TEXT NOT NULL, location TEXT NOT NULL, salary TEXT, schedule TEXT, requirements TEXT, description TEXT, contact TEXT, fee INTEGER NOT NULL, payment_status TEXT DEFAULT 'pendente', status TEXT DEFAULT 'pendente', created_at TEXT DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY(employer_id) REFERENCES users(id));
    CREATE TABLE IF NOT EXISTS applications(id INTEGER PRIMARY KEY AUTOINCREMENT, vacancy_id INTEGER NOT NULL, worker_id INTEGER NOT NULL, message TEXT, status TEXT DEFAULT 'recebida', created_at TEXT DEFAULT CURRENT_TIMESTAMP, UNIQUE(vacancy_id,worker_id), FOREIGN KEY(vacancy_id) REFERENCES vacancies(id), FOREIGN KEY(worker_id) REFERENCES users(id));
    CREATE TABLE IF NOT EXISTS payments(id INTEGER PRIMARY KEY AUTOINCREMENT, vacancy_id INTEGER NOT NULL, employer_id INTEGER NOT NULL, amount INTEGER NOT NULL, method TEXT, reference TEXT, status TEXT DEFAULT 'pendente', confirmed_by INTEGER, created_at TEXT DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY(vacancy_id) REFERENCES vacancies(id), FOREIGN KEY(employer_id) REFERENCES users(id));
    CREATE TABLE IF NOT EXISTS cv_requests(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, name TEXT NOT NULL, phone TEXT NOT NULL, service TEXT NOT NULL, amount INTEGER NOT NULL, status TEXT DEFAULT 'novo', created_at TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS notifications(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, title TEXT NOT NULL, message TEXT NOT NULL, is_read INTEGER DEFAULT 0, created_at TEXT DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE);
    ''')
    # Migra bases de dados antigas sem apagar os registos existentes.
    migrations = {
        'users': [('accepted_terms', 'INTEGER DEFAULT 0'), ('terms_version', "TEXT DEFAULT '2026-12'")],
        'worker_profiles': [
            ('marital_status', 'TEXT'), ('nationality', 'TEXT'), ('certificates', 'TEXT'),
            ('skills', 'TEXT'), ('references_info', 'TEXT')
        ],
        'employer_profiles': [('city', 'TEXT'), ('neighborhood', 'TEXT')],
        'applications': [('interview_date', 'TEXT'), ('interview_time', 'TEXT'), ('interview_location', 'TEXT'), ('interview_message', 'TEXT')]
    }
    for table, columns in migrations.items():
        existing = {row['name'] for row in c.execute(f'PRAGMA table_info({table})').fetchall()}
        for column, definition in columns:
            if column not in existing:
                c.execute(f'ALTER TABLE {table} ADD COLUMN {column} {definition}')
    c.commit(); c.close()

def page(title, body):
    return render_template_string(BASE, title=title, body=body)

def login_required(fn):
    @wraps(fn)
    def wrapper(*a, **kw):
        if not session.get('user_id'):
            flash('Entre na sua conta para continuar.')
            return redirect(url_for('login'))
        return fn(*a, **kw)
    return wrapper

def role_required(role):
    def deco(fn):
        @wraps(fn)
        @login_required
        def wrapper(*a, **kw):
            if session.get('role') != role:
                abort(403)
            return fn(*a, **kw)
        return wrapper
    return deco

def admin_required(fn):
    @wraps(fn)
    def wrapper(*a, **kw):
        if not session.get('admin'):
            flash('Acesso reservado à administração.')
            return redirect(url_for('admin_login'))
        return fn(*a, **kw)
    return wrapper

def wa(message):
    return 'https://wa.me/' + WHATSAPP + '?text=' + quote(message)

def add_notification(user_id, title, message):
    c=db(); c.execute('INSERT INTO notifications(user_id,title,message) VALUES(?,?,?)',(user_id,title,message)); c.commit(); c.close()

def send_optional_email(to_address, subject, body):
    # Activar apenas depois de configurar SMTP no servidor através de variáveis de ambiente.
    host=os.environ.get('SMTP_HOST'); user=os.environ.get('SMTP_USER'); password=os.environ.get('SMTP_PASSWORD')
    if not all([host,user,password,to_address]): return False
    try:
        msg=EmailMessage(); msg['Subject']=subject; msg['From']=user; msg['To']=to_address; msg.set_content(body)
        with smtplib.SMTP(host,int(os.environ.get('SMTP_PORT','587')),timeout=15) as server:
            server.starttls(); server.login(user,password); server.send_message(msg)
        return True
    except Exception:
        return False

def save_upload(field, prefix):
    f = request.files.get(field)
    if not f or not f.filename:
        return None
    ext = f.filename.rsplit('.', 1)[-1].lower() if '.' in f.filename else ''
    if ext not in ALLOWED:
        raise ValueError('Formato de ficheiro não permitido. Use PDF, JPG, PNG ou WEBP.')
    name = prefix + '_' + uuid.uuid4().hex + '.' + ext
    f.save(os.path.join(UPLOAD_DIR, name))
    return name

def user_row():
    if not session.get('user_id'): return None
    c=db(); u=c.execute('SELECT * FROM users WHERE id=?',(session['user_id'],)).fetchone(); c.close(); return u

@app.route('/')
def home():
    c=db(); rows=c.execute("SELECT v.*,u.name AS employer_name FROM vacancies v JOIN users u ON u.id=v.employer_id WHERE v.status='ativa' ORDER BY v.id DESC LIMIT 6").fetchall(); c.close()
    body='<section class="hero"><h2>Bem-vindo à CJC BUSINESS</h2><p>Ligamos empregadores a candidatos e ajudamos na preparação de candidaturas.</p><a class="btn" href="/vagas">Consultar vagas</a><a class="btn blue" href="/candidato/registar">Criar perfil de trabalhador</a><a class="btn orange" href="/empregador/registar">Registar empregador</a></section>'
    body+='<div class="grid"><div class="card"><h3>Para trabalhadores</h3><p>Crie o seu perfil, apresente a sua experiência e candidate-se às oportunidades.</p><a class="btn" href="/candidato/registar">Registar trabalhador</a></div><div class="card"><h3>Para empregadores</h3><p>Registe a sua empresa e solicite trabalhadores para as suas vagas.</p><p><b>Taxa por vaga:</b> 250 MT para serviços domésticos e 450 MT para outras áreas.</p><a class="btn" href="/empregador/registar">Registar empregador</a></div></div><h2>Vagas recentes</h2>'
    if rows:
        for v in rows: body+=f'<div class="card"><h3>{v["title"]}</h3><p>{v["category"]} | {v["location"]}</p><p>Salário: {v["salary"] or "A combinar"}</p><a class="btn" href="/vaga/{v["id"]}">Ver vaga</a></div>'
    else: body+='<div class="card">Ainda não existem vagas disponíveis.</div>'
    return page('Início',body)

@app.route('/candidato/registar', methods=['GET','POST'])
def worker_register():
    if request.method=='POST':
        name=request.form.get('name','').strip(); email=request.form.get('email','').strip().lower(); phone=request.form.get('phone','').strip(); password=request.form.get('password','')
        if not all([name,email,phone,password]) or request.form.get('accept_terms') != 'yes': flash('Preencha os campos obrigatórios e aceite os termos e condições.'); return redirect(url_for('worker_register'))
        c=db()
        try:
            cur=c.execute('INSERT INTO users(name,email,phone,password,role,accepted_terms) VALUES(?,?,?,?,?,1)',(name,email,phone,generate_password_hash(password),'worker'))
            c.execute('INSERT INTO worker_profiles(user_id) VALUES(?)',(cur.lastrowid,)); c.commit()
            session.update(user_id=cur.lastrowid,role='worker',name=name); flash('Conta criada. Complete agora o seu perfil.'); return redirect(url_for('worker_profile'))
        except sqlite3.IntegrityError: flash('Este e-mail já está registado.')
        finally: c.close()
    body='''<div class="card"><h2>Registo do trabalhador</h2><form method="post"><label>Nome completo *</label><input name="name" required><label>E-mail *</label><input type="email" name="email" required><label>Telefone/WhatsApp *</label><input name="phone" required><label>Palavra-passe *</label><input type="password" name="password" minlength="6" required><label><input style="width:auto" type="checkbox" name="accept_terms" value="yes" required> Li e aceito os <a href="/termos" target="_blank">termos e condições</a>, incluindo as condições de recrutamento e comissão da CJC BUSINESS.</label><button class="btn">Criar conta</button></form><p>Já tem conta? <a href="/entrar">Entrar</a></p></div>'''
    return page('Registo do trabalhador',body)

@app.route('/empregador/registar', methods=['GET','POST'])
def employer_register():
    if request.method=='POST':
        name=request.form.get('name','').strip(); email=request.form.get('email','').strip().lower(); phone=request.form.get('phone','').strip(); password=request.form.get('password','')
        if not all([name,email,phone,password]) or request.form.get('accept_terms') != 'yes': flash('Preencha os campos obrigatórios e aceite os termos e condições.'); return redirect(url_for('employer_register'))
        c=db()
        try:
            cur=c.execute('INSERT INTO users(name,email,phone,password,role,accepted_terms) VALUES(?,?,?,?,?,1)',(name,email,phone,generate_password_hash(password),'employer'))
            c.execute('INSERT INTO employer_profiles(user_id,company,responsible) VALUES(?,?,?)',(cur.lastrowid,request.form.get('company',''),name)); c.commit()
            session.update(user_id=cur.lastrowid,role='employer',name=name); flash('Cadastro concluído! Este é o seu perfil de empregador. Os dados básicos já estão disponíveis; pode completar os restantes.'); return redirect(url_for('employer_profile'))
        except sqlite3.IntegrityError: flash('Este e-mail já está registado.')
        finally: c.close()
    body='''<div class="card"><h2>Registo do empregador</h2><form method="post"><label>Nome do responsável *</label><input name="name" required><label>Nome da empresa/estabelecimento</label><input name="company"><label>E-mail *</label><input type="email" name="email" required><label>Telefone/WhatsApp *</label><input name="phone" required><label>Palavra-passe *</label><input type="password" name="password" minlength="6" required><label><input style="width:auto" type="checkbox" name="accept_terms" value="yes" required> Li e aceito os <a href="/termos" target="_blank">termos e condições</a>, incluindo taxas e comissão de recrutamento.</label><button class="btn">Criar conta de empregador</button></form></div>'''
    return page('Registo do empregador',body)

@app.route('/entrar',methods=['GET','POST'])
def login():
    if request.method=='POST':
        email=request.form.get('email','').strip().lower(); password=request.form.get('password','')
        c=db(); u=c.execute('SELECT * FROM users WHERE email=?',(email,)).fetchone(); c.close()
        if u and check_password_hash(u['password'],password):
            session.update(user_id=u['id'],role=u['role'],name=u['name']); return redirect(url_for('dashboard'))
        flash('E-mail ou palavra-passe incorrectos.')
    return page('Entrar','''<div class="card"><h2>Entrar na conta</h2><form method="post"><label>E-mail</label><input type="email" name="email" required><label>Palavra-passe</label><input type="password" name="password" required><button class="btn">Entrar</button></form></div>''')

@app.route('/sair')
def logout(): session.clear(); flash('Sessão terminada.'); return redirect(url_for('home'))

@app.route('/minha-area')
@login_required
def dashboard():
    u=user_row(); role_label="Empregador" if u["role"]=="employer" else "Trabalhador"
    body=f'<section class="dashboard-head"><span class="tag">Área pessoal • {role_label}</span><h2>Bem-vindo(a), {u["name"]}</h2><p>Gerencie o seu perfil, acompanhe oportunidades e mantenha os seus dados actualizados.</p></section><div class="grid">'
    if u['role']=='worker':
        cards=[('Meu perfil profissional','Actualize a sua fotografia, profissão, experiência e CV.','/meu-perfil','Editar perfil'),('Encontrar oportunidades','Consulte as vagas disponíveis e envie candidaturas.','/vagas','Procurar vagas'),('Minhas candidaturas','Acompanhe o estado das candidaturas enviadas.','/minhas-candidaturas','Ver candidaturas'),('Mensagens e entrevistas','Consulte convites e informações importantes.','/minhas-mensagens','Abrir mensagens')]
    else:
        cards=[('Perfil da empresa','Veja e actualize os dados básicos da sua empresa.','/perfil-empregador','Ver perfil'),('Publicar uma vaga','Solicite trabalhadores e indique os requisitos.','/vaga/nova','Publicar vaga'),('Candidatos e entrevistas','Acompanhe os candidatos das suas vagas.','/minhas-vagas','Ver candidatos'),('Vagas e pagamentos','Consulte os seus pedidos e o estado dos pagamentos.','/minhas-vagas','Gerir vagas')]
    for title,desc,href,label in cards: body+=f'<div class="card action-card"><div><span class="tag">CJC BUSINESS</span><h3>{title}</h3><p>{desc}</p></div><div><a class="btn" href="{href}">{label} →</a></div></div>'
    body+='</div>'; return page('Minha área',body)

@app.route('/meu-perfil',methods=['GET','POST'])
@role_required('worker')
def worker_profile():
    c=db(); p=c.execute('SELECT u.name,u.email,u.phone,p.* FROM users u JOIN worker_profiles p ON p.user_id=u.id WHERE u.id=?',(session['user_id'],)).fetchone()
    if request.method=='POST':
        try:
            photo=save_upload('photo','photo'); cv=save_upload('cv_file','cv'); bi=save_upload('bi_file','bi'); health=save_upload('health_file','health')
        except ValueError as e: c.close(); flash(str(e)); return redirect(url_for('worker_profile'))
        c.execute('UPDATE users SET name=?,phone=? WHERE id=?',(request.form.get('name','').strip(),request.form.get('phone','').strip(),session['user_id']))
        c.execute('''UPDATE worker_profiles SET birth_date=?,gender=?,marital_status=?,nationality=?,province=?,city=?,neighborhood=?,education=?,certificates=?,profession=?,experience=?,skills=?,languages=?,references_info=?,availability=?,bio=?,nuit=?,photo=COALESCE(?,photo),cv_file=COALESCE(?,cv_file),bi_file=COALESCE(?,bi_file),health_file=COALESCE(?,health_file) WHERE user_id=?''',(
            request.form.get('birth_date'),request.form.get('gender'),request.form.get('marital_status'),request.form.get('nationality'),request.form.get('province'),request.form.get('city'),request.form.get('neighborhood'),request.form.get('education'),request.form.get('certificates'),request.form.get('profession'),request.form.get('experience'),request.form.get('skills'),request.form.get('languages'),request.form.get('references_info'),request.form.get('availability'),request.form.get('bio'),request.form.get('nuit'),photo,cv,bi,health,session['user_id']))
        c.commit(); c.close(); session['name']=request.form.get('name',''); flash('Perfil actualizado com sucesso.'); return redirect(url_for('dashboard'))
    c.close()
    def val(k): return p[k] or ''
    body=f'''<div class="card"><h2>O meu perfil profissional</h2><p class="muted">Preencha os seus dados com atenção. O perfil ajuda os empregadores a conhecer as suas qualificações. Envie BI e outros documentos pessoais apenas quando forem necessários para uma candidatura.</p>{('<img src="/foto/'+p['photo']+'" alt="Fotografia do trabalhador" style="width:125px;height:125px;object-fit:cover;border-radius:22px;border:4px solid #fff;box-shadow:0 5px 16px #0002">') if p['photo'] else ''}<form method="post" enctype="multipart/form-data"><label>Nome completo *</label><input name="name" value="{p['name']}" required><label>Telefone/WhatsApp *</label><input name="phone" value="{p['phone']}" required><label>E-mail</label><input value="{p['email']}" disabled><label>Data de nascimento</label><input type="date" name="birth_date" value="{val('birth_date')}"><label>Género</label><select name="gender"><option value="">Seleccione</option><option {'selected' if val('gender')=='Feminino' else ''}>Feminino</option><option {'selected' if val('gender')=='Masculino' else ''}>Masculino</option><option {'selected' if val('gender')=='Outro' else ''}>Outro</option></select><label>Estado civil</label><input name="marital_status" value="{val('marital_status')}"><label>Nacionalidade</label><input name="nationality" value="{val('nationality')}"><label>Província</label><input name="province" value="{val('province')}"><label>Cidade/distrito</label><input name="city" value="{val('city')}"><label>Bairro</label><input name="neighborhood" value="{val('neighborhood')}"><label>Nível de escolaridade</label><input name="education" value="{val('education')}"><label>Cursos e certificados</label><textarea name="certificates" rows="3">{val('certificates')}</textarea><label>Profissão/área pretendida</label><input name="profession" value="{val('profession')}"><label>Experiência profissional (empresas, funções e períodos)</label><textarea name="experience" rows="4">{val('experience')}</textarea><label>Competências</label><textarea name="skills" rows="3">{val('skills')}</textarea><label>Línguas e nível de domínio</label><input name="languages" value="{val('languages')}"><label>Referências profissionais (opcional)</label><textarea name="references_info" rows="3">{val('references_info')}</textarea><label>Disponibilidade</label><input name="availability" value="{val('availability')}"><label>Apresentação pessoal</label><textarea name="bio" rows="3">{val('bio')}</textarea><label>NUIT (opcional)</label><input name="nuit" value="{val('nuit')}"><label>Fotografia de perfil</label><input type="file" name="photo" accept=".jpg,.jpeg,.png,.webp"><label>CV existente (PDF, JPG ou PNG)</label><input type="file" name="cv_file" accept=".pdf,.jpg,.jpeg,.png,.webp"><label>BI (opcional)</label><input type="file" name="bi_file" accept=".pdf,.jpg,.jpeg,.png,.webp"><label>Cartão de saúde (quando necessário)</label><input type="file" name="health_file" accept=".pdf,.jpg,.jpeg,.png,.webp"><button class="btn">Guardar o meu perfil</button></form><p>Não tem CV? <a href="/servicos-cv">Solicite um CV normal por 85 MT ou profissional por 130 MT.</a></p></div>'''
    return page('Perfil do trabalhador',body)

@app.route('/perfil-empregador',methods=['GET','POST'])
@role_required('employer')
def employer_profile():
    c=db()
    p=c.execute('SELECT ep.*,u.name,u.email,u.phone FROM employer_profiles ep JOIN users u ON u.id=ep.user_id WHERE ep.user_id=?',(session['user_id'],)).fetchone()
    if request.method=='POST':
        responsible=request.form.get('responsible','').strip()
        phone=request.form.get('phone','').strip()
        c.execute('UPDATE users SET name=?,phone=? WHERE id=?',(responsible,phone,session['user_id']))
        c.execute('UPDATE employer_profiles SET company=?,responsible=?,address=?,province=?,city=?,neighborhood=?,business_area=?,nuit=? WHERE user_id=?',(request.form.get('company','').strip(),responsible,request.form.get('address','').strip(),request.form.get('province','').strip(),request.form.get('city','').strip(),request.form.get('neighborhood','').strip(),request.form.get('business_area','').strip(),request.form.get('nuit','').strip(),session['user_id']))
        c.commit(); c.close(); session['name']=responsible; flash('Perfil do empregador actualizado com sucesso.'); return redirect(url_for('employer_profile'))
    c.close()
    def v(k): return p[k] or ''
    company=v('company') or 'Empresa/estabelecimento ainda não indicado'
    address=', '.join(x for x in [v('neighborhood'),v('city'),v('province')] if x) or 'Localização ainda não indicada'
    body=f'''<div class="card">
    <h2>Perfil do empregador</h2>
    <p class="muted">O seu perfil foi criado com os dados básicos do cadastro. Pode completar ou actualizar as informações abaixo sempre que necessário.</p>
    <div class="profile-hero"><div class="profile-avatar-placeholder">{(p['name'] or 'E')[:1].upper()}</div><div><span class="tag">Perfil de empregador</span><h2 style="margin:8px 0 2px">{company}</h2><p class="muted" style="margin:0">Responsável: {p['name'] or 'Não indicado'} · {address}</p></div></div>
    <div class="grid">
      <div class="card"><h3>Informações básicas</h3><p><b>Responsável:</b><br>{p['name'] or 'Não indicado'}</p><p><b>E-mail:</b><br>{p['email']}</p><p><b>Telefone/WhatsApp:</b><br>{p['phone'] or 'Não indicado'}</p><p><b>Localização:</b><br>{address}</p></div>
      <div class="card"><h3>Área de gestão</h3><p>Publique oportunidades, consulte candidatos e marque entrevistas directamente pela plataforma.</p><a class="btn blue" href="/vaga/nova">＋ Publicar uma vaga</a><a class="btn" href="/minhas-vagas">Ver os meus pedidos →</a></div>
    </div>
    <hr>
    <h3>Editar / completar informações</h3>
    <form method="post"><label>Nome da empresa/estabelecimento</label><input name="company" value="{v('company')}" placeholder="Nome da empresa ou estabelecimento"><label>Nome do responsável *</label><input name="responsible" value="{p['name'] or ''}" required><label>Telefone/WhatsApp *</label><input name="phone" value="{p['phone'] or ''}" required><label>Endereço</label><input name="address" value="{v('address')}" placeholder="Rua, avenida ou referência"><label>Província</label><input name="province" value="{v('province')}"><label>Cidade/distrito</label><input name="city" value="{v('city')}"><label>Bairro</label><input name="neighborhood" value="{v('neighborhood')}"><label>Área de actividade</label><input name="business_area" value="{v('business_area')}" placeholder="Ex.: Hotelaria, restauração, comércio"><label>NUIT (opcional)</label><input name="nuit" value="{v('nuit')}"><button class="btn">Guardar alterações do perfil</button></form>
    </div>'''
    return page('Perfil do empregador',body)

@app.route('/vaga/nova',methods=['GET','POST'])
@role_required('employer')
def new_vacancy():
    if request.method=='POST':
        category=request.form.get('category','').strip(); fee=TAXA_DOMESTICOS if category=='Serviços domésticos' else TAXA_OUTRAS_AREAS
        title=request.form.get('title','').strip(); area=request.form.get('area','').strip(); location=request.form.get('location','').strip()
        if not all([title,category,area,location]): flash('Preencha o título, categoria, área e localização.'); return redirect(url_for('new_vacancy'))
        c=db(); cur=c.execute('''INSERT INTO vacancies(employer_id,title,area,category,location,salary,schedule,requirements,description,contact,fee) VALUES(?,?,?,?,?,?,?,?,?,?,?)''',(session['user_id'],title,area,category,location,request.form.get('salary'),request.form.get('schedule'),request.form.get('requirements'),request.form.get('description'),request.form.get('contact'),fee)); vid=cur.lastrowid
        c.execute('INSERT INTO payments(vacancy_id,employer_id,amount) VALUES(?,?,?)',(vid,session['user_id'],fee)); c.commit(); c.close()
        flash(f'Pedido registado. Taxa de {fee} MT. A vaga ficará pendente até a CJC BUSINESS confirmar o pagamento.')
        return redirect(url_for('my_vacancies'))
    body=f'''<div class="card"><h2>Solicitar trabalhador / publicar vaga</h2><div class="notice"><b>Taxas por cada vaga solicitada:</b><br>Serviços domésticos: {TAXA_DOMESTICOS} MT<br>Outras áreas: {TAXA_OUTRAS_AREAS} MT</div><form method="post"><label>Título da vaga *</label><input name="title" placeholder="Ex.: Empregada doméstica" required><label>Categoria *</label><select name="category" required><option value="">Seleccione</option><option>Serviços domésticos</option><option>Outras áreas</option></select><label>Profissão/área *</label><input name="area" placeholder="Ex.: Babá, cozinheira, recepcionista" required><label>Localização *</label><input name="location" required><label>Salário</label><input name="salary" placeholder="Ex.: 6.000 MT"><label>Horário</label><input name="schedule"><label>Requisitos</label><textarea name="requirements" rows="3"></textarea><label>Descrição e tarefas</label><textarea name="description" rows="4"></textarea><label>Contacto para candidatura</label><input name="contact"><button class="btn">Enviar pedido de recrutamento</button></form></div>'''
    return page('Nova vaga',body)

@app.route('/minhas-vagas')
@role_required('employer')
def my_vacancies():
    c=db(); rows=c.execute('SELECT v.*,p.status AS pay_status FROM vacancies v LEFT JOIN payments p ON p.vacancy_id=v.id WHERE v.employer_id=? ORDER BY v.id DESC',(session['user_id'],)).fetchall(); c.close()
    body='<h2>As minhas vagas e pagamentos</h2>'
    for x in rows:
        body+=f'''<div class="card"><h3>{x['title']}</h3><p>{x['category']} — {x['location']}</p><p>Taxa: <b>{x['fee']} MT</b></p><p>Pagamento: <span class="tag">{x['pay_status'] or 'pendente'}</span> | Vaga: <span class="tag">{x['status']}</span></p>'''
        if x['pay_status']!='confirmado':
            msg=f"Bom dia, CJC BUSINESS. Solicito instruções para pagar a taxa de {x['fee']} MT da vaga {x['title']} (pedido #{x['id']})."
            body+=f'<a class="btn" target="_blank" href="{wa(msg)}">Pedir dados de pagamento no WhatsApp</a>'
        body+=f'<a class="btn blue" href="/empregador/candidatos/{x["id"]}">Ver candidatos</a></div>'
    if not rows: body+='<div class="card">Ainda não solicitou nenhuma vaga.</div>'
    return page('Minhas vagas',body)

@app.route('/vagas')
def vacancies():
    c=db(); rows=c.execute("SELECT v.*,u.name AS employer_name FROM vacancies v JOIN users u ON u.id=v.employer_id WHERE v.status='ativa' ORDER BY v.id DESC").fetchall(); c.close()
    body='<h2>Vagas disponíveis</h2>'
    for x in rows: body+=f'<div class="card"><h3>{x["title"]}</h3><p>{x["category"]} | {x["area"]}</p><p>Local: {x["location"]} | Salário: {x["salary"] or "A combinar"}</p><a class="btn" href="/vaga/{x["id"]}">Ver detalhes e candidatar</a></div>'
    if not rows: body+='<div class="card">Não existem vagas activas neste momento.</div>'
    return page('Vagas',body)

@app.route('/vaga/<int:vid>')
def vacancy_detail(vid):
    c=db(); x=c.execute("SELECT * FROM vacancies WHERE id=? AND status='ativa'",(vid,)).fetchone(); c.close()
    if not x: abort(404)
    body=f'<div class="card"><h2>{x["title"]}</h2><p><b>Categoria:</b> {x["category"]}</p><p><b>Área:</b> {x["area"]}</p><p><b>Local:</b> {x["location"]}</p><p><b>Salário:</b> {x["salary"] or "A combinar"}</p><p><b>Horário:</b> {x["schedule"] or "A combinar"}</p><p><b>Requisitos:</b><br>{x["requirements"] or "A confirmar"}</p><p><b>Descrição:</b><br>{x["description"] or "A confirmar"}</p>'
    if session.get('role')=='worker': body+=f'<form method="post" action="/candidatar/{vid}"><label>Mensagem ao empregador (opcional)</label><textarea name="message" rows="3"></textarea><button class="btn">Enviar candidatura</button></form>'
    elif not session.get('user_id'): body+='<p>Para se candidatar, <a href="/candidato/registar">crie uma conta de trabalhador</a> ou <a href="/entrar">entre</a>.</p>'
    body+='</div>'; return page('Detalhe da vaga',body)

@app.route('/candidatar/<int:vid>',methods=['POST'])
@role_required('worker')
def apply(vid):
    c=db(); v=c.execute("SELECT id FROM vacancies WHERE id=? AND status='ativa'",(vid,)).fetchone()
    if not v: c.close(); flash('Esta vaga já não está disponível.'); return redirect(url_for('vacancies'))
    try: c.execute('INSERT INTO applications(vacancy_id,worker_id,message) VALUES(?,?,?)',(vid,session['user_id'],request.form.get('message',''))); c.commit(); flash('Candidatura enviada com sucesso.')
    except sqlite3.IntegrityError: flash('Já enviou candidatura para esta vaga.')
    c.close(); return redirect(url_for('my_applications'))

@app.route('/minhas-candidaturas')
@role_required('worker')
def my_applications():
    c=db(); rows=c.execute('SELECT a.*,v.title,v.location,u.name AS employer_name FROM applications a JOIN vacancies v ON v.id=a.vacancy_id JOIN users u ON u.id=v.employer_id WHERE a.worker_id=? ORDER BY a.id DESC',(session['user_id'],)).fetchall(); c.close()
    body='<h2>As minhas candidaturas</h2>'
    for x in rows:
        interview=''
        if x['interview_date']:
            interview=f'<div class="notice"><b>Convite para entrevista</b><br>Data: {x["interview_date"]}<br>Hora: {x["interview_time"] or "A combinar"}<br>Local: {x["interview_location"] or "A confirmar"}<br>{x["interview_message"] or ""}</div>'
        body+=f'<div class="card"><b>{x["title"]}</b><p>Empregador: {x["employer_name"]}</p><p>{x["location"]}</p><p>Estado: <b>{x["status"]}</b></p>{interview}</div>'
    if not rows: body+='<div class="card">Ainda não enviou candidaturas.</div>'
    body+='<a class="btn red" href="/minhas-mensagens">Ver mensagens e entrevistas</a>'
    return page('Minhas candidaturas',body)

@app.route('/minhas-mensagens')
@role_required('worker')
def worker_messages():
    c=db(); rows=c.execute('SELECT * FROM notifications WHERE user_id=? ORDER BY id DESC',(session['user_id'],)).fetchall(); c.execute('UPDATE notifications SET is_read=1 WHERE user_id=?',(session['user_id'],)); c.commit(); c.close()
    body='<div class="card"><h2>Mensagens e entrevistas</h2><p>Os convites e as mensagens dos empregadores e da CJC BUSINESS aparecem aqui.</p></div>'
    for n in rows: body+=f'<div class="card"><h3>{n["title"]}</h3><p>{n["message"]}</p><small>{n["created_at"]}</small></div>'
    if not rows: body+='<div class="card">Ainda não tem mensagens ou convites.</div>'
    return page('Mensagens',body)

@app.route('/empregador/candidatos/<int:vid>')
@role_required('employer')
def employer_candidates(vid):
    c=db(); v=c.execute('SELECT * FROM vacancies WHERE id=? AND employer_id=?',(vid,session['user_id'])).fetchone()
    if not v: c.close(); abort(404)
    rows=c.execute('SELECT a.*,u.name,u.email,u.phone,p.province,p.city,p.neighborhood,p.education,p.profession,p.experience,p.languages,p.availability,p.bio,p.photo,p.cv_file FROM applications a JOIN users u ON u.id=a.worker_id LEFT JOIN worker_profiles p ON p.user_id=u.id WHERE a.vacancy_id=? ORDER BY a.id DESC',(vid,)).fetchall(); c.close()
    body=f'<h2>Candidatos: {v["title"]}</h2><p>Veja o perfil dos candidatos que responderam a esta vaga.</p>'
    for x in rows:
        photo=f'<img src="/foto/{x["photo"]}" alt="Fotografia de perfil" style="width:112px;height:112px;object-fit:cover;border-radius:22px;border:4px solid #fff;box-shadow:0 5px 16px #0002">' if x['photo'] else '<div class="tag">Fotografia não adicionada</div>'
        cv_link=f'<a class="btn" href="/cv-candidato/{x["id"]}">Consultar / descarregar CV</a>' if x['cv_file'] else '<p><i>O candidato ainda não anexou CV.</i></p>'
        interview=f'''<form method="post" action="/empregador/candidatura/{x['id']}/entrevista"><h4>Marcar entrevista</h4><label>Data</label><input type="date" name="interview_date" required><label>Hora</label><input type="time" name="interview_time" required><label>Local</label><input name="interview_location" placeholder="Endereço ou local" required><label>Mensagem ao candidato</label><textarea name="interview_message" rows="3" placeholder="Informações adicionais"></textarea><button class="btn red">Enviar convite de entrevista</button></form>'''
        body+=f'''<div class="card">{photo}<h3>{x['name']}</h3><p><b>Contacto:</b> {x['phone']}</p><p><b>E-mail:</b> {x['email']}</p><p><b>Residência:</b> {x['neighborhood'] or ''}, {x['city'] or ''}, {x['province'] or ''}</p><p><b>Formação:</b> {x['education'] or 'Não indicada'}</p><p><b>Profissão:</b> {x['profession'] or 'Não indicada'}</p><p><b>Experiência:</b> {x['experience'] or 'Não indicada'}</p><p><b>Línguas:</b> {x['languages'] or 'Não indicadas'}</p><p><b>Disponibilidade:</b> {x['availability'] or 'Não indicada'}</p><p>{x['bio'] or ''}</p>{cv_link}<p><b>Estado:</b> {x['status']}</p><form method="post" action="/empregador/candidatura/{x['id']}/estado"><select name="status"><option value="recebida">recebida</option><option value="em análise">em análise</option><option value="seleccionada">seleccionada</option><option value="rejeitada">rejeitada</option></select><button class="btn">Actualizar estado</button></form>{interview}</div>'''
    if not rows: body+='<div class="card">Ainda não existem candidaturas para esta vaga.</div>'
    return page('Candidatos',body)

@app.route('/cv-candidato/<int:aid>')
@role_required('employer')
def employer_candidate_cv(aid):
    c=db(); row=c.execute('SELECT p.cv_file FROM applications a JOIN vacancies v ON v.id=a.vacancy_id JOIN worker_profiles p ON p.user_id=a.worker_id WHERE a.id=? AND v.employer_id=?',(aid,session['user_id'])).fetchone(); c.close()
    if not row or not row['cv_file']: abort(404)
    return send_from_directory(UPLOAD_DIR,row['cv_file'],as_attachment=True)

@app.route('/empregador/candidatura/<int:aid>/entrevista',methods=['POST'])
@role_required('employer')
def employer_schedule_interview(aid):
    date=request.form.get('interview_date','').strip(); time=request.form.get('interview_time','').strip(); location=request.form.get('interview_location','').strip(); extra=request.form.get('interview_message','').strip()
    if not all([date,time,location]): flash('Indique a data, hora e local da entrevista.'); return redirect(request.referrer or url_for('dashboard'))
    c=db(); row=c.execute('SELECT a.worker_id,a.vacancy_id,v.title,u.email FROM applications a JOIN vacancies v ON v.id=a.vacancy_id JOIN users u ON u.id=a.worker_id WHERE a.id=? AND v.employer_id=?',(aid,session['user_id'])).fetchone()
    if not row: c.close(); abort(403)
    c.execute("UPDATE applications SET status='entrevista marcada',interview_date=?,interview_time=?,interview_location=?,interview_message=? WHERE id=?",(date,time,location,extra,aid)); c.commit(); c.close()
    message=f'O empregador marcou uma entrevista para a vaga "{row["title"]}". Data: {date}. Hora: {time}. Local: {location}. {extra}'
    add_notification(row['worker_id'],'Convite para entrevista',message)
    sent=send_optional_email(row['email'],'Convite para entrevista — CJC BUSINESS',message)
    flash('Convite guardado no perfil do trabalhador.' + (' Também enviado por e-mail.' if sent else ' O trabalhador pode consultar o convite na sua área pessoal. O envio por e-mail precisa de configuração SMTP.'))
    return redirect(url_for('employer_candidates',vid=row['vacancy_id']))

@app.route('/servicos-cv',methods=['GET','POST'])
def cv_service():
    if request.method=='POST':
        name=request.form.get('name','').strip(); phone=request.form.get('phone','').strip(); service=request.form.get('service')
        if service not in ('normal','profissional') or not name or not phone: flash('Preencha os dados e escolha o serviço.'); return redirect(url_for('cv_service'))
        amount=85 if service=='normal' else 130; label='CV normal' if service=='normal' else 'CV profissional com carta de apresentação'
        c=db(); c.execute('INSERT INTO cv_requests(user_id,name,phone,service,amount) VALUES(?,?,?,?,?)',(session.get('user_id'),name,phone,label,amount)); c.commit(); c.close()
        return redirect(wa(f'Bom dia, CJC BUSINESS. Solicito {label}. Nome: {name}. Telefone: {phone}. Preço: {amount} MT. Enviem as instruções para pagamento e envio dos dados.'))
    body='''<div class="grid"><div class="card"><h3>CV normal</h3><p class="price">85 MT</p><p>Elaboração de CV organizado.</p></div><div class="card"><h3>CV profissional com carta</h3><p class="price">130 MT</p><p>CV profissional e carta de apresentação.</p></div></div><div class="card"><h2>Solicitar serviço</h2><form method="post"><label>Nome completo</label><input name="name" required><label>Telefone/WhatsApp</label><input name="phone" required><label>Serviço</label><select name="service" required><option value="">Escolha</option><option value="normal">CV normal — 85 MT</option><option value="profissional">CV profissional + carta — 130 MT</option></select><button class="btn">Solicitar pelo WhatsApp</button></form><a class="btn blue" target="_blank" href="https://wa.me/''' + WHATSAPP + '''?text=Bom%20dia%2C%20pretendo%20enviar%20o%20meu%20CV%20para%20a%20CJC%20BUSINESS.">Já tenho CV — enviar pelo WhatsApp</a></div>'''
    return page('Serviços de CV',body)

@app.route('/contactos')
def contact():
    return page('Contactos',f'<div class="card"><h2>Contactos CJC BUSINESS</h2><p>{LOCAL}</p><p>Atendimento: {ATENDIMENTO}</p><p>Director: {DIRETOR}</p><a class="btn" href="https://wa.me/{WHATSAPP}">Falar pelo WhatsApp</a></div>')

@app.route('/admin/entrar',methods=['GET','POST'])
def admin_login():
    if request.method=='POST':
        if request.form.get('email')==ADMIN_EMAIL and request.form.get('password')==ADMIN_PASSWORD: session['admin']=True; return redirect(url_for('admin'))
        flash('Credenciais incorrectas.')
    return page('Administração','''<div class="card"><h2>Administração CJC BUSINESS</h2><form method="post"><label>E-mail</label><input type="email" name="email" required><label>Palavra-passe</label><input type="password" name="password" required><button class="btn">Entrar</button></form></div>''')

@app.route('/admin')
@admin_required
def admin():
    c=db(); pending=c.execute("SELECT v.*,u.name AS employer,p.id AS payment_id FROM vacancies v JOIN users u ON u.id=v.employer_id LEFT JOIN payments p ON p.vacancy_id=v.id WHERE v.payment_status='pendente' ORDER BY v.id DESC").fetchall(); apps=c.execute('SELECT a.*,v.title,u.name AS worker FROM applications a JOIN vacancies v ON v.id=a.vacancy_id JOIN users u ON u.id=a.worker_id ORDER BY a.id DESC LIMIT 100').fetchall(); cvs=c.execute('SELECT * FROM cv_requests ORDER BY id DESC LIMIT 50').fetchall(); c.close()
    body='<div class="card"><h2>Painel da administração</h2><p>Pedidos de vagas pendentes de pagamento</p></div>'
    for x in pending: body+=f'''<div class="card"><h3>{x['title']}</h3><p>Empregador: {x['employer']}</p><p>Categoria: {x['category']} | Taxa: <b>{x['fee']} MT</b></p><form method="post" action="/admin/pagamento/{x['id']}/confirmar"><label>Método de pagamento</label><input name="method" placeholder="M-Pesa, e-Mola, numerário..."><label>Referência</label><input name="reference"><button class="btn">Confirmar pagamento e activar vaga</button></form></div>'''
    body+='<h2>Candidaturas recentes</h2>'
    for x in apps: body+=f'<div class="card">{x["worker"]} — {x["title"]} — {x["status"]}</div>'
    body+='<h2>Pedidos de CV</h2>'
    for x in cvs: body+=f'<div class="card">{x["name"]} — {x["phone"]} — {x["service"]} — {x["amount"]} MT — {x["status"]}</div>'
    body+='<a class="btn red" href="/admin/sair">Sair da administração</a>'
    return page('Painel administrativo',body)

@app.route('/admin/pagamento/<int:vid>/confirmar',methods=['POST'])
@admin_required
def confirm_payment(vid):
    c=db(); v=c.execute('SELECT * FROM vacancies WHERE id=?',(vid,)).fetchone()
    if not v: c.close(); abort(404)
    c.execute("UPDATE payments SET status='confirmado',method=?,reference=?,confirmed_by=0 WHERE vacancy_id=?",(request.form.get('method'),request.form.get('reference'),vid))
    c.execute("UPDATE vacancies SET payment_status='confirmado',status='ativa' WHERE id=?",(vid,)); c.commit(); c.close(); flash('Pagamento confirmado e vaga activada.'); return redirect(url_for('admin'))

@app.route('/empregador/candidatura/<int:aid>/estado',methods=['POST'])
@role_required('employer')
def employer_update_application(aid):
    status=request.form.get('status','recebida')
    if status not in ('recebida','em análise','seleccionada','rejeitada'): abort(400)
    c=db(); row=c.execute('SELECT a.id,a.worker_id,v.title FROM applications a JOIN vacancies v ON v.id=a.vacancy_id WHERE a.id=? AND v.employer_id=?',(aid,session['user_id'])).fetchone()
    if not row: c.close(); abort(403)
    c.execute('UPDATE applications SET status=? WHERE id=?',(status,aid)); c.commit(); c.close()
    add_notification(row['worker_id'],'Actualização da candidatura',f'O estado da sua candidatura à vaga "{row["title"]}" foi actualizado para: {status}.')
    flash('Estado actualizado. O trabalhador recebeu uma mensagem na sua área pessoal.'); return redirect(request.referrer or url_for('my_vacancies'))


@app.route('/admin/candidatura/<int:aid>/estado',methods=['POST'])
@admin_required
def update_application(aid):
    status=request.form.get('status','recebida')
    if status not in ('recebida','em análise','seleccionada','rejeitada'): abort(400)
    c=db(); c.execute('UPDATE applications SET status=? WHERE id=?',(status,aid)); c.commit(); c.close(); flash('Estado da candidatura actualizado.'); return redirect(request.referrer or url_for('admin'))

@app.route('/admin/sair')
def admin_logout(): session.pop('admin',None); return redirect(url_for('home'))

@app.route('/ficheiro/<name>')
@login_required
def private_file(name):
    # Documentos pessoais não são expostos publicamente. O acesso administrativo
    # e a partilha controlada devem ser implementados antes de activar downloads.
    abort(403)


@app.route('/foto/<filename>')
def profile_photo(filename):
    # Apenas fotografias de perfil podem ser apresentadas publicamente.
    if not filename.startswith('photo_') or '/' in filename or '\\' in filename:
        abort(404)
    return send_from_directory(UPLOAD_DIR, filename)

@app.route('/termos')
def terms():
    body=f'''<div class="card"><h2>Termos e condições — CJC BUSINESS</h2>
    <h3>1. Serviço de recrutamento</h3><p>A CJC BUSINESS facilita a divulgação de vagas, a recepção de candidaturas e a aproximação entre empregadores e trabalhadores. A contratação final depende da decisão das partes.</p>
    <h3>2. Taxas por pedido do empregador</h3><p>Por cada vaga/pedido de recrutamento, o empregador paga uma taxa de <b>{TAXA_DOMESTICOS} MT</b> para serviços domésticos ou <b>{TAXA_OUTRAS_AREAS} MT</b> para outras áreas profissionais. O pedido fica pendente até a administração confirmar o pagamento.</p>
    <h3>3. Comissão após contratação</h3><p>Quando um candidato apresentado pela CJC BUSINESS for contratado, existe uma comissão de recrutamento equivalente a <b>20% a 25% do primeiro salário mensal</b>, dependendo do valor do salário e das condições acordadas. O valor exacto, quem é responsável pelo pagamento e a forma de pagamento devem ficar claramente escritos no acordo de recrutamento antes da contratação. Empregador e trabalhador devem conhecer e aceitar estas condições, sem cobranças surpresa.</p>
    <h3>4. Serviços de CV</h3><p>CV normal: <b>85 MT</b>. CV profissional com carta de apresentação: <b>130 MT</b>. O pedido é confirmado pela equipa através do WhatsApp.</p>
    <h3>5. Dados e documentos</h3><p>O utilizador deve fornecer informações verdadeiras. BI, NUIT, cartão de saúde e outros documentos são dados pessoais e só devem ser consultados por pessoas autorizadas e para fins de recrutamento. Não publique palavras-passe ou dados bancários no perfil.</p>
    <h3>6. Responsabilidades</h3><p>O empregador deve apresentar condições de trabalho verdadeiras, incluindo salário, horário, tarefas e local. O trabalhador deve apresentar informações correctas sobre a sua experiência e disponibilidade. A CJC BUSINESS deve comunicar as taxas e condições antes da prestação do serviço.</p>
    <h3>7. Contactos</h3><p>Atendimento: {ATENDIMENTO}. Director: {DIRETOR}. Endereço: {LOCAL}.</p>
    <p>Ao criar uma conta, o utilizador confirma que leu e aceita estes termos. A aceitação fica registada na plataforma.</p></div>'''
    return page('Termos e condições',body)

@app.errorhandler(403)
def forbidden(e): return page('Acesso não autorizado','<div class="card"><h2>Acesso não autorizado</h2><p>Não tem permissão para consultar esta página.</p></div>'),403
@app.errorhandler(404)
def not_found(e): return page('Não encontrado','<div class="card"><h2>Página não encontrada</h2><a class="btn" href="/">Voltar ao início</a></div>'),404

init_db()
if __name__=='__main__':
    app.run(host='0.0.0.0',port=int(os.environ.get('PORT',5000)),debug=False)
