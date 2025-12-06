from estadisticas_equipo import EstadisticasEquipo
from estadisticas import EstadisticasLiga
import math

class Pronostico:
    def __init__(self, equipo_local_nombre, equipo_visita_nombre, url=None):
        self.equipo_local_nombre = equipo_local_nombre
        self.equipo_visita_nombre = equipo_visita_nombre
        self.local = EstadisticasEquipo(equipo_local_nombre, url)
        self.visita = EstadisticasEquipo(equipo_visita_nombre, url)
        self.liga = EstadisticasLiga(url)
        
        # Calcular goles esperados (lambda para Poisson)
        self.lambda_local = self.local.goles_esperados_local(self.visita.fuerza_defensa_visita())
        self.lambda_visita = self.visita.goles_esperados_visita(self.local.fuerza_defensa_local())
    
    def poisson_prob(self, lmbda, k):
        """Calcula la probabilidad de Poisson P(X = k) dado lambda"""
        if lmbda <= 0:
            return 1.0 if k == 0 else 0.0
        return (math.pow(lmbda, k) * math.exp(-lmbda)) / math.factorial(k)
    
    def calcular_matriz_resultados(self, max_goles=7):
        """Calcula la matriz de probabilidades de todos los resultados posibles"""
        matriz = {}
        for i in range(max_goles + 1):
            for j in range(max_goles + 1):
                prob_local = self.poisson_prob(self.lambda_local, i)
                prob_visita = self.poisson_prob(self.lambda_visita, j)
                matriz[(i, j)] = prob_local * prob_visita
        return matriz
    
    def calcular_probabilidades_1x2(self):
        """Calcula probabilidades de Victoria Local, Empate, Victoria Visitante"""
        matriz = self.calcular_matriz_resultados()
        prob_1 = 0  # Victoria local
        prob_x = 0  # Empate
        prob_2 = 0  # Victoria visitante
        
        for (goles_local, goles_visita), prob in matriz.items():
            if goles_local > goles_visita:
                prob_1 += prob
            elif goles_local == goles_visita:
                prob_x += prob
            else:
                prob_2 += prob
        
        return prob_1 * 100, prob_x * 100, prob_2 * 100
    
    def calcular_over_under(self, limite):
        """Calcula probabilidades de Over/Under para un límite dado"""
        matriz = self.calcular_matriz_resultados()
        prob_over = 0
        prob_under = 0
        
        for (goles_local, goles_visita), prob in matriz.items():
            total_goles = goles_local + goles_visita
            if total_goles > limite:
                prob_over += prob
            else:
                prob_under += prob
        
        return prob_over * 100, prob_under * 100
    
    def calcular_btts(self):
        """Calcula probabilidad de que ambos equipos marquen (BTTS)"""
        matriz = self.calcular_matriz_resultados()
        prob_btts_si = 0
        prob_btts_no = 0
        
        for (goles_local, goles_visita), prob in matriz.items():
            if goles_local > 0 and goles_visita > 0:
                prob_btts_si += prob
            else:
                prob_btts_no += prob
        
        return prob_btts_si * 100, prob_btts_no * 100
    
    def calcular_resultado_exacto(self, top_n=10):
        """Obtiene los N resultados más probables"""
        matriz = self.calcular_matriz_resultados()
        resultados_ordenados = sorted(matriz.items(), key=lambda x: x[1], reverse=True)
        return resultados_ordenados[:top_n]
    
    def calcular_doble_oportunidad(self):
        """Calcula probabilidades de doble oportunidad (1X, X2, 12)"""
        prob_1, prob_x, prob_2 = self.calcular_probabilidades_1x2()
        prob_1x = prob_1 + prob_x
        prob_x2 = prob_x + prob_2
        prob_12 = prob_1 + prob_2
        return prob_1x, prob_x2, prob_12
    
    def print_header(self, title):
        print(f"\n{'═'*65}")
        print(f"  {title}")
        print(f"{'═'*65}")
    
    def print_section(self, title):
        print(f"\n  ┌{'─'*50}┐")
        print(f"  │ {title.center(48)} │")
        print(f"  └{'─'*50}┘")
    
    def print_stat(self, label, value, suffix=""):
        print(f"  │ {label:<35} │ {value:>12}{suffix} │")
    
    def print_table_start(self):
        print(f"  ┌{'─'*37}┬{'─'*15}┐")
    
    def print_table_end(self):
        print(f"  └{'─'*37}┴{'─'*15}┘")
    
    def print_separator(self):
        print(f"  ├{'─'*37}┼{'─'*15}┤")
    
    def estadisticas_equipo_local(self):
        """Muestra todas las estadísticas del equipo local"""
        self.print_section(f"🏠 {self.equipo_local_nombre} (LOCAL)")
        self.print_table_start()
        self.print_stat("Promedio goles a favor", f"{self.local.promedio_goles_favor_local():.2f}", " goles")
        self.print_stat("Promedio goles en contra", f"{self.local.promedio_goles_encontra_local():.2f}", " goles")
        self.print_separator()
        self.print_stat("⚔️  Fuerza de Ataque", f"{self.local.fuerza_ataque_local():.2f}", "")
        self.print_stat("🛡️  Fuerza de Defensa", f"{self.local.fuerza_defensa_local():.2f}", "")
        self.print_separator()
        self.print_stat("✅ Victorias", f"{self.local.porcentaje_ganados_local():.1f}", "%")
        self.print_stat("🤝 Empates", f"{self.local.porcentaje_empatados_local():.1f}", "%")
        self.print_stat("❌ Derrotas", f"{self.local.porcentaje_perdidos_local():.1f}", "%")
        self.print_separator()
        self.print_stat("⚽ Ambos marcan (BTTS)", f"{self.local.ambos_marcan_local():.1f}", "%")
        self.print_table_end()
    
    def estadisticas_equipo_visita(self):
        """Muestra todas las estadísticas del equipo visitante"""
        self.print_section(f"✈️  {self.equipo_visita_nombre} (VISITANTE)")
        self.print_table_start()
        self.print_stat("Promedio goles a favor", f"{self.visita.promedio_goles_favor_visita():.2f}", " goles")
        self.print_stat("Promedio goles en contra", f"{self.visita.promedio_goles_encontra_visita():.2f}", " goles")
        self.print_separator()
        self.print_stat("⚔️  Fuerza de Ataque", f"{self.visita.fuerza_ataque_visita():.2f}", "")
        self.print_stat("🛡️  Fuerza de Defensa", f"{self.visita.fuerza_defensa_visita():.2f}", "")
        self.print_separator()
        self.print_stat("✅ Victorias", f"{self.visita.porcentaje_ganados_visita():.1f}", "%")
        self.print_stat("🤝 Empates", f"{self.visita.porcentaje_empatados_visita():.1f}", "%")
        self.print_stat("❌ Derrotas", f"{self.visita.porcentaje_perdidos_visita():.1f}", "%")
        self.print_separator()
        self.print_stat("⚽ Ambos marcan (BTTS)", f"{self.visita.ambos_marcan_visita():.1f}", "%")
        self.print_table_end()
    
    def mostrar_goles_esperados(self):
        """Muestra los goles esperados (lambda de Poisson)"""
        self.print_section("📊 GOLES ESPERADOS (λ Poisson)")
        self.print_table_start()
        self.print_stat(f"λ {self.equipo_local_nombre}", f"{self.lambda_local:.2f}", " goles")
        self.print_stat(f"λ {self.equipo_visita_nombre}", f"{self.lambda_visita:.2f}", " goles")
        self.print_stat("Total esperado", f"{self.lambda_local + self.lambda_visita:.2f}", " goles")
        self.print_table_end()
    
    def mostrar_probabilidades_poisson(self):
        """Muestra todas las probabilidades calculadas con Poisson"""
        # Probabilidades 1X2
        prob_1, prob_x, prob_2 = self.calcular_probabilidades_1x2()
        self.print_section("📈 PROBABILIDADES 1X2 (Poisson)")
        self.print_table_start()
        self.print_stat(f"1 - Victoria {self.equipo_local_nombre}", f"{prob_1:.2f}", "%")
        self.print_stat("X - Empate", f"{prob_x:.2f}", "%")
        self.print_stat(f"2 - Victoria {self.equipo_visita_nombre}", f"{prob_2:.2f}", "%")
        self.print_table_end()
        
        # Cuotas justas
        self.print_section("💵 CUOTAS JUSTAS (Sin margen)")
        self.print_table_start()
        cuota_1 = 100 / prob_1 if prob_1 > 0 else 0
        cuota_x = 100 / prob_x if prob_x > 0 else 0
        cuota_2 = 100 / prob_2 if prob_2 > 0 else 0
        self.print_stat(f"Cuota 1 ({self.equipo_local_nombre})", f"{cuota_1:.2f}", "")
        self.print_stat("Cuota X (Empate)", f"{cuota_x:.2f}", "")
        self.print_stat(f"Cuota 2 ({self.equipo_visita_nombre})", f"{cuota_2:.2f}", "")
        self.print_table_end()
        
        # Doble Oportunidad
        prob_1x, prob_x2, prob_12 = self.calcular_doble_oportunidad()
        self.print_section("🎯 DOBLE OPORTUNIDAD (Poisson)")
        self.print_table_start()
        self.print_stat("1X (Local no pierde)", f"{prob_1x:.2f}", "%")
        self.print_stat("X2 (Visita no pierde)", f"{prob_x2:.2f}", "%")
        self.print_stat("12 (No hay empate)", f"{prob_12:.2f}", "%")
        self.print_table_end()
        
        # Over/Under
        self.print_section("⬆️ OVER/UNDER (Poisson)")
        self.print_table_start()
        for limite in [0.5, 1.5, 2.5, 3.5, 4.5, 5.5]:
            prob_over, prob_under = self.calcular_over_under(limite)
            self.print_stat(f"Over {limite}", f"{prob_over:.2f}", "%")
        self.print_separator()
        for limite in [0.5, 1.5, 2.5, 3.5, 4.5, 5.5]:
            prob_over, prob_under = self.calcular_over_under(limite)
            self.print_stat(f"Under {limite}", f"{prob_under:.2f}", "%")
        self.print_table_end()
        
        # BTTS
        prob_btts_si, prob_btts_no = self.calcular_btts()
        self.print_section("⚽ AMBOS MARCAN - BTTS (Poisson)")
        self.print_table_start()
        self.print_stat("Sí - Ambos marcan", f"{prob_btts_si:.2f}", "%")
        self.print_stat("No - Clean sheet", f"{prob_btts_no:.2f}", "%")
        self.print_table_end()
    
    def mostrar_resultados_exactos(self):
        """Muestra los resultados exactos más probables"""
        resultados = self.calcular_resultado_exacto(10)
        self.print_section("🎯 RESULTADOS EXACTOS MÁS PROBABLES")
        self.print_table_start()
        for (goles_local, goles_visita), prob in resultados:
            resultado = f"{goles_local} - {goles_visita}"
            self.print_stat(f"Resultado {resultado}", f"{prob*100:.2f}", "%")
        self.print_table_end()
    
    def recomendaciones_apuestas(self):
        """Genera recomendaciones de apuestas basadas en Poisson"""
        prob_1, prob_x, prob_2 = self.calcular_probabilidades_1x2()
        prob_over25, prob_under25 = self.calcular_over_under(2.5)
        prob_btts_si, prob_btts_no = self.calcular_btts()
        
        self.print_section("💰 RECOMENDACIONES DE APUESTAS")
        self.print_table_start()
        
        # 1X2
        if prob_1 > prob_x and prob_1 > prob_2:
            self.print_stat("1X2 Recomendado", f"1 ({prob_1:.1f}%)", "")
        elif prob_x > prob_1 and prob_x > prob_2:
            self.print_stat("1X2 Recomendado", f"X ({prob_x:.1f}%)", "")
        else:
            self.print_stat("1X2 Recomendado", f"2 ({prob_2:.1f}%)", "")
        
        self.print_separator()
        
        # Over/Under
        if prob_over25 > 60:
            self.print_stat("Over 2.5", f"✅ RECOMENDADO ({prob_over25:.1f}%)", "")
        elif prob_under25 > 60:
            self.print_stat("Under 2.5", f"✅ RECOMENDADO ({prob_under25:.1f}%)", "")
        else:
            self.print_stat("Over/Under 2.5", f"Sin recomendación clara", "")
        
        self.print_separator()
        
        # BTTS
        if prob_btts_si > 55:
            self.print_stat("BTTS", f"SÍ ✅ ({prob_btts_si:.1f}%)", "")
        elif prob_btts_no > 55:
            self.print_stat("BTTS", f"NO ✅ ({prob_btts_no:.1f}%)", "")
        else:
            self.print_stat("BTTS", f"Sin recomendación clara", "")
        
        self.print_separator()
        
        # Resultado más probable
        resultados = self.calcular_resultado_exacto(1)
        if resultados:
            (goles_local, goles_visita), prob = resultados[0]
            self.print_stat("Resultado más probable", f"{goles_local}-{goles_visita} ({prob*100:.1f}%)", "")
        
        self.print_table_end()
    
    def generar_reporte_completo(self):
        """Genera el reporte completo del pronóstico usando Poisson"""
        self.print_header(f"⚽ PRONÓSTICO POISSON: {self.equipo_local_nombre} vs {self.equipo_visita_nombre}")
        
        # Estadísticas de ambos equipos
        self.estadisticas_equipo_local()
        self.estadisticas_equipo_visita()
        
        # Goles esperados
        self.mostrar_goles_esperados()
        
        # Probabilidades Poisson
        self.mostrar_probabilidades_poisson()
        
        # Resultados exactos
        self.mostrar_resultados_exactos()
        
        # Recomendaciones
        self.recomendaciones_apuestas()
        
        print(f"\n{'═'*65}")
        print("  💡 Sistema de Pronósticos 2025 - Método de Poisson")
        print(f"{'═'*65}\n")


if __name__ == "__main__":
    # Ejemplo: FC Barcelona vs Valencia CF
    pronostico = Pronostico("FC Barcelona", "Valencia CF")
    pronostico.generar_reporte_completo()
