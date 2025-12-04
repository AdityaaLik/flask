from flask import Flask, render_template
from flask import request

# Membuat objek aplikasi Flask
app = Flask(__name__)

# Menentukan route untuk halaman utama

def hello_world():
    title = "Home Page"
    return render_template('index.html', title=title)

@app.route('/about')
def about():
    title = "About Page"
    return render_template('about.html', title=title)

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        # Proses data form di sini
        name = request.form['nama']
        email = request.form['email']
        message = request.form['pesan']
        # Simpan atau kirim data sesuai kebutuhan
        print (f"Nama: {name}, Email: {email}, Pesan: {pesan}")

    title = "Contact Page"
    return render_template('contact.html', title=title)

@app.route('/pmb', methods=['GET', 'POST'])
def pmb():
    if request.method == 'POST':
        # Proses data form pmb di sini
        nama = request.form['nama']
        alamat = request.form['email']
        tempat_lahir = request.form['tempat_lahir']
        tanggal_lahir = request.form['tanggal_lahir']
        asal_sma = request.form['asal_sma']
        foto = request.files['foto']

        # Simpan file foto ke direktori uploads
        foto.save(f"./uploads/{foto.filename}")

        # Simpan atau kirim data sesuai kebutuhan
        print(f"Nama: {nama}, Alamat: {alamat}, Jurusan: {tempat_lahir}, Tanggal Lahir: {tanggal_lahir}, Asal SMA: {asal_sma}, Foto: {foto.filename}")

    title = "Penerimaan Mahasiswa Baru"
    return render_template('pmb.html', title=title)

# Menjalankan aplikasi
if __name__ == '__main__':
    app.run(debug=True)
