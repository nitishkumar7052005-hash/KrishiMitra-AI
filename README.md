# 🌱 KrishiMitra AI – Smart Plant Disease Detection System

**KrishiMitra AI** is an AI-powered agriculture assistance platform designed to help farmers identify plant diseases, understand their causes, and get useful treatment recommendations.

The system uses a Deep Learning model based on **MobileNetV2** to detect plant diseases from uploaded leaf images. It also provides weather information, AI-based farming assistance, and disease detection history.

## 🚀 Features

- 🌿 **Plant Disease Detection:** Detect plant diseases using leaf images.
- 🤖 **AI Farming Assistant:** Get agriculture-related answers using Gemini AI.
- 💊 **Treatment Recommendations:** Get suggested treatments and precautions for detected diseases.
- 🌦️ **Weather Advisory:** Check weather information and farming-related advice.
- 📋 **Detection History:** View previous disease detection records.
- 🔐 **User Authentication:** Register, login, and manage your profile.
- 🎙️ **Voice Support:** Listen to AI-generated responses.
- 📱 **Responsive Interface:** User-friendly design for desktop and mobile devices.

## 🧠 AI Model

- Model Architecture: MobileNetV2
- Framework: TensorFlow / Keras
- Number of Classes: 15
- Dataset Images: 20,638
- Validation Accuracy: 94.89%

*Note: Accuracy is measured on the validation dataset.*

## 🛠️ Technologies Used

| Category | Technologies |
|---|---|
| Frontend | HTML, CSS, JavaScript, Bootstrap |
| Backend | Python, Flask |
| AI / Deep Learning | TensorFlow, Keras, MobileNetV2 |
| Database | SQLite |
| AI Chatbot | Google Gemini API |
| Weather | Weather API |
| Image Processing | Pillow |

## 📂 Project Structure

```text
KrishiMitra-AI/
│
├── app.py
├── config.py
├── requirements.txt
│
├── models/
│   └── plant_disease_model.keras
│
├── utils/
│   ├── disease_detection.py
│   ├── chatbot.py
│   └── weather_api.py
│
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── login.html
│   ├── register.html
│   ├── detection.html
│   ├── treatment.html
│   ├── weather.html
│   ├── assistant.html
│   └── history.html
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/nitishkumar7052005-hash/KrishiMitra-AI.git
```

### 2. Open Project Folder

```bash
cd KrishiMitra-AI
```

### 3. Create Virtual Environment

```bash
python -m venv venv
```

### 4. Activate Virtual Environment

**Windows:**

```bash
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure Environment Variables

Create a `.env` file in the project root directory.

```env
SECRET_KEY=your_secret_key
GEMINI_API_KEY=your_gemini_api_key
WEATHER_API_KEY=your_weather_api_key
```

Add your own API keys. Never upload your `.env` file to GitHub.

### 7. Run the Application

```bash
python app.py
