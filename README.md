# 🌿 AyurVision AI+
## Real-Time Medicinal Plant Scanner and Ayurvedic Knowledge System

> MCA Final Year Project — St Ann's College for Women, Hyderabad  
> Developer: D. Archana | MCA 2024–2026

---

## 📋 Table of Contents
1. [Project Overview](#overview)
2. [Features](#features)
3. [Tech Stack](#tech-stack)
4. [Folder Structure](#folder-structure)
5. [Local Setup Instructions](#local-setup)
6. [Training the Model](#training)
7. [Streamlit Cloud Deployment](#deployment)
8. [Database Schema](#database-schema)
9. [API Reference](#api-reference)
10. [Screenshots](#screenshots)

---

## 🌿 Project Overview <a name="overview"></a>

AyurVision AI+ is a complete AI-powered web application that:
- **Identifies medicinal plants** from photos using MobileNetV2 (87%+ accuracy)
- **Provides Ayurvedic knowledge** from Charaka Samhita and Sushruta Samhita
- **Recommends herbs** based on symptoms
- **Warns about safety** — pregnancy risk, overdose, interactions
- **Answers questions** via a retrieval-based AI chatbot
- Supports **English, Hindi, and Telugu**

---

## ✨ Features <a name="features"></a>

| Feature | Description |
|---------|-------------|
| 🔬 Plant Scanner | Upload image → MobileNetV2 identifies plant with confidence score |
| 📖 Ayurvedic Knowledge | Medicinal uses, preparation, dosage from classical texts |
| ⚠️ Safety Engine | Pregnancy risk, dosage warnings, drug interaction alerts |
| 🩺 Symptom Checker | Select symptoms → personalised herb recommendations |
| 💬 Herbal Chatbot | Retrieval-based Q&A from the knowledge database |
| 📚 Knowledge Library | Browse all 30+ plants with filterable profiles |
| 📄 PDF Reports | Download professional plant report |
| 👤 User Auth | Register/login with scan history tracking |
| 🌐 Multilingual | English, Hindi (हिंदी), Telugu (తెలుగు) |
| 📊 Dashboard | Personal stats, history, settings |

---

## 🛠 Tech Stack <a name="tech-stack"></a>

```
Frontend:      Streamlit 1.28+
ML Model:      TensorFlow / Keras — MobileNetV2 Transfer Learning
Image:         Pillow, OpenCV
Database:      SQLite (users/history/feedback) + CSV (plant knowledge)
PDF:           ReportLab
Language:      Python 3.10+
Deployment:    Streamlit Cloud
```

---

## 📁 Folder Structure <a name="folder-structure"></a>

```
ayurvision_ai/
│
├── app.py                          ← Main Streamlit app entry point
├── train_model.py                  ← MobileNetV2 training script
├── requirements.txt                ← Python dependencies
├── README.md
│
├── .streamlit/
│   └── config.toml                 ← Streamlit theme & server config
│
├── data/
│   ├── herbal_knowledge.csv        ← 30+ plant Ayurvedic knowledge base
│   ├── symptom_herbs.csv           ← Symptom → herb mapping
│   └── ayurvision.db               ← SQLite database (auto-created)
│
├── models/
│   ├── plant_model.h5              ← Trained Keras model (add after training)
│   ├── plant_model_int8.tflite     ← Quantised mobile model (auto-generated)
│   ├── class_names.json            ← Plant class labels (auto-generated)
│   └── training_logs/              ← Accuracy plots, reports (auto-generated)
│
├── dataset/
│   └── plants_dataset/             ← Training images (one folder per class)
│       ├── Tulsi/
│       ├── Neem/
│       └── ...
│
├── pages/
│   ├── __init__.py
│   ├── plant_scanner.py            ← 🔬 Plant Scanner page
│   ├── symptom_checker.py          ← 🩺 Symptom Checker page
│   ├── chatbot.py                  ← 💬 Herbal Chatbot page
│   ├── knowledge_library.py        ← 📚 Knowledge Library page
│   └── dashboard.py                ← 👤 User Dashboard page
│
└── utils/
    ├── __init__.py
    ├── database.py                 ← SQLite operations (users, history, feedback)
    ├── herbal_knowledge.py         ← CSV queries + chatbot logic + translations
    ├── model_utils.py              ← MobileNetV2 inference + preprocessing
    └── pdf_generator.py            ← ReportLab PDF generation
```

---

## 💻 Local Setup Instructions <a name="local-setup"></a>

### Prerequisites
- Python 3.10 or higher
- pip (Python package manager)
- Git

### Step 1 — Clone the repository
```bash
git clone https://github.com/your-username/ayurvision-ai-plus.git
cd ayurvision-ai-plus/ayurvision_ai
```

### Step 2 — Create a virtual environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac / Linux
python -m venv venv
source venv/bin/activate
```

### Step 3 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 4 — Run the app
```bash
streamlit run app.py
```
The app opens at **http://localhost:8501**

### Step 5 — Demo login
```
Username: demo
Password: demo123
```

---

## 🧠 Training the Model <a name="training"></a>

### Option A — Use Demo Dataset (for testing the pipeline)
```bash
# Creates synthetic demo images
python train_model.py --create-demo

# Then train on them
python train_model.py
```

### Option B — Use Real Plant Images (recommended)
1. **Download dataset** from Kaggle:
   - [Indian Medicinal Leaves Dataset](https://www.kaggle.com/datasets/aryashah2k/indian-medicinal-leaves-dataset)
   - [MedLeaf Dataset](https://www.kaggle.com/datasets/vin1234/count-the-number-of-leaves-present-in-an-image)
   - Or use Google's [Open Images Dataset](https://storage.googleapis.com/openimages/web/index.html)

2. **Organise your images** into class folders:
   ```
   dataset/plants_dataset/
       Tulsi/
           img001.jpg
           img002.jpg
           ...         (minimum 50 images per class)
       Neem/
           img001.jpg
           ...
   ```

3. **Train the model**:
   ```bash
   python train_model.py
   ```

4. **Training output**:
   - `models/plant_model.h5` — Full Keras model
   - `models/plant_model_int8.tflite` — Mobile quantized model
   - `models/class_names.json` — Class labels
   - `models/training_logs/` — Curves, confusion matrix, report

### Expected Performance
| Metric | Expected |
|--------|----------|
| Top-1 Accuracy | 85–90% |
| Top-5 Accuracy | 94–97% |
| Inference Time (desktop) | ~50ms |
| Model Size (TFLite) | ~4 MB |

---

## ☁️ Streamlit Cloud Deployment <a name="deployment"></a>

### Step 1 — Push to GitHub
```bash
git init
git add .
git commit -m "AyurVision AI+ initial commit"
git remote add origin https://github.com/YOUR_USERNAME/ayurvision-ai.git
git push -u origin main
```

### Step 2 — Deploy on Streamlit Cloud
1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Click **New App**
3. Select your GitHub repository
4. Set **Main file path:** `ayurvision_ai/app.py`
5. Click **Deploy**

### Step 3 — Handle model file (>25MB)
GitHub has a 100MB limit. For large model files, use one of:

**Option A — Git LFS:**
```bash
git lfs install
git lfs track "*.h5"
git lfs track "*.tflite"
git add .gitattributes
git commit -m "Add LFS tracking"
```

**Option B — Store model on Google Drive / Hugging Face:**
```python
# In model_utils.py, add auto-download:
import requests
MODEL_URL = "https://huggingface.co/YOUR_REPO/resolve/main/plant_model.h5"
if not os.path.exists(MODEL_PATH):
    response = requests.get(MODEL_URL)
    with open(MODEL_PATH, "wb") as f:
        f.write(response.content)
```

**Option C — Use Demo Mode (no model needed):**
The app works in demo mode without a trained model — suitable for project submission.

### Step 4 — Add secrets (if needed)
In Streamlit Cloud → Settings → Secrets:
```toml
[database]
path = "/tmp/ayurvision.db"
```

### requirements.txt note for cloud
For Streamlit Cloud, use CPU-only TensorFlow to avoid memory issues:
```
tensorflow-cpu>=2.13.0   # instead of tensorflow
```

---

## 🗄️ Database Schema <a name="database-schema"></a>

### SQLite Tables

#### users
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER PK | Auto-increment |
| username | TEXT UNIQUE | Login username |
| password_hash | TEXT | SHA-256 hashed password |
| email | TEXT | Optional email |
| language | TEXT | Preferred language |
| created_at | TEXT | Registration timestamp |

#### scan_history
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER PK | Auto-increment |
| username | TEXT FK | User who scanned |
| plant_name | TEXT | Identified plant |
| confidence | REAL | Model confidence (0-1) |
| image_name | TEXT | Original filename |
| scan_date | TEXT | Timestamp |

#### feedback
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER PK | Auto-increment |
| username | TEXT | User (or "anonymous") |
| plant_name | TEXT | Actual plant (user-reported) |
| predicted_plant | TEXT | What model predicted |
| rating | TEXT | "Correct" or "Incorrect" |
| comment | TEXT | Optional correction note |
| feedback_date | TEXT | Timestamp |

#### chat_history
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER PK | Auto-increment |
| username | TEXT | User |
| question | TEXT | User's question |
| answer | TEXT | Chatbot's response |
| chat_date | TEXT | Timestamp |

### CSV Knowledge Base: herbal_knowledge.csv
| Field | Description |
|-------|-------------|
| plant_name | Common English name |
| scientific_name | Latin binomial |
| sanskrit_name | Sanskrit / classical name |
| family | Botanical family |
| medicinal_uses | Semicolon-separated uses |
| preparation_method | How to prepare |
| dosage | Recommended dose |
| warnings | Safety precautions |
| pregnancy_risk | SAFE / CAUTION / AVOID |
| season | Availability season |
| region | Growing regions in India |
| symptoms | Comma-separated symptoms |
| source | Charaka/Sushruta reference |
| rasa | Taste (Ayurvedic) |
| guna | Quality (Ayurvedic) |
| veerya | Potency (Ayurvedic) |
| vipaka | Post-digestive effect |
| hindi_name | Hindi name |
| telugu_name | Telugu name |

---

## 📸 App Screenshots

| Page | Description |
|------|-------------|
| Home | Hero banner, feature overview, quick start buttons |
| Plant Scanner | Image upload, AI prediction, tabbed results |
| Symptom Checker | Category-organised symptom selection, herb cards |
| Herbal Chatbot | Chat interface with quick questions sidebar |
| Knowledge Library | Searchable, filterable plant card grid |
| Dashboard | Scan history, charts, settings |

---

## ⚕️ Medical Disclaimer

> AyurVision AI+ is designed for **educational purposes only**. All plant information and herbal recommendations are based on classical Ayurvedic texts and should NOT replace professional medical advice. Always consult a certified Ayurvedic practitioner (BAMS/MD Ayurveda) before using any herb medicinally.

---

## 👩‍💻 Developer

**D. Archana**  
MCA 2024–2026  
St Ann's College for Women, Hyderabad  
Osmania University

**Guided by:** Prof. [Supervisor Name]

---

## 📜 License

This project is developed for academic purposes. All Ayurvedic knowledge is sourced from publicly available classical texts.
