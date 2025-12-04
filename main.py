import pandas as pd  # Library untuk manipulasi data dalam bentuk DataFrame
import pickle  # Library untuk memuat model machine learning yang sudah disimpan
from flask import Flask, request, jsonify, render_template  # Flask untuk membuat web API, request untuk menerima data, jsonify untuk mengirim response JSON
from flask_cors import CORS  # Import Flask-CORS untuk mengizinkan akses dari domain berbeda (Cross-Origin Resource Sharing)


# Membuat aplikasi Flask
app = Flask(__name__)


# Aktifkan CORS - Mengizinkan semua domain untuk mengakses API ini
# CORS diperlukan agar frontend (seperti website) dari domain lain bisa mengakses API ini
CORS(app)  # Mengizinkan semua domain


# Muat model yang sudah disimpan dari file model.pkl
# Model ini adalah hasil training yang sudah dilakukan sebelumnya
with open('model.pkl', 'rb') as file:  # 'rb' = read binary, karena file pickle adalah file binary
    model = pickle.load(file)  # Memuat model ke dalam variabel 'model'


# Endpoint untuk halaman home /
# Endpoint ini hanya menampilkan pesan selamat datang ketika user mengakses root URL
@app.route('/')
def welcome():
    return "<h1>Selamat Datang di API DS Model</h1>"


# Endpoint untuk menampilkan halaman form prediksi
# Method GET untuk menampilkan form HTML
@app.route('/predict', methods=['GET'])
def predict_form():
    return render_template('predict.html')


# Endpoint untuk memprediksi diabetes
# Endpoint ini menerima data pasien dan mengembalikan prediksi diabetes
# Method POST digunakan karena kita mengirim data untuk diproses
@app.route('/predict', methods=['POST'])
def predict_diabetes():
    try:
        # Ambil data dari request body dalam format JSON
        # Data dikirim dari client (frontend/Postman) dalam format JSON
        data = request.get_json()


        # Buat DataFrame dengan nama kolom yang sesuai
        # DataFrame diperlukan karena model sklearn membutuhkan input dalam format DataFrame
        # Kolom-kolom ini harus sesuai dengan kolom yang digunakan saat training model
        input_data = pd.DataFrame([{
            "Pregnancies": data['Pregnancies'],  # Jumlah kehamilan
            "Glucose": data['Glucose'],  # Kadar glukosa dalam darah
            "BloodPressure": data['BloodPressure'],  # Tekanan darah
            "SkinThickness": data['SkinThickness'],  # Ketebalan kulit
            "Insulin": data['Insulin'],  # Kadar insulin
            "BMI": data['BMI'],  # Body Mass Index (indeks massa tubuh)
            "DiabetesPedigreeFunction": data['DiabetesPedigreeFunction'],  # Fungsi silsilah diabetes
            "Age": data['Age']  # Umur pasien
        }])


        # Random Forest dan CNN tidak memerlukan normalisasi data seperti KNN
        # Data bisa langsung digunakan untuk prediksi
        
        # Melakukan prediksi dengan model yang sudah dimuat
        # predict() mengembalikan array dengan nilai 0 (negatif) atau 1 (positif diabetes)
        prediction = model.predict(input_data)


        # Mendapatkan probabilitas prediksi untuk setiap kelas
        # predict_proba() mengembalikan probabilitas untuk kelas 0 dan kelas 1
        probabilities = model.predict_proba(input_data)


        # Probabilitas positif dan negatif dalam bentuk persentase
        probability_negative = probabilities[0][0] * 100  # Probabilitas untuk kelas 0 (tidak diabetes) - dikali 100 untuk persentase
        probability_positive = probabilities[0][1] * 100  # Probabilitas untuk kelas 1 (diabetes) - dikali 100 untuk persentase


        # Prediksi output (0 atau 1, di mana 1 berarti positif diabetes)
        # Membuat pesan yang mudah dipahami berdasarkan hasil prediksi
        if prediction[0] == 1:
            result = f'Anda memiliki peluang menderita diabetes berdasarkan model Random Forest kami. Kemungkinan menderita diabetes adalah {probability_positive:.2f}%.'
        else:
            result = 'Hasil prediksi menunjukkan Anda kemungkinan rendah terkena diabetes.'


        # Kembalikan hasil prediksi dan probabilitas dalam bentuk JSON
        # jsonify() mengubah dictionary Python menjadi response JSON yang bisa dibaca oleh client
        return jsonify({
            'prediction': result,  # Pesan hasil prediksi
            'probabilities': {
                'negative': f"{probability_negative:.2f}%",  # Format 2 desimal untuk probabilitas negatif
                'positive': f"{probability_positive:.2f}%"  # Format 2 desimal untuk probabilitas positif
            }
        })


    except Exception as e:
        # Jika terjadi error (misalnya data tidak lengkap atau format salah)
        # Kembalikan pesan error dengan status code 400 (Bad Request)
        return jsonify({'error': str(e)}), 400




# Jalankan aplikasi Flask
# if __name__ == '__main__': memastikan kode ini hanya dijalankan jika file ini dieksekusi langsung
# (tidak dijalankan jika file ini diimpor sebagai module)
if __name__ == '__main__':
    app.run(debug=True)  # debug=True memberikan informasi error yang detail dan auto-reload saat development
