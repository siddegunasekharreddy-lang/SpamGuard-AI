# 🛡️ SpamGuard AI

A full-stack SMS spam detection web application built with **supervised machine learning**.

SpamGuard AI classifies a text message as:
- **Spam** — unsolicited, deceptive, or potentially harmful message.
- **Ham** — a normal, non-spam message.

## Features

- Responsive dashboard and message-analysis interface
- Real ML predictions using TF-IDF + Multinomial Naive Bayes
- Confidence score (model probability, not a guarantee of correctness)
- SQLite scan history
- Dashboard totals for scanned, spam, and ham messages
- Export scan history to CSV and clear history
- Example messages for quick testing
- About page explaining the ML workflow
- Dataset downloads automatically during model training

## Tech stack

Python, Flask, scikit-learn, Pandas, TF-IDF, Multinomial Naive Bayes, SQLite, HTML, CSS, JavaScript.

## Requirements

- Python 3.10 or newer recommended
- Internet connection for the first training run (to download the UCI dataset)
- VS Code (recommended)

## Run on Windows (PowerShell)

Open this folder in VS Code. In the terminal, run:

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python train_model.py
python app.py
```

If PowerShell blocks activation, you can use Command Prompt instead:

```cmd
venv\Scripts\activate.bat
```

Then open **http://127.0.0.1:5000** in your browser.

### Important

Run `python train_model.py` once before starting the website. It downloads the UCI SMS Spam Collection dataset into `dataset/`, trains the classifier, and saves `model/spam_model.joblib`.

Do not rename the `train_model.py` file or create a folder with the same name.

## Git and GitHub

After testing locally:

```bash
git init
git add .
git status
git commit -m "Build SpamGuard AI spam detection website"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/SpamGuard-AI.git
git push -u origin main
```

Create an empty GitHub repository named `SpamGuard-AI` first. Replace `YOUR-USERNAME` with your GitHub username. Do not commit your `venv/`, local SQLite database, or downloaded dataset.

## Project structure

```text
SpamGuard-AI/
├── app.py
├── train_model.py
├── requirements.txt
├── README.md
├── .gitignore
├── dataset/              # downloaded by train_model.py
├── model/                # trained model saved here
├── templates/
│   ├── base.html
│   ├── index.html
│   └── about.html
└── static/
    ├── css/style.css
    └── js/app.js
```

## Model and evaluation

The training script creates a stratified 80/20 train-test split and prints accuracy, precision, recall, F1-score, and a confusion matrix. Results depend on the dataset and split. High confidence does not mean a prediction is guaranteed correct.

## Dataset

UCI SMS Spam Collection: https://archive.ics.uci.edu/dataset/228/sms+spam+collection

## Disclaimer

This is an educational machine-learning project. It is not a security product and should not be used as the sole basis for deciding whether a message, link, or sender is safe. Do not enter private or sensitive messages into a publicly deployed demo.
