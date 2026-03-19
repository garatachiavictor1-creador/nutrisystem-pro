
from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS patients
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT, age INTEGER, sex TEXT,
                  weight REAL, height REAL, activity REAL)''')
    conn.commit()
    conn.close()

def calculate(p):
    weight, height, age = p[4], p[5], p[2]
    sex = p[3]
    activity = p[6]

    if sex == 'M':
        tmb = 10*weight + 6.25*height - 5*age + 5
    else:
        tmb = 10*weight + 6.25*height - 5*age - 161

    get = tmb * activity
    protein = weight * 1.5
    fat = (get * 0.25) / 9
    carbs = (get - (protein*4 + fat*9)) / 4

    return round(tmb,2), round(get,2), round(protein,2), round(fat,2), round(carbs,2)

def generate_diet(get):
    # simple SMAE mock distribution
    return {
        "Desayuno": "Avena + fruta + proteína",
        "Comida": "Pollo + arroz + verduras",
        "Cena": "Ensalada + proteína ligera"
    }

@app.route('/')
def index():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("SELECT * FROM patients")
    patients = c.fetchall()
    conn.close()
    return render_template('index.html', patients=patients)

@app.route('/add', methods=['GET','POST'])
def add():
    if request.method == 'POST':
        data = request.form
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute("INSERT INTO patients (name, age, sex, weight, height, activity) VALUES (?,?,?,?,?,?)",
                  (data['name'], data['age'], data['sex'], data['weight'], data['height'], data['activity']))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))
    return render_template('add.html')

@app.route('/patient/<int:id>')
def patient(id):
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("SELECT * FROM patients WHERE id=?", (id,))
    p = c.fetchone()
    conn.close()

    tmb, get, protein, fat, carbs = calculate(p)
    diet = generate_diet(get)

    return render_template('patient.html', p=p, tmb=tmb, get=get,
                           protein=protein, fat=fat, carbs=carbs, diet=diet)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
