from flask import Flask, flash, request, render_template, redirect, url_for, session
from functools import wraps
from datetime import date
from werkzeug.utils import secure_filename
import mysql.connector
import os

app = Flask(__name__)
app.secret_key = "secret123"

# ================= CONFIG =================
app.config['UPLOAD_FOLDER'] = 'static/uploads/'
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif'}

def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="inventaris_alat_hail"
    )

# ================= NO CACHE =================
@app.after_request
def add_header(response):
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response

# ================= DB =================
def get_db_connection():
    return mysql.connector.connect(**db_config)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

# ================= LOGIN REQUIRED =================
def login_required(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        if 'nip' not in session:
            flash("Silakan login dulu!", "error")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return wrap

def admin_required(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        if session.get('role') not in ('Admin', 'WakaSapras'):
            flash("Akses ditolak!", "error")
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return wrap

@app.route('/users')
@login_required
@admin_required
def users():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT NIP_Hail, Nama_User_Hail, Role_Hail, Kode_Jurusan_Hail, Keterangan_Hail 
        FROM users_hail
    """)

    data = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        'user.html',
        data_user=data,
        jumlah_user=len(data),
        active_page='users'
    )

# ================= JURUSAN =================
@app.route('/jurusan')
@login_required
@admin_required
def jurusan():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM jurusan_hail")
    data = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        'jurusan.html',
        Jurusan=data,
        jumlah_jurusan=len(data),
        active_page='jurusan'
    )

# ================= LOGIN =================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        nip = request.form['nip']
        password = request.form['password']

        conn = get_db()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT * FROM users_hail 
            WHERE NIP_Hail=%s AND Password_Hail=%s
        """, (nip, password))

        user = cursor.fetchone()

        cursor.close()
        conn.close()

        if user:
            session['nip'] = user['NIP_Hail']
            session['role'] = user['Role_Hail']
            session['kode_jurusan'] = user['Kode_Jurusan_Hail']
            return redirect(url_for('dashboard'))
        else:
            flash("Login gagal!", "error")

    return render_template('login.html')

# ================= LOGOUT =================
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route("/profil")
@login_required
def profil():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM users_hail WHERE NIP_Hail=%s", (session['nip'],))
    user = cursor.fetchone()

    cursor.close()
    conn.close()

    return render_template(
        "profil.html",
        user=user,
        active_page='profil'
    )    

# ================= DASHBOARD =================
@app.route("/dashboard")
@login_required
def dashboard():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM users_hail")
    jumlah_pengguna = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM alat_hail")
    jumlah_alat = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM ruangan_hail")
    jumlah_ruangan = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM mebeler_hail")
    jumlah_mebeler = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM monitoring_kondisi_hail WHERE Kondisi_Hail='Rusak Ringan' ")
    rusak_ringan = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM monitoring_kondisi_hail WHERE Kondisi_Hail='Rusak Berat' ")
    rusak_berat = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM jurusan_hail")
    jumlah_jurusan = cursor.fetchone()[0]

    cursor.close()
    conn.close()

    return render_template(
        "dashboard.html",
        jumlah_pengguna=jumlah_pengguna,
        jumlah_alat=jumlah_alat,
        jumlah_ruangan=jumlah_ruangan,
        jumlah_mebeler=jumlah_mebeler,
        rusak_ringan=rusak_ringan,
        rusak_berat=rusak_berat,
        jumlah_jurusan=jumlah_jurusan,
        user=session['nip'],
        role=session['role'],
        active_page='dashboard'
    )

# ================= ALAT =================
@app.route('/')
@login_required
def index():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    q = request.args.get('q', '')
    kode = request.args.get('kode', '')
    kondisi = request.args.get('kondisi', '')
    status = request.args.get('status', '')
    ruangan = request.args.get('ruangan', '')
    mebeler = request.args.get('mebeler', '')

    query = """
        SELECT a.*, m.Kondisi_Hail
        FROM alat_hail a
        LEFT JOIN monitoring_kondisi_hail m
        ON a.Kode_Alat_Hail = m.Kode_Alat_Hail
        AND m.Kode_Monitoring_Hail = (
            SELECT MAX(Kode_Monitoring_Hail)
            FROM monitoring_kondisi_hail
            WHERE Kode_Alat_Hail = a.Kode_Alat_Hail
        )
        WHERE 1=1
    """
    params = []

    if kode:
        query += " AND a.Kode_Alat_Hail LIKE %s"
        params.append('%' + kode + '%')
    if q:
        query += " AND a.Nama_Alat_Hail LIKE %s"
        params.append('%' + q + '%')
    if status:
        query += " AND a.Status_Aktif_Hail = %s"
        params.append(status)
    if kondisi:
        query += " AND m.Kondisi_Hail = %s"
        params.append(kondisi)
    if ruangan:
        query += " AND a.Kode_Ruangan_Hail = %s"
        params.append(ruangan)
    if mebeler:
        query += " AND a.Kode_Mebeler_Hail LIKE %s"
        params.append('%' + mebeler + '%')

    cursor.execute(query, tuple(params))
    alat = cursor.fetchall()

    cursor.execute("SELECT * FROM ruangan_hail")
    ruangan_data = cursor.fetchall()

    cursor.close()
    conn.close()
    return render_template(
        'alat.html',
        Alat=alat,
        Ruangan=ruangan_data,
        active_page='alat'
    )

# ================= TAMBAH ALAT =================
@app.route('/TambahAlat', methods=['GET', 'POST'])
def TambahAlat():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM ruangan_hail")
    Ruangan = cursor.fetchall()

    cursor.execute("SELECT * FROM mebeler_hail")
    Mebeler = cursor.fetchall()

    if request.method == 'POST':
        try:
            kode = request.form['KodeAlat']
            nama = request.form['NamaAlat']
            spesifikasi = request.form['SpesifikasiAlat']
            status = request.form['StatusAktif']
            tanggal = request.form['TanggalMasuk']
            sumber = request.form['SumberAlat']
            ruangan = request.form['LokasiRuangan']
            mebeler = request.form['LokasiMebeler']
            keterangan = request.form['Keterangan']

            file = request.files.get('GambarAlat')
            filename = None

            if file and file.filename != "":
                filename = secure_filename(file.filename)
                file.save(os.path.join('static/uploads', filename))

            cursor.execute("SELECT COUNT(*) as total FROM monitoring_kondisi_hail")
            total = cursor.fetchone()['total']
            kode_monitoring = f"MON{str(total + 1).zfill(3)}"

            cursor.execute("""
                INSERT INTO alat_hail
                (Kode_Alat_Hail, Nama_Alat_Hail, Spesifikasi_Hail, Gambar_Alat_Hail,
                Status_Aktif_Hail, Tanggal_Masuk_Hail, Sumber_Alat_Hail,
                Kode_Ruangan_Hail, Kode_Mebeler_Hail, Keterangan_Hail)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, (
                kode,
                nama,
                spesifikasi,
                filename,
                status,
                tanggal,
                sumber,
                ruangan,
                mebeler,
                keterangan
            ))

            cursor.execute("""
                INSERT INTO monitoring_kondisi_hail
                (Kode_Monitoring_Hail, Kode_Alat_Hail, NIP_Hail,
                Tanggal_Cek_Hail, Kondisi_Hail, Keterangan_Hail)
                VALUES (%s,%s,%s,%s,%s,%s)
                """, (
                    kode_monitoring,
                    kode,
                    session.get('nip'),
                    tanggal,
                    "Baik",
                    "Alat baru ditambahkan"
                ))

            conn.commit()

            flash('Data alat berhasil ditambahkan!', 'success')
            return redirect(url_for('index'))

        except Exception as e:
            conn.rollback()
            flash(f'Error: {str(e)}', 'danger')

        finally:
            cursor.close()
            conn.close()

    return render_template(
        'tambah_alat.html',
        Ruangan=Ruangan,
        Mebeler=Mebeler,
        active_page='alat'
    )

# ================= UPDATE ALAT =================
@app.route('/UpdateAlat/<kode>', methods=['GET', 'POST'])
def UpdateAlat(kode):
    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT a.*, m.Kondisi_Hail
        FROM alat_hail a
        LEFT JOIN monitoring_kondisi_hail m
        ON a.Kode_Alat_Hail = m.Kode_Alat_Hail
        AND m.Tanggal_Cek_Hail = (
            SELECT MAX(Tanggal_Cek_Hail)
            FROM monitoring_kondisi_hail
            WHERE Kode_Alat_Hail = a.Kode_Alat_Hail
        )
        WHERE a.Kode_Alat_Hail = %s
    """, (kode,))
    
    alat = cursor.fetchone()

    cursor.execute("SELECT * FROM ruangan_hail")
    Ruangan = cursor.fetchall()

    cursor.execute("SELECT * FROM mebeler_hail")
    Mebeler = cursor.fetchall()

    if request.method == 'POST':
        nama = request.form['NamaAlat']
        spesifikasi = request.form['SpesifikasiAlat']
        kondisi = request.form.get('KondisiAlat')
        ruangan = request.form['LokasiRuangan']
        mebeler = request.form['LokasiMebeler']
        keterangan = request.form['Keterangan']

        file = request.files.get('GambarAlat')
        filename = alat['Gambar_Alat_Hail']

        if file and file.filename != "":
            filename = secure_filename(file.filename)
            file.save(os.path.join('static/uploads', filename))

        try:
            cursor.execute("""
                UPDATE alat_hail
                SET Nama_Alat_Hail=%s,
                    Spesifikasi_Hail=%s,
                    Gambar_Alat_Hail=%s,
                    Kode_Ruangan_Hail=%s,
                    Kode_Mebeler_Hail=%s,
                    Keterangan_Hail=%s
                WHERE Kode_Alat_Hail=%s
            """, (nama, spesifikasi, filename, ruangan, mebeler, keterangan, kode))

            if kondisi:
                cursor.execute("""
                    SELECT Kondisi_Hail FROM monitoring_kondisi_hail
                    WHERE Kode_Alat_Hail = %s
                    ORDER BY Tanggal_Cek_Hail DESC
                    LIMIT 1
                """, (kode,))
                kondisi_terakhir = cursor.fetchone()

                if not kondisi_terakhir or kondisi_terakhir['Kondisi_Hail'] != kondisi:
                    cursor.execute("SELECT COUNT(*) as total FROM monitoring_kondisi_hail")
                    total = cursor.fetchone()['total']
                    kode_monitoring = f"MON{str(total + 1).zfill(3)}"

                    cursor.execute("""
                        INSERT INTO monitoring_kondisi_hail
                        (Kode_Monitoring_Hail, Kode_Alat_Hail, NIP_Hail,
                        Tanggal_Cek_Hail, Kondisi_Hail, Keterangan_Hail)
                        VALUES (%s, %s, %s, %s, %s, %s)
                    """, (
                        kode_monitoring,
                        kode,
                        session['nip'],
                        date.today(),
                        kondisi,
                        keterangan
                    ))

            conn.commit()
            flash('Data berhasil diupdate!', 'success')
            return redirect(url_for('index'))

        except Exception as e:
            conn.rollback()
            flash(f'Error: {str(e)}', 'danger')

    return render_template(
        'update_alat.html',
        alat=alat,
        Ruangan=Ruangan,
        Mebeler=Mebeler,
        active_page='alat'
    )

@app.route('/DetailAlat/<kode>')
def DetailAlat(kode):
    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM alat_hail WHERE Kode_Alat_Hail=%s", (kode,))
    alat = cursor.fetchone()

    cursor.execute("""
        SELECT *
        FROM monitoring_kondisi_hail
        WHERE Kode_Alat_Hail=%s
        ORDER BY Tanggal_Cek_Hail DESC
    """, (kode,))
    riwayat = cursor.fetchall()

    return render_template(
        'detail_alat.html',
        alat=alat,
        riwayat=riwayat
    )

# ================= HAPUS ALAT =================
@app.route("/HapusAlat/<kode>")
@login_required
def HapusAlat(kode):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE alat_hail 
        SET Status_Aktif_Hail = 'Tidak Aktif'
        WHERE Kode_Alat_Hail = %s
    """, (kode,))

    conn.commit()
    cursor.close()
    conn.close()

    flash("Alat dinonaktifkan (tidak dihapus)", "success")
    return redirect(url_for('index'))

@app.route("/ruangan")
@login_required
def ruangan():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    kode = request.args.get('kode', '')
    nama = request.args.get('nama', '')
    jurusan = request.args.get('jurusan', '')

    query = "SELECT * FROM ruangan_hail WHERE 1=1"
    params = []

    if kode:
        query += " AND Kode_Ruangan_Hail LIKE %s"
        params.append(f"%{kode}%")
    if nama:
        query += " AND Nama_Ruangan_Hail LIKE %s"
        params.append(f"%{nama}%")
    if jurusan:
        query += " AND Kode_Jurusan_Hail LIKE %s"
        params.append(f"%{jurusan}%")

    cursor.execute(query, tuple(params))
    data = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template(
        "ruangan.html",
        Ruangan=data,
        active_page='ruangan'
    )

@app.route("/TambahRuangan", methods=["GET", "POST"])
@login_required
def TambahRuangan():
    if session['role'] != 'Admin':
        flash("Akses ditolak!", "error")
        return redirect(url_for("ruangan"))

    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM jurusan_hail")
    jurusan = cursor.fetchall()

    if request.method == "POST":
        try:
            cursor.execute("""
                INSERT INTO ruangan_hail
                (Kode_Ruangan_Hail, Nama_Ruangan_Hail, Kode_Jurusan_Hail, 
                 Panjang_Ruangan_Hail, Lebar_Ruangan_Hail, Keterangan_Hail)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                request.form["KodeRuangan"],
                request.form["NamaRuangan"],
                request.form["KodeJurusan"],
                request.form["PanjangRuangan"],
                request.form["LebarRuangan"],
                request.form["Keterangan"]
            ))

            conn.commit()
            flash("Berhasil tambah ruangan!", "success")

        except Exception as e:
            conn.rollback()
            flash(f"Error: {e}", "error")

        return redirect(url_for("ruangan"))

    cursor.close()
    conn.close()

    return render_template(
        "tambah_ruangan.html",
        jurusan=jurusan,
        active_page='ruangan'
    )

@app.route("/UpdateRuangan/<Kode_Ruangan_Hail>", methods=["GET", "POST"])
@login_required
def UpdateRuangan(Kode_Ruangan_Hail):

    if session['role'] != 'Admin':
        flash("Akses ditolak!", "error")
        return redirect(url_for("ruangan"))

    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM ruangan_hail WHERE Kode_Ruangan_Hail = %s", (Kode_Ruangan_Hail,))
    ruangan = cursor.fetchone()

    cursor.execute("SELECT * FROM jurusan_hail")
    jurusan = cursor.fetchall()

    if request.method == "POST":
        try:
            cursor.execute("""
                UPDATE ruangan_hail
                SET Nama_Ruangan_Hail=%s,
                    Kode_Jurusan_Hail=%s,
                    Panjang_Ruangan_Hail=%s,
                    Lebar_Ruangan_Hail=%s,
                    Keterangan_Hail=%s
                WHERE Kode_Ruangan_Hail=%s
            """, (
                request.form["NamaRuangan"],
                request.form["KodeJurusan"],
                request.form["PanjangRuangan"],
                request.form["LebarRuangan"],
                request.form["Keterangan"],
                Kode_Ruangan_Hail
            ))

            conn.commit()
            flash("Data ruangan berhasil diupdate!", "success")

        except Exception as e:
            conn.rollback()
            flash(f"Error: {e}", "error")

        return redirect(url_for("ruangan"))

    cursor.close()
    conn.close()

    return render_template(
        "update_ruangan.html",
        ruangan=ruangan,
        jurusan=jurusan,
        active_page='ruangan'
    )

@app.route("/HapusRuangan/<Kode_Ruangan_Hail>")
@login_required
def HapusRuangan(Kode_Ruangan_Hail):
    if session['role'] != 'Sarpras':
        flash("Akses ditolak!", "error")
        return redirect(url_for("ruangan"))

    conn = get_db()
    cursor = conn.cursor()

    try:
        cursor.execute("DELETE FROM ruangan_hail WHERE Kode_Ruangan_Hail=%s", (Kode_Ruangan_Hail,))
        conn.commit()
        flash("Data berhasil dihapus!", "success")

    except Exception as e:
        conn.rollback()
        flash(f"Error: {e}", "error")

    cursor.close()
    conn.close()

    return redirect(url_for("ruangan"))            

@app.route("/mebeler")
@login_required
def mebeler():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM mebeler_hail")
    data = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "mebeler.html",
        Mebeler=data,
        active_page='mebeler'
    )

@app.route("/TambahMebeler", methods=["GET", "POST"])
@login_required
def TambahMebeler():
    if session['role'] != 'Admin':
        return redirect(url_for('mebeler'))

    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM jurusan_hail")
    jurusan = cursor.fetchall()

    if request.method == "POST":
        kode = request.form['Kode_Mebeler_Hail']
        nama = request.form['Nama_Mebeler_Hail']
        kode_jurusan = request.form['Kode_Jurusan_Hail']
        keterangan = request.form['Keterangan_Hail']
        file = request.files['Gambar_Mebeler_Hail']

        filename = None

        if file and file.filename != "":
            import uuid
            ext = file.filename.split('.')[-1]
            new_name = str(uuid.uuid4()) + "." + ext
            filename = "img/mebeler/" + new_name
            file.save("static/" + filename)

        try:
            cursor.execute("""
                INSERT INTO mebeler_hail 
                (Kode_Mebeler_Hail, Nama_Mebeler_Hail, Gambar_Mebeler_Hail, Kode_Jurusan_Hail, Keterangan_Mebeler_Hail)
                VALUES (%s, %s, %s, %s, %s)
            """, (kode, nama, filename, kode_jurusan, keterangan))

            conn.commit()
            flash("Data berhasil ditambahkan", "success")

        except Exception as e:
            conn.rollback()
            flash("Gagal menambahkan data (cek relasi jurusan)", "danger")

        return redirect(url_for('mebeler'))

    cursor.close()
    conn.close()

    return render_template(
        "tambah_mebeler.html",
        jurusan=jurusan,
        active_page='mebeler'
    )

@app.route("/UpdateMebeler/<Kode_Mebeler_Hail>", methods=["GET", "POST"])
@login_required
def UpdateMebeler(Kode_Mebeler_Hail):
    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        try:
            cursor.execute("""
                UPDATE mebeler_hail
                SET Nama_Mebeler_Hail=%s
                WHERE Kode_Mebeler_Hail=%s
            """, (
                request.form["NamaMebeler"],
                Kode_Mebeler_Hail
            ))

            conn.commit()
            flash("Berhasil update!", "success")

        except Exception as e:
            conn.rollback()
            flash(f"Error: {e}", "error")

        return redirect(url_for("mebeler"))

    cursor.execute("SELECT * FROM mebeler_hail WHERE Kode_Mebeler_Hail=%s", (Kode_Mebeler_Hail,))
    data = cursor.fetchone()

    cursor.close()
    conn.close()

    return render_template("update_mebeler.html", mebeler=data)

@app.route('/HapusMebeler/<Kode_Mebeler_Hail>')
@login_required
def HapusMebeler(Kode_Mebeler_Hail):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM mebeler_hail WHERE Kode_Mebeler_Hail=%s",
        (Kode_Mebeler_Hail,)
    )

    conn.commit()

    flash("Data berhasil dihapus", "danger")
    return redirect(url_for('mebeler'))     


# ================= MONITORING =================
@app.route('/monitoring')
@login_required
def monitoring():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    kode_monitoring = request.args.get('kode_monitoring', '')
    kode_alat = request.args.get('kode_alat', '')
    tanggal = request.args.get('tanggal', '')
    kondisi = request.args.get('kondisi', '')

    query = """
        SELECT m.*, a.Nama_Alat_Hail
        FROM monitoring_kondisi_hail m
        JOIN alat_hail a ON m.Kode_Alat_Hail = a.Kode_Alat_Hail
        WHERE 1=1
    """
    params = []

    if kode_monitoring:
        query += " AND m.Kode_Monitoring_Hail LIKE %s"
        params.append('%' + kode_monitoring + '%')
    if kode_alat:
        query += " AND m.Kode_Alat_Hail LIKE %s"
        params.append('%' + kode_alat + '%')
    if tanggal:
        query += " AND m.Tanggal_Cek_Hail = %s"
        params.append(tanggal)
    if kondisi:
        query += " AND m.Kondisi_Hail = %s"
        params.append(kondisi)

    query += " ORDER BY m.Tanggal_Cek_Hail DESC"

    cursor.execute(query, tuple(params))
    data = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template(
        'monitoring.html',
        Monitoring=data,
        jumlah_monitoring=len(data),
        active_page='monitoring'
    )

@app.route('/UbahKondisi/<kode>', methods=['GET', 'POST'])
@login_required
def UbahKondisi(kode):
    if request.method == 'POST':
        kondisi = request.form['Kondisi_Hail']
        keterangan = request.form['Keterangan_Hail']
        
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) as total FROM monitoring_kondisi_hail")
        total = cursor.fetchone()[0]
        kode_monitoring = f"MON{str(total + 1).zfill(3)}"
        
        cursor.execute("""
            INSERT INTO monitoring_kondisi_hail
            (Kode_Monitoring_Hail, Kode_Alat_Hail,
             Tanggal_Cek_Hail, Kondisi_Hail, Keterangan_Hail)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            kode_monitoring,
            kode,
            date.today(),
            kondisi,
            keterangan
        ))
        conn.commit()
        cursor.close()
        return redirect(url_for('monitoring'))
    
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT m.Kondisi_Hail, m.Keterangan_Hail, a.Nama_Alat_Hail
        FROM monitoring_kondisi_hail m
        JOIN alat_hail a ON m.Kode_Alat_Hail = a.Kode_Alat_Hail
        WHERE m.Kode_Alat_Hail = %s
        ORDER BY m.Kode_Monitoring_Hail DESC
        LIMIT 1
    """, (kode,))
    data_terakhir = cursor.fetchone()
    cursor.close()
    
    return render_template('tambah_monitoring.html', kode=kode, data=data_terakhir)

# ================= MAINTENANCE =================
@app.route('/maintenance')
@login_required
def maintenance():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT m.*, 
            a.Nama_Alat_Hail, 
            u.Nama_User_Hail AS Nama_Petugas
        FROM maintenance_hail m
        LEFT JOIN alat_hail a 
            ON m.Kode_Alat_Hail = a.Kode_Alat_Hail
        LEFT JOIN users_hail u 
            ON m.NIP_Hail = u.NIP_Hail
        ORDER BY m.Tanggal_Mulai_Hail DESC
    """)
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template(
        'maintenance.html',
        Maintenance=data,
        jumlah_maintenance=len(data),
        active_page='maintenance'
    )

@app.route('/TambahMaintenance', methods=['GET', 'POST'])
@login_required
def TambahMaintenance():
    if request.method == 'POST':
        kode_maintenance = request.form['Kode_Maintenance_Hail']
        kode_alat = request.form['Kode_Alat_Hail']
        nip_petugas = request.form['NIP_Hail']
        tanggal_mulai = request.form['Tanggal_Mulai_Hail']
        tanggal_selesai = request.form['Tanggal_Selesai_Hail'] or None
        hasil = request.form['Hasil_Maintenance_Hail']

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO maintenance_hail
            (Kode_Maintenance_Hail, Kode_Alat_Hail, NIP_Hail,
             Tanggal_Mulai_Hail, Tanggal_Selesai_Hail, Status_Hail, Hasil_Maintenance_Hail)
            VALUES (%s, %s, %s, %s, %s, 'Proses', %s)
        """, (
            kode_maintenance,
            kode_alat,
            nip_petugas,
            tanggal_mulai,
            tanggal_selesai,
            hasil
        ))
        conn.commit()
        cursor.close()
        return redirect(url_for('maintenance'))

    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT Kode_Alat_Hail, Nama_Alat_Hail FROM alat_hail")
    alat = cursor.fetchall()
    cursor.execute("SELECT NIP_Hail, Nama_User_Hail FROM users_hail")
    petugas = cursor.fetchall()
    cursor.close()
    return render_template('tambah_maintenance.html', Alat=alat, Petugas=petugas)

@app.route('/SelesaiMaintenance/<kode>', methods=['GET', 'POST'])
@login_required
def SelesaiMaintenance(kode):
    if request.method == 'POST':
        tanggal_selesai = request.form['Tanggal_Selesai_Hail']
        hasil = request.form['Hasil_Maintenance_Hail']

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE maintenance_hail
            SET Status_Hail = 'Selesai',
                Tanggal_Selesai_Hail = %s,
                Hasil_Maintenance_Hail = %s
            WHERE Kode_Maintenance_Hail = %s
        """, (tanggal_selesai, hasil, kode))
        conn.commit()
        cursor.close()
        return redirect(url_for('maintenance'))

    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT m.*, a.Nama_Alat_Hail
        FROM maintenance_hail m
        JOIN alat_hail a ON m.Kode_Alat_Hail = a.Kode_Alat_Hail
        WHERE m.Kode_Maintenance_Hail = %s
    """, (kode,))
    data = cursor.fetchone()
    cursor.close()
    return render_template('selesai_maintenance.html', data=data)

# ================= PERPINDAHAN =================
@app.route('/perpindahan')
@login_required
def perpindahan():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT p.*,
            a.Nama_Alat_Hail,
            r1.Nama_Ruangan_Hail AS Nama_Ruangan_Asal,
            r2.Nama_Ruangan_Hail AS Nama_Ruangan_Tujuan,
            u.Nama_User_Hail
        FROM perpindahan_hail p
        LEFT JOIN alat_hail a ON p.Kode_Alat_Hail = a.Kode_Alat_Hail
        LEFT JOIN ruangan_hail r1 ON p.Ruangan_Asal_Hail = r1.Kode_Ruangan_Hail
        LEFT JOIN ruangan_hail r2 ON p.Ruangan_Tujuan_Hail = r2.Kode_Ruangan_Hail
        LEFT JOIN users_hail u ON p.NIP_Hail = u.NIP_Hail
        ORDER BY p.Tanggal_Pindah_Hail DESC
    """)
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template(
        'perpindahan.html',
        Perpindahan=data,
        jumlah_perpindahan=len(data),
        active_page='perpindahan'
    )


@app.route('/TambahPerpindahan', methods=['GET', 'POST'])
@login_required
def TambahPerpindahan():
    if request.method == 'POST':
        kode_alat = request.form['Kode_Alat_Hail']
        ruangan_asal = request.form['Ruangan_Asal_Hail']
        ruangan_tujuan = request.form['Ruangan_Tujuan_Hail']
        tanggal_pindah = request.form['Tanggal_Pindah_Hail']
        nip = request.form['NIP_Hail']
        keterangan = request.form['Keterangan_Hail']

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM perpindahan_hail")
        total = cursor.fetchone()[0]
        kode_pindah = f"PND{str(total + 1).zfill(3)}"

        cursor.execute("""
            INSERT INTO perpindahan_hail
            (Kode_Pindah_Hail, Kode_Alat_Hail, Ruangan_Asal_Hail,
             Ruangan_Tujuan_Hail, Tanggal_Pindah_Hail, NIP_Hail, Keterangan_Hail)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (
            kode_pindah,
            kode_alat,
            ruangan_asal,
            ruangan_tujuan,
            tanggal_pindah,
            nip,
            keterangan
        ))

        cursor.execute("""
            UPDATE alat_hail
            SET Kode_Ruangan_Hail = %s
            WHERE Kode_Alat_Hail = %s
        """, (ruangan_tujuan, kode_alat))

        conn.commit()
        cursor.close()
        return redirect(url_for('perpindahan'))

    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT a.Kode_Alat_Hail, a.Nama_Alat_Hail, 
               a.Kode_Ruangan_Hail, r.Nama_Ruangan_Hail
        FROM alat_hail a
        LEFT JOIN ruangan_hail r ON a.Kode_Ruangan_Hail = r.Kode_Ruangan_Hail
    """)
    alat = cursor.fetchall()

    cursor.execute("SELECT Kode_Ruangan_Hail, Nama_Ruangan_Hail FROM ruangan_hail")
    ruangan = cursor.fetchall()

    cursor.execute("SELECT NIP_Hail, Nama_User_Hail FROM users_hail")
    petugas = cursor.fetchall()

    cursor.close()
    return render_template('tambah_perpindahan.html',
                           Alat=alat, Ruangan=ruangan, Petugas=petugas)

# ================= PEMINJAMAN =================
@app.route('/peminjaman')
@login_required
def peminjaman():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT p.*,
            a.Nama_Alat_Hail,
            u.Nama_User_Hail
        FROM peminjaman_hail p
        LEFT JOIN alat_hail a ON p.Kode_Alat_Hail = a.Kode_Alat_Hail
        LEFT JOIN users_hail u ON p.NIP_Hail = u.NIP_Hail
        ORDER BY p.Tanggal_Pinjam_Hail DESC
    """)
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template(
        'peminjaman.html',
        Peminjaman=data,
        jumlah_peminjaman=len(data),
        active_page='peminjaman'
    )


@app.route('/TambahPeminjaman', methods=['GET', 'POST'])
@login_required
def TambahPeminjaman():
    if request.method == 'POST':
        kode_alat = request.form['Kode_Alat_Hail']
        nip = request.form['NIP_Hail']
        tanggal_pinjam = request.form['Tanggal_Pinjam_Hail']
        keterangan = request.form['Keterangan_Hail']

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM peminjaman_hail")
        total = cursor.fetchone()[0]
        kode_pinjam = f"PNJ{str(total + 1).zfill(3)}"

        cursor.execute("""
            INSERT INTO peminjaman_hail
            (Kode_Pinjam_Hail, Kode_Alat_Hail, NIP_Hail,
             Tanggal_Pinjam_Hail, Tanggal_Kembali_Hail, Status_Hail, Keterangan_Hail)
            VALUES (%s, %s, %s, %s, NULL, 'Dipinjam', %s)
        """, (
            kode_pinjam,
            kode_alat,
            nip,
            tanggal_pinjam,
            keterangan
        ))
        conn.commit()
        cursor.close()
        return redirect(url_for('peminjaman'))

    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT Kode_Alat_Hail, Nama_Alat_Hail FROM alat_hail")
    alat = cursor.fetchall()
    cursor.execute("SELECT NIP_Hail, Nama_User_Hail FROM users_hail")
    petugas = cursor.fetchall()
    cursor.close()
    return render_template('tambah_peminjaman.html', Alat=alat, Petugas=petugas)


@app.route('/KembalikanPeminjaman/<kode>', methods=['GET', 'POST'])
@login_required
def KembalikanPeminjaman(kode):
    if request.method == 'POST':
        tanggal_kembali = request.form['Tanggal_Kembali_Hail']
        keterangan = request.form['Keterangan_Hail']

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE peminjaman_hail
            SET Status_Hail = 'Dikembalikan',
                Tanggal_Kembali_Hail = %s,
                Keterangan_Hail = %s
            WHERE Kode_Pinjam_Hail = %s
        """, (tanggal_kembali, keterangan, kode))
        conn.commit()
        cursor.close()
        return redirect(url_for('peminjaman'))

    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT p.*, a.Nama_Alat_Hail, u.Nama_User_Hail
        FROM peminjaman_hail p
        JOIN alat_hail a ON p.Kode_Alat_Hail = a.Kode_Alat_Hail
        JOIN users_hail u ON p.NIP_Hail = u.NIP_Hail
        WHERE p.Kode_Pinjam_Hail = %s
    """, (kode,))
    data = cursor.fetchone()
    cursor.close()
    return render_template('kembalikan_peminjaman.html', data=data)

@app.route('/laporan_ruangan/<kode_ruangan>')
@login_required
def laporan_ruangan(kode_ruangan):
    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT * FROM ruangan_hail 
        WHERE Kode_Ruangan_Hail = %s
    """, (kode_ruangan,))
    ruangan = cursor.fetchone()

    cursor.execute("""
        SELECT Nama_Alat_Hail, Tanggal_Masuk_Hail,
               Spesifikasi_Hail, Sumber_Alat_Hail
        FROM alat_hail
        WHERE Kode_Ruangan_Hail = %s
    """, (kode_ruangan,))
    alat = cursor.fetchall()

    cursor.execute("""
        SELECT Nama_User_Hail FROM users_hail 
        WHERE Role_Hail = 'WakaSapras' 
        LIMIT 1
    """)
    waka = cursor.fetchone()
    nama_waka = waka['Nama_User_Hail'] if waka else '-'

    cursor.close()
    conn.close()

    return render_template(
        'laporan_ruangan.html',
        ruangan=ruangan,
        alat=alat,
        nama_waka=nama_waka
    )

# ================= PENGAJUAN PENGHANCURAN =================
@app.route("/pengajuan_penghancuran")
@login_required
@admin_required
def pengajuan_penghancuran():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    query = "SELECT * FROM pengajuan_penghancuran_hail"

    q = request.args.get('q')
    if q:
        query += """ 
        WHERE Kode_Pengajuan_Hail LIKE %s 
        OR Kode_Alat_Hail LIKE %s 
        OR NIP_Hail LIKE %s
        """
        cursor.execute(query, (f"%{q}%", f"%{q}%", f"%{q}%"))
    else:
        cursor.execute(query)

    data = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "pengajuan_penghancuran.html",
        Pengajuan_Penghancuran=data,
        active_page='pengajuan_penghancuran'
    )

# ================= PENGHANCURAN =================
@app.route("/penghancuran")
@login_required
@admin_required
def penghancuran():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    query = "SELECT * FROM penghancuran_hail"

    q = request.args.get('q')
    if q:
        query += """
        WHERE Kode_Penghancuran_Hail LIKE %s
        OR Kode_Alat_Hail LIKE %s
        OR Nomor_Surat_Hail LIKE %s
        """
        cursor.execute(query, (f"%{q}%", f"%{q}%", f"%{q}%"))
    else:
        cursor.execute(query)

    data = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "penghancuran.html",
        Penghancuran=data,
        active_page='penghancuran'
    )



if __name__ == "__main__":
    app.run(debug=True)