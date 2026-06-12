from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from pymongo import MongoClient
from bson.objectid import ObjectId
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = 'rehab_secret_key_2024'

# MongoDB connection
client = MongoClient('mongodb://localhost:27017/')
db = client['rehab_alcoholismo']

# Collections
users_col = db['usuarios']
evaluations_col = db['evaluaciones']
modules_col = db['modulos']
progress_col = db['progreso']

# ─── SEED modules if empty ───
def seed_modules():
    if modules_col.count_documents({}) == 0:
        modules = [
            {
                "numero": 1,
                "titulo": "Conociendo el Alcoholismo",
                "descripcion": "El alcoholismo es una enfermedad crónica y progresiva caracterizada por la dependencia física y psicológica hacia el alcohol.",
                "color": "yellow",
                "icono": "🧠",
                "contenido": [
                    {"subtitulo": "¿Qué es el Alcoholismo?", "texto": "Una persona con alcoholismo pierde gradualmente la capacidad de controlar el consumo, incluso cuando sabe que está afectando su salud, familia, trabajo o estudios."},
                    {"subtitulo": "¿Cómo actúa el Alcohol en el Organismo?", "texto": "El alcohol entra al torrente sanguíneo, llega al cerebro, disminuye la capacidad de razonamiento, reduce el autocontrol, altera la coordinación motriz y afecta la memoria."},
                    {"subtitulo": "Causas del Alcoholismo", "texto": "Las causas incluyen factores biológicos (herencia genética), psicológicos (estrés, ansiedad, depresión), sociales (presión de amistades) y económicos (desempleo, problemas financieros)."},
                    {"subtitulo": "Consecuencias", "texto": "Cirrosis hepática, gastritis, hipertensión, enfermedades cardiovasculares, depresión, violencia intrafamiliar, problemas legales y pérdida del empleo."}
                ]
            },
            {
                "numero": 2,
                "titulo": "Prevención y Control",
                "descripcion": "La prevención consiste en aplicar medidas que reduzcan el riesgo de desarrollar una dependencia al alcohol.",
                "color": "blue",
                "icono": "🛡️",
                "contenido": [
                    {"subtitulo": "Prevención Primaria", "texto": "Busca evitar que una persona comience a consumir alcohol mediante educación, actividades deportivas y talleres informativos."},
                    {"subtitulo": "Prevención Secundaria", "texto": "Detecta tempranamente conductas de riesgo mediante entrevistas, cuestionarios y seguimiento psicológico."},
                    {"subtitulo": "Prevención Terciaria", "texto": "Ayuda a evitar recaídas a través de terapias, grupos de apoyo y programas de rehabilitación."},
                    {"subtitulo": "Factores Protectores", "texto": "Relaciones familiares sanas, amigos positivos, metas personales, buen rendimiento académico y estabilidad emocional."}
                ]
            },
            {
                "numero": 3,
                "titulo": "Evaluación y Seguimiento",
                "descripcion": "Determinar si el usuario está mejorando durante su proceso de rehabilitación mediante evaluaciones periódicas.",
                "color": "green",
                "icono": "📊",
                "contenido": [
                    {"subtitulo": "Sistema de Puntuación", "texto": "Nunca=0pts, A veces=1pt, Frecuentemente=2pts, Siempre=3pts. Puntaje máximo: 30 puntos."},
                    {"subtitulo": "Interpretación", "texto": "0-10 puntos: Riesgo Alto. 11-20 puntos: Progreso Moderado. 21-30 puntos: Progreso Excelente."}
                ]
            },
            {
                "numero": 4,
                "titulo": "Motivación y Reintegración",
                "descripcion": "La motivación es uno de los factores más importantes para lograr una recuperación duradera.",
                "color": "red",
                "icono": "❤️",
                "contenido": [
                    {"subtitulo": "Importancia de la Motivación", "texto": "Permite mantener el compromiso con el tratamiento y superar las dificultades que puedan surgir durante la recuperación."},
                    {"subtitulo": "Beneficios de la Recuperación", "texto": "Más energía y salud, recuperación de confianza familiar, menor gasto económico y mayor desarrollo personal."},
                    {"subtitulo": "Frases Motivacionales", "texto": "\"Cada día sin alcohol es una victoria.\" - \"Tu recuperación vale cada esfuerzo.\" - \"El cambio comienza con una decisión.\""}
                ]
            }
        ]
        modules_col.insert_many(modules)

seed_modules()

# ─── HELPERS ───
def get_current_user():
    if 'user_id' in session:
        return users_col.find_one({'_id': ObjectId(session['user_id'])})
    return None

# ─── AUTH ROUTES ───
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = users_col.find_one({'email': email})
        if user and check_password_hash(user['password'], password):
            session['user_id'] = str(user['_id'])
            session['rol'] = user['rol']
            session['nombre'] = user['nombre']
            flash('¡Bienvenido de vuelta!', 'success')
            if user['rol'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            elif user['rol'] == 'especialista':
                return redirect(url_for('especialista_dashboard'))
            else:
                return redirect(url_for('paciente_dashboard'))
        flash('Credenciales incorrectas.', 'error')
    return render_template('login.html')

@app.route('/registro', methods=['GET', 'POST'])
def registro():
    if request.method == 'POST':
        nombre = request.form['nombre']
        email = request.form['email']
        password = request.form['password']
        rol = request.form.get('rol', 'paciente')
        if users_col.find_one({'email': email}):
            flash('El correo ya está registrado.', 'error')
        else:
            users_col.insert_one({
                'nombre': nombre,
                'email': email,
                'password': generate_password_hash(password),
                'rol': rol,
                'fecha_registro': datetime.now(),
                'activo': True
            })
            flash('Registro exitoso. Inicia sesión.', 'success')
            return redirect(url_for('login'))
    return render_template('registro.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

# ─── ADMIN ROUTES ───
@app.route('/admin')
def admin_dashboard():
    if session.get('rol') != 'admin':
        return redirect(url_for('login'))
    total_users = users_col.count_documents({})
    total_pacientes = users_col.count_documents({'rol': 'paciente'})
    total_especialistas = users_col.count_documents({'rol': 'especialista'})
    total_evaluaciones = evaluations_col.count_documents({})
    usuarios = list(users_col.find())
    return render_template('admin_dashboard.html',
        total_users=total_users,
        total_pacientes=total_pacientes,
        total_especialistas=total_especialistas,
        total_evaluaciones=total_evaluaciones,
        usuarios=usuarios
    )

@app.route('/admin/usuario/eliminar/<user_id>')
def eliminar_usuario(user_id):
    if session.get('rol') != 'admin':
        return redirect(url_for('login'))
    users_col.delete_one({'_id': ObjectId(user_id)})
    flash('Usuario eliminado.', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/reportes')
def reportes():
    if session.get('rol') != 'admin':
        return redirect(url_for('login'))
    evaluaciones = list(evaluations_col.find().sort('fecha', -1).limit(50))
    for e in evaluaciones:
        u = users_col.find_one({'_id': ObjectId(e['usuario_id'])})
        e['nombre_usuario'] = u['nombre'] if u else 'Desconocido'
    return render_template('reportes.html', evaluaciones=evaluaciones)

# ─── ESPECIALISTA ROUTES ───
@app.route('/especialista')
def especialista_dashboard():
    if session.get('rol') not in ['especialista', 'admin']:
        return redirect(url_for('login'))
    pacientes = list(users_col.find({'rol': 'paciente'}))
    for p in pacientes:
        last_eval = evaluations_col.find_one(
            {'usuario_id': str(p['_id'])},
            sort=[('fecha', -1)]
        )
        p['ultima_evaluacion'] = last_eval
    return render_template('especialista_dashboard.html', pacientes=pacientes)

@app.route('/especialista/paciente/<paciente_id>')
def ver_paciente(paciente_id):
    if session.get('rol') not in ['especialista', 'admin']:
        return redirect(url_for('login'))
    paciente = users_col.find_one({'_id': ObjectId(paciente_id)})
    evaluaciones = list(evaluations_col.find({'usuario_id': paciente_id}).sort('fecha', -1))
    return render_template('ver_paciente.html', paciente=paciente, evaluaciones=evaluaciones)

# ─── PACIENTE ROUTES ───
@app.route('/paciente')
def paciente_dashboard():
    if session.get('rol') != 'paciente':
        return redirect(url_for('login'))
    user = get_current_user()
    modulos = list(modules_col.find().sort('numero', 1))
    mis_evaluaciones = list(evaluations_col.find(
        {'usuario_id': session['user_id']}
    ).sort('fecha', -1).limit(5))
    return render_template('paciente_dashboard.html',
        user=user,
        modulos=modulos,
        evaluaciones=mis_evaluaciones
    )

@app.route('/modulo/<int:numero>')
def ver_modulo(numero):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if numero == 2:
        return render_template('modulo2.html')
    if numero == 4:
        return render_template('modulo4.html')
    modulo = modules_col.find_one({'numero': numero})
    return render_template('modulo.html', modulo=modulo)

# ── Datos de evaluación por temas ──
TEMAS_EVALUACION = [
    {
        "titulo": "Abstinencia y Salud",
        "icono": "🏥",
        "referencia": "Módulo 1 — Conociendo el Alcoholismo",
        "preguntas": [
            {"id": 1,  "texto": "He evitado consumir alcohol durante los últimos días."},
            {"id": 2,  "texto": "Me siento con más energía y mejor salud física."},
            {"id": 3,  "texto": "He dormido mejor desde que inicio el programa."},
        ]
    },
    {
        "titulo": "Prevención y Control",
        "icono": "🛡️",
        "referencia": "Módulo 2 — Prevención y Control",
        "preguntas": [
            {"id": 4,  "texto": "Evito los ambientes o situaciones de riesgo de consumo."},
            {"id": 5,  "texto": "Aplico estrategias de autocontrol cuando siento el impulso."},
            {"id": 6,  "texto": "Reconozco mis factores de riesgo personales."},
        ]
    },
    {
        "titulo": "Seguimiento y Participación",
        "icono": "📊",
        "referencia": "Módulo 3 — Evaluación y Seguimiento",
        "preguntas": [
            {"id": 7,  "texto": "Participé activamente en todas las actividades del programa."},
            {"id": 8,  "texto": "Cumplo con mis responsabilidades personales y laborales."},
            {"id": 9,  "texto": "Registro mis avances y emociones diariamente."},
        ]
    },
    {
        "titulo": "Motivación y Familia",
        "icono": "❤️",
        "referencia": "Módulo 4 — Motivación y Reintegración",
        "preguntas": [
            {"id": 10, "texto": "Tengo metas personales claras que me motivan a seguir."},
            {"id": 11, "texto": "La comunicación con mi familia ha mejorado."},
            {"id": 12, "texto": "Me siento motivado/a para continuar y completar el programa."},
            {"id": 13, "texto": "Considero que mi calidad de vida ha mejorado en general."},
            {"id": 14, "texto": "Controlo mejor mis emociones y reacciones ante el estrés."},
            {"id": 15, "texto": "Mantengo pensamientos positivos sobre mi recuperación."},
        ]
    }
]

@app.route('/evaluacion', methods=['GET', 'POST'])
def evaluacion():
    if session.get('rol') != 'paciente':
        return redirect(url_for('login'))

    # Lista plana de todas las preguntas (para compatibilidad)
    todas = []
    for t in TEMAS_EVALUACION:
        todas.extend(t['preguntas'])
    n_total = len(todas)
    puntaje_max = n_total * 3

    if request.method == 'POST':
        respuestas = []
        total = 0
        for i in range(n_total):
            val = int(request.form.get(f'p{i}', 0))
            respuestas.append(val)
            total += val

        umbral_alto = puntaje_max * 0.33
        umbral_mod  = puntaje_max * 0.66
        if total <= umbral_alto:
            nivel = 'Riesgo Alto'
            color = 'red'
        elif total <= umbral_mod:
            nivel = 'Progreso Moderado'
            color = 'yellow'
        else:
            nivel = 'Progreso Excelente'
            color = 'green'

        evaluations_col.insert_one({
            'usuario_id': session['user_id'],
            'nombre': session['nombre'],
            'respuestas': respuestas,
            'puntaje': total,
            'puntaje_max': puntaje_max,
            'nivel': nivel,
            'temas': TEMAS_EVALUACION,
            'fecha': datetime.now()
        })

        # ── Datos para gráficas ──
        areas = []
        idx = 0
        radar_labels, radar_data, radar_max_list = [], [], []
        for t in TEMAS_EVALUACION:
            n_q = len(t['preguntas'])
            obtenido = sum(respuestas[idx:idx+n_q])
            maximo   = n_q * 3
            pct      = round(obtenido / maximo * 100) if maximo else 0
            areas.append({
                "titulo":     t['titulo'],
                "icono":      t['icono'],
                "obtenido":   obtenido,
                "maximo":     maximo,
                "porcentaje": pct
            })
            radar_labels.append(t['titulo'])
            radar_data.append(obtenido)
            radar_max_list.append(maximo)
            idx += n_q

        bar_labels = [f"P{q['id']}" for t in TEMAS_EVALUACION for q in t['preguntas']]
        bar_data   = respuestas

        flash(f'Evaluación completada: {nivel} ({total}/{puntaje_max} pts)', 'success')
        return render_template('resultado_evaluacion.html',
            puntaje=total, puntaje_max=puntaje_max,
            nivel=nivel, color=color,
            areas=areas,
            radar_labels=radar_labels,
            radar_data=radar_data,
            radar_max=radar_max_list,
            bar_labels=bar_labels,
            bar_data=bar_data
        )

    return render_template('evaluacion.html',
        temas=TEMAS_EVALUACION,
        preguntas_total=n_total
    )

@app.route('/api/stats')
def api_stats():
    if 'user_id' not in session:
        return jsonify({'error': 'No autorizado'}), 401
    evaluaciones = list(evaluations_col.find(
        {'usuario_id': session['user_id']}
    ).sort('fecha', -1).limit(10))
    data = [{'fecha': str(e['fecha'].strftime('%d/%m')), 'puntaje': e['puntaje']} for e in evaluaciones]
    return jsonify(data[::-1])

if __name__ == '__main__':
    app.run(debug=True, port=5000)
