from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user

app = Flask(__name__)
app.config['SECRET_KEY'] = 'kunci_rahasia_123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///bansos.db'
db = SQLAlchemy(app)

# Login Manager
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# --- MODELS (Database Relasional) ---
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True)
    password = db.Column(db.String(50))
    role = db.Column(db.String(20)) # Admin atau Pegawai
    penerima_entri = db.relationship('Penerima', backref='petugas', lazy=True)

class Penerima(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nama = db.Column(db.String(100))
    nik = db.Column(db.String(16))
    jenis_bansos = db.Column(db.String(50))
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- ROUTES ---
@app.route('/')
@login_required
def index():
    data_penerima = Penerima.query.all()
    return render_template('index.html', data=data_penerima)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and user.password == request.form['password']:
            login_user(user)
            return redirect(url_for('index'))
        flash('Login Gagal. Cek username/password.')
    return render_template('login.html')

# Operasi CREATE (CRUD)
@app.route('/tambah', methods=['POST'])
@login_required
def tambah():
    # Otorisasi: Hanya Admin yang bisa menambah (Contoh Poin 5)
    if current_user.role != 'Admin':
        flash('Hanya Admin yang dapat menambah data!')
        return redirect(url_for('index'))
    
    baru = Penerima(nama=request.form['nama'], nik=request.form['nik'], 
                    jenis_bansos=request.form['jenis'], user_id=current_user.id)
    db.session.add(baru)
    db.session.commit()
    return redirect(url_for('index'))

# Operasi DELETE (CRUD)
@app.route('/delete/<int:id>')
@login_required
def delete(id):
    if current_user.role != 'Admin':
        flash('Hanya Admin yang dapat menghapus!')
        return redirect(url_for('index'))
    obj = Penerima.query.get(id)
    db.session.delete(obj)
    db.session.commit()
    return redirect(url_for('index'))

# Operasi UPDATE (CRUD)
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit(id):
    penerima = Penerima.query.get_or_404(id)
    if current_user.role != 'Admin':
        flash('Otorisasi Ditolak: Hanya Admin yang bisa mengedit data.')
        return redirect(url_for('index'))

    if request.method == 'POST':
        penerima.nama = request.form['nama']
        penerima.nik = request.form['nik']
        penerima.jenis_bansos = request.form['jenis']
        db.session.commit()
        return redirect(url_for('index'))
    
    return render_template('edit.html', p=penerima)

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('login'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Buat user dummy jika belum ada
        if not User.query.filter_by(username='admin').first():
            db.session.add(User(username='admin', password='123', role='Admin'))
            db.session.add(User(username='staff', password='123', role='Pegawai'))
            db.session.commit()
    app.run(debug=True)