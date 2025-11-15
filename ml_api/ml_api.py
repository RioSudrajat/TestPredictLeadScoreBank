import joblib
import pandas as pd
from flask import Flask, request, jsonify
from flask_cors import CORS
from sklearn.pipeline import Pipeline 

app = Flask(__name__)
CORS(app)  

# --- KOREKSI PENTING: Bikin Pipeline PREDIKSI ---
# 1. GANTI NAMA FILE INI SESUAI MODEL JUARAMU
NAMA_FILE_MODEL_JUARA = 'model_tuned_random_forest.joblib' 

try:
    pipeline_latihan = joblib.load(NAMA_FILE_MODEL_JUARA)
    print(f"Model Latihan ({NAMA_FILE_MODEL_JUARA}) berhasil di-load.")
except FileNotFoundError:
    print(f"ERROR: File '{NAMA_FILE_MODEL_JUARA}' tidak ditemukan. Pastikan ada di folder ini.")
    exit()

# 2. Ambil HANYA preprocessor dan model-nya
preprocessor = pipeline_latihan.named_steps['preprocessor']
model_terbaik = pipeline_latihan.named_steps['model']

# 3. Bikin pipeline PREDIKSI (TANPA SMOTE)
pipeline_prediksi = Pipeline(steps=[
    ('preprocessor', preprocessor),
    ('model', model_terbaik)
])
print("Pipeline PREDIKSI (tanpa SMOTE) berhasil dibuat.")


# === 4. Fungsi Feature Engineering (WAJIB SAMA) ===
def apply_feature_engineering(df):
    """Menerapkan FE yang sama persis dari notebook ke data baru."""
    print("Menerapkan Feature Engineering...")

    # 1. Binning 'age' -> 'age_group'
    age_bins = [0, 29, 39, 49, 59, 100]
    age_labels = ['<30', '30-39', '40-49', '50-59', '60+']
    # Pastikan data 'age' adalah numerik
    df['age'] = pd.to_numeric(df['age'])
    df['age_group'] = pd.cut(df['age'], bins=age_bins, labels=age_labels, right=False)

    # 2. Konsolidasi 'education'
    df['education'] = df['education'].replace(
        ['basic.4y', 'basic.6y', 'basic.9y'], 
        'basic'
    )

    # 3. Transformasi 'pdays' -> 'pernah_kontak'
    # Pastikan data 'pdays' adalah numerik
    df['pdays'] = pd.to_numeric(df['pdays'])
    df['pernah_kontak'] = df['pdays'].apply(lambda x: 'no' if x == 999 else 'yes')

    # 4. Buat Fitur Rasio
    # Pastikan data 'previous' dan 'campaign' adalah numerik
    df['previous'] = pd.to_numeric(df['previous'])
    df['campaign'] = pd.to_numeric(df['campaign'])

    total_contacts = df['previous'] + df['campaign']
    df['previous_ratio'] = df['previous'] / total_contacts
    df['previous_ratio'] = df['previous_ratio'].fillna(0)

    # 5. Drop kolom asli yang sudah "diganti"
    # Ini HARUS SAMA PERSIS dengan 'X' yang kita buat di notebook
    kolom_final = [
        'job', 'marital', 'education', 'default', 'housing', 'loan', 'contact', 
        'month', 'day_of_week', 'campaign', 'previous', 'poutcome', 
        'emp.var.rate', 'cons.price.idx', 'cons.conf.idx', 'euribor3m', 
        'nr.employed', 'age_group', 'pernah_kontak', 'previous_ratio'
    ]

    # Pastikan semua kolom ada
    for col in kolom_final:
        if col not in df.columns:
            print(f"Warning: Kolom {col} tidak ada di input, mungkin ada masalah.")

    # Re-order kolom agar sama persis
    return df[kolom_final]


@app.route('/predict', methods=['POST'])
def predict_score():
    try:
        # 1. Ambil data mentah dari Node.js
        data_mentah = request.get_json()
        df = pd.DataFrame([data_mentah]) # Ubah JSON jadi DataFrame

        # 2. Lakukan Feature Engineering
        df_engineered = apply_feature_engineering(df)

        # 3. Lakukan Prediksi (SKOR PROBABILITAS)
        skor = pipeline_prediksi.predict_proba(df_engineered)[0] # Ambil proba

        # 4. Kirim skor 'yes' (indeks ke-1)
        output = {'score': skor[1]}
        return jsonify(output)

    except Exception as e:
        return jsonify({'error': str(e)}), 400

if __name__ == '__main__':
    print("Menjalankan ML API Server di http://127.0.0.1:5000")
    app.run(port=5000, debug=True)