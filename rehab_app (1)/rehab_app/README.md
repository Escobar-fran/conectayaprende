# RehabPro — Sistema de Rehabilitación del Alcoholismo
## Stack: Flask + MongoDB + HTML/CSS Neon Dark

---

## Estructura del Proyecto

```
rehab_app/
├── app.py                          # Aplicación Flask principal
├── requirements.txt                # Dependencias Python
├── static/
│   └── css/
│       └── style.css               # Tema neón (amarillo/azul/rojo/verde)
└── templates/
    ├── base.html                   # Plantilla base
    ├── index.html                  # Landing page
    ├── login.html                  # Inicio de sesión
    ├── registro.html               # Registro de usuario
    ├── admin_dashboard.html        # Panel administrador
    ├── especialista_dashboard.html # Panel especialista
    ├── paciente_dashboard.html     # Panel paciente (con Chart.js)
    ├── modulo.html                 # Detalle de módulo
    ├── evaluacion.html             # Formulario de evaluación
    ├── resultado_evaluacion.html   # Resultado con círculo animado
    ├── reportes.html               # Reportes admin
    └── ver_paciente.html           # Historial paciente (especialista)
```

---

## Instalación

### 1. Instalar MongoDB
Descargar desde: https://www.mongodb.com/try/download/community
Iniciar el servicio: `mongod` o `brew services start mongodb-community`

### 2. Instalar dependencias Python
```bash
pip install -r requirements.txt
```

### 3. Ejecutar la aplicación
```bash
python app.py
```
Abrir en el navegador: `http://localhost:5000`

---

## Usuarios del Sistema

| Rol           | Acceso                                         |
|---------------|------------------------------------------------|
| Administrador | Dashboard completo, gestión de usuarios, reportes |
| Especialista  | Seguimiento de pacientes, historial de evaluaciones |
| Paciente      | Módulos educativos, evaluaciones, progreso personal |

---

## Base de Datos MongoDB

Base de datos: `rehab_alcoholismo`

| Colección     | Descripción                         |
|---------------|-------------------------------------|
| `usuarios`    | Todos los usuarios del sistema      |
| `modulos`     | Contenido de los 4 módulos          |
| `evaluaciones`| Resultados de evaluaciones          |
| `progreso`    | Registro de avances diarios         |

---

## Módulos del Curso

1. **Módulo 1** — Conociendo el Alcoholismo (amarillo)
2. **Módulo 2** — Prevención y Control (azul)
3. **Módulo 3** — Evaluación y Seguimiento (verde)
4. **Módulo 4** — Motivación y Reintegración Familiar (rojo)

---

## Paleta de Colores

| Color   | Hex       | Uso                    |
|---------|-----------|------------------------|
| Fondo   | `#000000` | Fondo principal        |
| Amarillo| `#FFE600` | Módulo 1, Admin, logo  |
| Azul    | `#00CFFF` | Módulo 2, Especialista |
| Verde   | `#00FF87` | Módulo 3, Paciente     |
| Rojo    | `#FF2D55` | Módulo 4, Riesgo alto  |
