from extraer_data import CalendarioLiga
from estadisticas import EstadisticasLiga
from estadisticas_equipo import EstadisticasEquipo
from pronostico import Pronostico
from backtesting import Backtesting
from tabla_posiciones import TablaPosiciones

def print_header(title):
    print(f"\n{'═'*65}")
    print(f"  {title}")
    print(f"{'═'*65}")

def print_section(title):
    print(f"\n  ┌{'─'*50}┐")
    print(f"  │ {title.center(48)} │")
    print(f"  └{'─'*50}┘")

def print_stat(label, value, suffix=""):
    print(f"  │ {label:<35} │ {value:>12}{suffix} │")

def print_table_start():
    print(f"  ┌{'─'*37}┬{'─'*15}┐")

def print_table_end():
    print(f"  └{'─'*37}┴{'─'*15}┘")

if __name__ == "__main__":
    estadisticas = EstadisticasLiga()
    
    print_header("📊 ESTADÍSTICAS GENERALES DE LA LIGA")
    
    # Promedios
    print_section("Promedios de Goles")
    print_table_start()
    promedio = estadisticas.promedio_goles()
    print_stat("Por partido", f"{promedio:.2f}", " goles")
    promedio_local_favor, promedio_local_contra = estadisticas.promedio_goles_local()
    print_stat("Local a favor", f"{promedio_local_favor:.2f}", " goles")
    print_stat("Local en contra", f"{promedio_local_contra:.2f}", " goles")
    promedio_visita_favor, promedio_visita_contra = estadisticas.promedio_goles_visita()
    print_stat("Visita a favor", f"{promedio_visita_favor:.2f}", " goles")
    print_stat("Visita en contra", f"{promedio_visita_contra:.2f}", " goles")
    print_table_end()
    
    # Resultados
    print_section("Resultados 1X2")
    print_table_start()
    resultados = estadisticas.porcentaje_resultados()
    print_stat("Victoria Local (1)", f"{resultados['victoria']*100:.2f}", "%")
    print_stat("Empate (X)", f"{resultados['empate']*100:.2f}", "%")
    print_stat("Victoria Visitante (2)", f"{resultados['derrota']*100:.2f}", "%")
    print_table_end()
    
    # Estado de la liga
    print_section("Estado de la Liga")
    print_table_start()
    total_partidos = estadisticas.total_partidos_liga()
    print_stat("Total partidos", f"{total_partidos}", " ")
    porcentaje_acabados, partidos_acabados, total_partidos = estadisticas.porcentaje_partidos_disputados_acabados()
    print_stat(f"Disputados ({partidos_acabados})", f"{porcentaje_acabados*100:.2f}", "%")
    partidos_por_jugar = estadisticas.partidos_por_jugar()
    porcentaje_por_jugar = (partidos_por_jugar / total_partidos * 100) if total_partidos > 0 else 0.0
    print_stat(f"Por jugar ({partidos_por_jugar})", f"{porcentaje_por_jugar:.2f}", "%")
    print_table_end()

    # =========== TABLA DE POSICIONES ===========
    tabla = TablaPosiciones()
    tabla.imprimir_tabla()

    # =========== PRONÓSTICO CON MÉTODO DE POISSON ===========
    equipo_local = "FC Barcelona"
    equipo_visita = "Valencia CF"
    
    pronostico = Pronostico(equipo_local, equipo_visita)
    pronostico.generar_reporte_completo()
    
    # =========== BACKTESTING ===========
    print_header("🔄 VALIDACIÓN DEL MODELO - BACKTESTING")
    backtesting = Backtesting()
    backtesting.generar_reporte()
