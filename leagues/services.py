"""
Servicio que integra los módulos existentes del usuario
con el sistema Django
"""
import sys
import os

# Añadir el directorio raíz al path para importar los módulos existentes
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from extraer_data import CalendarioLiga
from estadisticas import EstadisticasLiga
from estadisticas_equipo import EstadisticasEquipo
from pronostico import Pronostico
from backtesting import Backtesting
from tabla_posiciones import TablaPosiciones
import math


class DataService:
    """Servicio que utiliza los módulos existentes del usuario"""
    
    @staticmethod
    def extract_matches(url):
        """Extrae los partidos usando CalendarioLiga existente"""
        calendario = CalendarioLiga(url)
        df = calendario.extraer_calendario()
        
        if df.is_empty():
            return []
        
        matches = []
        for i in range(df.height):
            row = df.row(i, named=True)
            matches.append({
                'matchday': row.get('Jornada'),
                'date': row.get('Fecha'),
                'time': row.get('Hora', ''),
                'home_team': row.get('Local', ''),
                'away_team': row.get('Visita', ''),
                'home_goals': row.get('GA'),
                'away_goals': row.get('GV'),
            })
        
        return matches
    
    @staticmethod
    def get_estadisticas_liga(url):
        """Obtiene estadísticas de la liga usando EstadisticasLiga"""
        estadisticas = EstadisticasLiga(url)
        return {
            'promedio_goles': estadisticas.promedio_goles(),
            'promedio_goles_local': estadisticas.promedio_goles_local(),
            'promedio_goles_visita': estadisticas.promedio_goles_visita(),
            'porcentaje_resultados': estadisticas.porcentaje_resultados(),
            'total_partidos': estadisticas.total_partidos_liga(),
        }
    
    @staticmethod
    def get_estadisticas_equipo(equipo_nombre, url):
        """Obtiene estadísticas de un equipo usando EstadisticasEquipo"""
        try:
            equipo = EstadisticasEquipo(equipo_nombre, url)
            return {
                'promedio_goles_favor_local': equipo.promedio_goles_favor_local(),
                'promedio_goles_favor_visita': equipo.promedio_goles_favor_visita(),
                'promedio_goles_contra_local': equipo.promedio_goles_contra_local(),
                'promedio_goles_contra_visita': equipo.promedio_goles_contra_visita(),
                'fuerza_ataque_local': equipo.fuerza_ataque_local(),
                'fuerza_defensa_local': equipo.fuerza_defensa_local(),
                'fuerza_ataque_visita': equipo.fuerza_ataque_visita(),
                'fuerza_defensa_visita': equipo.fuerza_defensa_visita(),
                'porcentaje_victorias': equipo.porcentaje_victorias(),
                'porcentaje_btts': equipo.porcentaje_btts(),
            }
        except:
            return None
    
    @staticmethod
    def get_pronostico(local, visitante, url=None):
        """Obtiene el pronóstico usando la clase Pronostico existente"""
        try:
            pronostico = Pronostico(local, visitante, url)
            
            # Las funciones devuelven tuplas, no diccionarios
            prob_1, prob_x, prob_2 = pronostico.calcular_probabilidades_1x2()
            
            # Over/Under devuelven (over, under)
            over_05, under_05 = pronostico.calcular_over_under(0.5)
            over_15, under_15 = pronostico.calcular_over_under(1.5)
            over_25, under_25 = pronostico.calcular_over_under(2.5)
            over_35, under_35 = pronostico.calcular_over_under(3.5)
            
            # BTTS devuelve (btts_si, btts_no)
            btts_si, btts_no = pronostico.calcular_btts()
            
            # Doble oportunidad devuelve (1x, x2, 12)
            prob_1x, prob_x2, prob_12 = pronostico.calcular_doble_oportunidad()
            
            # Resultado exacto devuelve lista de tuplas ((goles_local, goles_visita), prob)
            resultado_exacto = pronostico.calcular_resultado_exacto(10)
            
            # Convertir probabilidades de % a decimal (0-1)
            return {
                'lambda_local': pronostico.lambda_local,
                'lambda_visita': pronostico.lambda_visita,
                'prob_1': prob_1 / 100,
                'prob_x': prob_x / 100,
                'prob_2': prob_2 / 100,
                'prob_over_05': over_05 / 100,
                'prob_over_15': over_15 / 100,
                'prob_over_25': over_25 / 100,
                'prob_over_35': over_35 / 100,
                'prob_btts_yes': btts_si / 100,
                'prob_btts_no': btts_no / 100,
                'prob_1x': prob_1x / 100,
                'prob_x2': prob_x2 / 100,
                'prob_12': prob_12 / 100,
                'resultados_exactos': resultado_exacto,
            }
        except Exception as e:
            print(f"Error en pronóstico: {e}")
            return None
    
    @staticmethod
    def get_tabla_posiciones(url):
        """Obtiene la tabla de posiciones usando TablaPosiciones"""
        try:
            tabla = TablaPosiciones(url)
            return tabla.calcular_tabla()
        except:
            return []
    
    @staticmethod
    def run_backtesting(url):
        """Ejecuta backtesting usando la clase Backtesting existente"""
        try:
            bt = Backtesting(url)
            resultados = bt.ejecutar_backtesting()
            
            total_predicciones = sum(d["total"] for d in resultados.values())
            total_aciertos = sum(d["aciertos"] for d in resultados.values())
            precision_global = (total_aciertos / total_predicciones * 100) if total_predicciones > 0 else 0
            
            def get_precision(key):
                if resultados[key]["total"] > 0:
                    return (resultados[key]["aciertos"] / resultados[key]["total"]) * 100
                return 0
            
            return {
                'accuracy_1x2': get_precision('1x2'),
                'accuracy_over_05': get_precision('over_05'),
                'accuracy_over_15': get_precision('over_15'),
                'accuracy_over_25': get_precision('over_25'),
                'accuracy_under_25': get_precision('under_25'),
                'accuracy_under_35': get_precision('under_35'),
                'accuracy_btts_yes': get_precision('btts_si'),
                'accuracy_btts_no': get_precision('btts_no'),
                'accuracy_1x': get_precision('doble_1x'),
                'accuracy_x2': get_precision('doble_x2'),
                'accuracy_12': get_precision('doble_12'),
                'total_predictions': total_predicciones,
                'total_correct': total_aciertos,
                'global_accuracy': precision_global,
            }
        except Exception as e:
            print(f"Error en backtesting: {e}")
            return None
    
    @staticmethod
    def poisson_prob(lmbda, k):
        """Calcula probabilidad de Poisson (respaldo)"""
        if lmbda <= 0:
            return 1.0 if k == 0 else 0.0
        return (math.pow(lmbda, k) * math.exp(-lmbda)) / math.factorial(k)
    
    @staticmethod
    def calculate_predictions(home_lambda, away_lambda, max_goals=8):
        """Calcula predicciones usando Poisson (respaldo cuando Pronostico no está disponible)"""
        prob_1, prob_x, prob_2 = 0, 0, 0
        prob_over05, prob_over15, prob_over25, prob_over35 = 0, 0, 0, 0
        prob_btts_yes, prob_btts_no = 0, 0
        
        score_probs = {}
        
        for i in range(max_goals):
            for j in range(max_goals):
                prob = DataService.poisson_prob(home_lambda, i) * DataService.poisson_prob(away_lambda, j)
                score_probs[(i, j)] = prob
                total = i + j
                
                if i > j: prob_1 += prob
                elif i == j: prob_x += prob
                else: prob_2 += prob
                
                if total > 0.5: prob_over05 += prob
                if total > 1.5: prob_over15 += prob
                if total > 2.5: prob_over25 += prob
                if total > 3.5: prob_over35 += prob
                
                if i > 0 and j > 0: prob_btts_yes += prob
                else: prob_btts_no += prob
        
        sorted_scores = sorted(score_probs.items(), key=lambda x: x[1], reverse=True)
        most_likely = sorted_scores[0] if sorted_scores else ((0, 0), 0)
        
        return {
            'prob_home': prob_1,
            'prob_draw': prob_x,
            'prob_away': prob_2,
            'prob_over_05': prob_over05,
            'prob_over_15': prob_over15,
            'prob_over_25': prob_over25,
            'prob_over_35': prob_over35,
            'prob_btts_yes': prob_btts_yes,
            'prob_btts_no': prob_btts_no,
            'prob_1x': prob_1 + prob_x,
            'prob_x2': prob_x + prob_2,
            'prob_12': prob_1 + prob_2,
            'most_likely_score': f"{most_likely[0][0]}-{most_likely[0][1]}",
            'most_likely_score_prob': most_likely[1],
        }
    
    @staticmethod
    def get_recommended_bet(predictions):
        """Determina la apuesta recomendada"""
        recommendations = []
        
        prob_home = predictions.get('prob_home', predictions.get('prob_1', 0))
        prob_away = predictions.get('prob_away', predictions.get('prob_2', 0))
        prob_1x = predictions.get('prob_1x', 0)
        prob_x2 = predictions.get('prob_x2', 0)
        prob_over25 = predictions.get('prob_over_25', 0)
        prob_btts_yes = predictions.get('prob_btts_yes', 0)
        prob_btts_no = predictions.get('prob_btts_no', 0)
        
        if prob_home > 0.6:
            recommendations.append(f"1 ({prob_home*100:.0f}%)")
        elif prob_away > 0.6:
            recommendations.append(f"2 ({prob_away*100:.0f}%)")
        elif prob_1x > 0.75:
            recommendations.append(f"1X ({prob_1x*100:.0f}%)")
        elif prob_x2 > 0.75:
            recommendations.append(f"X2 ({prob_x2*100:.0f}%)")
        
        if prob_over25 > 0.65:
            recommendations.append(f"Over 2.5 ({prob_over25*100:.0f}%)")
        elif prob_over25 < 0.35:
            recommendations.append(f"Under 2.5 ({(1-prob_over25)*100:.0f}%)")
        
        if prob_btts_yes > 0.6:
            recommendations.append(f"BTTS Sí ({prob_btts_yes*100:.0f}%)")
        elif prob_btts_no > 0.65:
            recommendations.append(f"BTTS No ({prob_btts_no*100:.0f}%)")
        
        return " | ".join(recommendations) if recommendations else "Sin recomendación clara"
