from flask import Flask, render_template, request, redirect, url_for
import pandas as pd
import joblib

app = Flask(__name__)


model = joblib.load("model/fraud_model.pkl")


USERNAME = "admin"
PASSWORD = "1234"



@app.route('/')
def home():
    return render_template('login.html')



@app.route('/login', methods=['POST'])
def login():

    username = request.form['username']
    password = request.form['password']

    if username == USERNAME and password == PASSWORD:
        return redirect(url_for('dashboard'))

    return "Invalid Username or Password"


@app.route('/dashboard')
def dashboard():

    return render_template(
        'dashboard.html',
        total=0,
        fraud=0,
        safe=0,
        risk="LOW RISK",
        fraud_percentage=0,
        tables=[]
    )



@app.route('/upload', methods=['POST'])
def upload():

    file = request.files['file']

    data = pd.read_csv(file)

    X = data.drop("Class", axis=1, errors='ignore')

    predictions = model.predict(X)

    data['Prediction'] = predictions

    fraud_transactions = data[data['Prediction'] == 1].head(10)

    fraud_count = sum(predictions)

    safe_count = len(predictions) - fraud_count

    fraud_percentage = (fraud_count / len(predictions)) * 100

    if fraud_percentage > 30:
        risk = "HIGH RISK"

    elif fraud_percentage > 10:
        risk = "MEDIUM RISK"

    else:
        risk = "LOW RISK"

    return render_template(
        'dashboard.html',
        total=len(predictions),
        fraud=fraud_count,
        safe=safe_count,
        risk=risk,
        fraud_percentage=round(fraud_percentage, 2),
        tables=[fraud_transactions.to_html(classes='table', index=False)]
    )


if __name__ == '__main__':
    app.run(debug=True)