# ⚽ BetPro 2025 - Sistema de Pronósticos Deportivos

Sistema de predicción de resultados de fútbol basado en el método de **Poisson** con interfaz web Django.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Django](https://img.shields.io/badge/Django-5.2-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 🎯 Características

- 📊 **Predicciones Poisson**: Cálculo de probabilidades usando distribución de Poisson
- 🏆 **Multi-Liga**: Soporte para múltiples ligas de fútbol
- 📈 **Backtesting**: Validación del modelo con datos históricos (78.85% precisión global)
- 🎲 **Mercados de apuestas**: 1X2, Over/Under, BTTS, Doble Oportunidad
- 📋 **Tabla de posiciones**: Clasificación con KPI por equipo
- 🌐 **Interfaz Web**: Dashboard moderno estilo casa de apuestas

## 🚀 Instalación

```bash
# Clonar el repositorio
git clone https://github.com/TU_USUARIO/pronosticos_2025.git
cd pronosticos_2025

# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Instalar dependencias
pip install -r requirements.txt

# Aplicar migraciones
python manage.py migrate

# Crear superusuario
python manage.py createsuperuser

# Ejecutar servidor
python manage.py runserver
```

## 📂 Estructura del Proyecto

```
pronosticos_2025/
├── 📁 Módulos de Análisis
│   ├── extraer_data.py      # Extracción de datos web
│   ├── estadisticas.py      # Estadísticas de liga
│   ├── estadisticas_equipo.py # Estadísticas por equipo
│   ├── pronostico.py        # Predicciones Poisson
│   ├── backtesting.py       # Validación del modelo
│   └── tabla_posiciones.py  # Tabla de clasificación
│
├── 📁 Django
│   ├── betting_system/      # Configuración Django
│   ├── leagues/             # App principal
│   │   ├── models.py       # Modelos (Liga, Equipo, Partido, Predicción)
│   │   ├── views.py        # Vistas
│   │   ├── services.py     # Integración con módulos de análisis
│   │   └── admin.py        # Panel de administración
│   └── templates/           # Templates HTML
│
├── main.py                  # Ejecución en consola
└── manage.py                # Django CLI
```

## 🔧 Módulos

### `pronostico.py`
Genera predicciones usando el método de Poisson:
- Goles esperados (λ) para cada equipo
- Probabilidades 1X2
- Over/Under (0.5 a 5.5)
- BTTS (Ambos marcan)
- Doble Oportunidad
- Resultado exacto más probable

### `backtesting.py`
Valida la precisión del modelo comparando predicciones con resultados reales:
- Precisión por mercado
- Precisión global
- Clasificación: EXCELENTE (>75%), BUENO (60-75%), ACEPTABLE (50-60%)

### `estadisticas_equipo.py`
Calcula fuerzas de ataque y defensa por equipo:
- Fuerza de ataque local/visitante
- Fuerza de defensa local/visitante
- Goles esperados

## 📊 Ligas Soportadas

- 🇪🇸 La Liga (España)
- 🇬🇧 Premier League (Inglaterra)
- 🇮🇹 Serie A (Italia)
- 🇩🇪 Bundesliga (Alemania)
- 🇫🇷 Ligue 1 (Francia)
- Y más...

## 🖥️ Uso

### Interfaz Web (Django)
1. Accede a `http://127.0.0.1:8000`
2. Selecciona una liga
3. Haz clic en "Actualizar Datos"
4. Ve las predicciones generadas

### Línea de Comandos
```bash
python main.py
```

## 📝 API Endpoints

- `GET /api/leagues/` - Lista de ligas
- `GET /api/predictions/` - Predicciones activas
- `GET /api/predictions/<league_id>/` - Predicciones por liga

## 🤝 Contribución

1. Fork el proyecto
2. Crea tu rama (`git checkout -b feature/nueva-caracteristica`)
3. Commit cambios (`git commit -m 'Añadir nueva característica'`)
4. Push a la rama (`git push origin feature/nueva-caracteristica`)
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT.

## ✨ Autor

Desarrollado con ❤️ para el análisis de pronósticos deportivos.

---
⚠️ **Disclaimer**: Este sistema es solo para fines educativos y de entretenimiento. Las apuestas deportivas conllevan riesgos.
