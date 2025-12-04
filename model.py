import numpy as np  # Mengimpor library NumPy untuk manipulasi data numerik.
import pandas as pd  # Mengimpor library Pandas untuk menangani data dalam format DataFrame.
import pickle  # Mengimpor library Pickle untuk menyimpan dan memuat model yang telah dilatih.
import argparse
from sklearn.model_selection import train_test_split  # Mengimpor fungsi train_test_split dari scikit-learn untuk membagi data menjadi data pelatihan dan pengujian.
from sklearn.ensemble import RandomForestClassifier  # Mengimpor Random Forest untuk model klasifikasi.
from sklearn.metrics import classification_report  # Mengimpor classification_report untuk evaluasi model.

# Optional deep learning imports (used only when --model cnn is selected)
try:
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import Conv1D, Dense, Flatten, Dropout
    from tensorflow.keras.callbacks import EarlyStopping
    _HAS_TF = True
except Exception:
    _HAS_TF = False

# Load data  # Memuat dataset diabetes dari file CSV yang berisi informasi pasien dan hasil pemeriksaan diabetes.
data = pd.read_csv('diabetes.csv')  # Membaca data dari file 'diabetes.csv' menggunakan pandas.

X = data.drop('Outcome', axis=1)  # Membuat data prediktor (fitur) dengan menghapus kolom 'Outcome' dari dataset.
y = data['Outcome']  # Menentukan variabel target (klasifikasi) yang akan digunakan untuk model.

# Split data  # Memisahkan data menjadi dataset pelatihan (80%) dan pengujian (20%).
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42
)  # Menggunakan fungsi train_test_split dari scikit-learn untuk membagi data.


def train_rf(n_estimators=100, random_state=42):
    """Latih Random Forest, tampilkan evaluasi, dan simpan model serta data uji."""
    model = RandomForestClassifier(n_estimators=n_estimators, random_state=random_state)
    model.fit(X_train, y_train)

    # Evaluate
    score = model.score(X_test, y_test)
    print(f'Random Forest score: {score:.4f}')
    y_pred = model.predict(X_test)
    print('Classification report:')
    print(classification_report(y_test, y_pred))

    # Save model (pickle)
    with open('model.pkl', 'wb') as file:
        pickle.dump(model, file)

    # Save test data
    X_test.to_csv('X_test.csv', index=False)
    y_test.to_csv('y_test.csv', index=False)


def train_cnn(epochs=50, batch_size=32, random_state=42):
    """Latih model CNN 1D pada data fitur tabular (reshape ke 3D), evaluasi, dan simpan model Keras."""
    if not _HAS_TF:
        raise RuntimeError('TensorFlow/Keras not available. Install with: pip install tensorflow')

    # Prepare data: convert to numpy and add channel dimension for Conv1D
    Xtr = X_train.values.astype('float32')
    Xte = X_test.values.astype('float32')
    n_features = Xtr.shape[1]
    Xtr = Xtr.reshape((-1, n_features, 1))
    Xte = Xte.reshape((-1, n_features, 1))

    ytr = y_train.values.astype('float32')
    yte = y_test.values.astype('float32')

    # Simple 1D CNN
    model = Sequential([
        Conv1D(32, kernel_size=3, activation='relu', input_shape=(n_features, 1)),
        Conv1D(64, kernel_size=3, activation='relu'),
        Flatten(),
        Dense(64, activation='relu'),
        Dropout(0.5),
        Dense(1, activation='sigmoid')
    ])

    model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])

    es = EarlyStopping(monitor='val_loss', patience=8, restore_best_weights=True)
    model.fit(Xtr, ytr, epochs=epochs, batch_size=batch_size, validation_split=0.1, callbacks=[es], verbose=2)

    # Evaluate
    loss, acc = model.evaluate(Xte, yte, verbose=0)
    print(f'CNN test accuracy: {acc:.4f} (loss: {loss:.4f})')
    y_prob = model.predict(Xte)
    y_pred = (y_prob.ravel() > 0.5).astype(int)
    print('Classification report:')
    print(classification_report(yte, y_pred))

    # Save Keras model
    model.save('model_cnn.h5')

    # Save test data
    X_test.to_csv('X_test.csv', index=False)
    y_test.to_csv('y_test.csv', index=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Train a model on diabetes dataset')
    parser.add_argument('--model', choices=['rf', 'cnn'], default='rf', help='Which model to train (rf or cnn)')
    parser.add_argument('--n_estimators', type=int, default=100, help='Number of trees for Random Forest')
    parser.add_argument('--epochs', type=int, default=50, help='Epochs for CNN training')
    parser.add_argument('--batch_size', type=int, default=32, help='Batch size for CNN training')
    args = parser.parse_args()

    if args.model == 'rf':
        train_rf(n_estimators=args.n_estimators)
    else:
        try:
            train_cnn(epochs=args.epochs, batch_size=args.batch_size)
        except RuntimeError as e:
            print(str(e))
            print('To use CNN, install TensorFlow: pip install tensorflow')
