from extraer_data import CalendarioLiga
import polars as pl
import math

class Backtesting:
    def __init__(self, url=None):
        self.calendario = CalendarioLiga(url) if url else CalendarioLiga()
        self.df = self.calendario.extraer_calendario()
        self.resultados = {
            "1x2": {"aciertos": 0, "total": 0},
            "over_05": {"aciertos": 0, "total": 0},
            "over_15": {"aciertos": 0, "total": 0},
            "over_25": {"aciertos": 0, "total": 0},
            "under_25": {"aciertos": 0, "total": 0},
            "under_35": {"aciertos": 0, "total": 0},
            "under_45": {"aciertos": 0, "total": 0},
            "under_55": {"aciertos": 0, "total": 0},
            "btts_si": {"aciertos": 0, "total": 0},
            "btts_no": {"aciertos": 0, "total": 0},
            "doble_1x": {"aciertos": 0, "total": 0},
            "doble_x2": {"aciertos": 0, "total": 0},
            "doble_12": {"aciertos": 0, "total": 0},
        }
        self._cache_estadisticas = {}
    
    def poisson_prob(self, lmbda, k):
        """Calcula la probabilidad de Poisson"""
        if lmbda <= 0:
            return 1.0 if k == 0 else 0.0
        return (math.pow(lmbda, k) * math.exp(-lmbda)) / math.factorial(k)
    
    def _promedio_goles_liga_local(self):
        """Promedio de goles del local en la liga"""
        goles = self.df.select(["GA"]).drop_nulls()
        if goles.is_empty():
            return 1.0
        return goles["GA"].mean()
    
    def _promedio_goles_liga_visita(self):
        """Promedio de goles del visitante en la liga"""
        goles = self.df.select(["GV"]).drop_nulls()
        if goles.is_empty():
            return 1.0
        return goles["GV"].mean()
    
    def obtener_estadisticas_equipo(self, equipo, como_local=True):
        """Obtiene estadísticas de un equipo (con cache)"""
        cache_key = f"{equipo}_{como_local}"
        if cache_key in self._cache_estadisticas:
            return self._cache_estadisticas[cache_key]
        
        if como_local:
            partidos = self.df.filter(pl.col("Local") == equipo).drop_nulls(subset=["GA", "GV"])
        else:
            partidos = self.df.filter(pl.col("Visita") == equipo).drop_nulls(subset=["GA", "GV"])
        
        if partidos.is_empty():
            stats = {"goles_favor": 1.0, "goles_contra": 1.0, "fuerza_ataque": 1.0, "fuerza_defensa": 1.0}
        else:
            if como_local:
                goles_favor = partidos["GA"].mean()
                goles_contra = partidos["GV"].mean()
                fuerza_ataque = goles_favor / self._promedio_goles_liga_local() if self._promedio_goles_liga_local() > 0 else 1.0
                fuerza_defensa = goles_contra / self._promedio_goles_liga_visita() if self._promedio_goles_liga_visita() > 0 else 1.0
            else:
                goles_favor = partidos["GV"].mean()
                goles_contra = partidos["GA"].mean()
                fuerza_ataque = goles_favor / self._promedio_goles_liga_visita() if self._promedio_goles_liga_visita() > 0 else 1.0
                fuerza_defensa = goles_contra / self._promedio_goles_liga_local() if self._promedio_goles_liga_local() > 0 else 1.0
            
            stats = {
                "goles_favor": goles_favor,
                "goles_contra": goles_contra,
                "fuerza_ataque": fuerza_ataque,
                "fuerza_defensa": fuerza_defensa
            }
        
        self._cache_estadisticas[cache_key] = stats
        return stats
    
    def calcular_goles_esperados(self, equipo_local, equipo_visita):
        """Calcula los goles esperados para un partido"""
        stats_local = self.obtener_estadisticas_equipo(equipo_local, como_local=True)
        stats_visita = self.obtener_estadisticas_equipo(equipo_visita, como_local=False)
        
        lambda_local = stats_local["fuerza_ataque"] * stats_visita["fuerza_defensa"] * self._promedio_goles_liga_local()
        lambda_visita = stats_visita["fuerza_ataque"] * stats_local["fuerza_defensa"] * self._promedio_goles_liga_visita()
        
        return lambda_local, lambda_visita
    
    def calcular_probabilidades(self, lambda_local, lambda_visita):
        """Calcula probabilidades usando Poisson"""
        prob_1, prob_x, prob_2 = 0, 0, 0
        prob_over05, prob_over15, prob_over25 = 0, 0, 0
        prob_under25, prob_under35, prob_under45, prob_under55 = 0, 0, 0, 0
        prob_btts_si, prob_btts_no = 0, 0
        
        for i in range(10):
            for j in range(10):
                prob = self.poisson_prob(lambda_local, i) * self.poisson_prob(lambda_visita, j)
                total = i + j
                
                # 1X2
                if i > j: prob_1 += prob
                elif i == j: prob_x += prob
                else: prob_2 += prob
                
                # Over
                if total > 0.5: prob_over05 += prob
                if total > 1.5: prob_over15 += prob
                if total > 2.5: prob_over25 += prob
                
                # Under
                if total <= 2.5: prob_under25 += prob
                if total <= 3.5: prob_under35 += prob
                if total <= 4.5: prob_under45 += prob
                if total <= 5.5: prob_under55 += prob
                
                # BTTS
                if i > 0 and j > 0: prob_btts_si += prob
                else: prob_btts_no += prob
        
        return {
            "prob_1": prob_1, "prob_x": prob_x, "prob_2": prob_2,
            "prob_over05": prob_over05, "prob_over15": prob_over15, "prob_over25": prob_over25,
            "prob_under25": prob_under25, "prob_under35": prob_under35, 
            "prob_under45": prob_under45, "prob_under55": prob_under55,
            "prob_btts_si": prob_btts_si, "prob_btts_no": prob_btts_no,
        }
    
    def ejecutar_backtesting(self):
        """Ejecuta el backtesting en todos los partidos disputados"""
        partidos = self.df.filter(
            (pl.col("GA").is_not_null()) & (pl.col("GV").is_not_null())
        )
        
        print(f"\n{'═'*65}")
        print(f"  🔄 EJECUTANDO BACKTESTING EN {partidos.height} PARTIDOS...")
        print(f"{'═'*65}")
        
        for i in range(partidos.height):
            row = partidos.row(i, named=True)
            local = str(row["Local"])
            visita = str(row["Visita"])
            goles_local = int(row["GA"])
            goles_visita = int(row["GV"])
            total_goles = goles_local + goles_visita
            
            # Calcular predicción
            lambda_local, lambda_visita = self.calcular_goles_esperados(local, visita)
            probs = self.calcular_probabilidades(lambda_local, lambda_visita)
            
            # Predicciones
            pred_1x2 = "1" if probs["prob_1"] >= probs["prob_x"] and probs["prob_1"] >= probs["prob_2"] else ("X" if probs["prob_x"] >= probs["prob_2"] else "2")
            pred_over05 = probs["prob_over05"] > 0.5
            pred_over15 = probs["prob_over15"] > 0.5
            pred_over25 = probs["prob_over25"] > 0.5
            pred_under25 = probs["prob_under25"] > 0.5
            pred_under35 = probs["prob_under35"] > 0.5
            pred_under45 = probs["prob_under45"] > 0.5
            pred_under55 = probs["prob_under55"] > 0.5
            pred_btts_si = probs["prob_btts_si"] > 0.5
            pred_btts_no = probs["prob_btts_no"] > 0.5
            pred_1x = probs["prob_1"] + probs["prob_x"] > 0.5
            pred_x2 = probs["prob_x"] + probs["prob_2"] > 0.5
            pred_12 = probs["prob_1"] + probs["prob_2"] > 0.5
            
            # Resultados reales
            real_1x2 = "1" if goles_local > goles_visita else ("X" if goles_local == goles_visita else "2")
            real_over05 = total_goles > 0.5
            real_over15 = total_goles > 1.5
            real_over25 = total_goles > 2.5
            real_under25 = total_goles <= 2.5
            real_under35 = total_goles <= 3.5
            real_under45 = total_goles <= 4.5
            real_under55 = total_goles <= 5.5
            real_btts_si = goles_local > 0 and goles_visita > 0
            real_btts_no = goles_local == 0 or goles_visita == 0
            real_1x = goles_local >= goles_visita
            real_x2 = goles_visita >= goles_local
            real_12 = goles_local != goles_visita
            
            # Contar aciertos - 1X2
            self.resultados["1x2"]["total"] += 1
            if pred_1x2 == real_1x2:
                self.resultados["1x2"]["aciertos"] += 1
            
            # Over 0.5
            if pred_over05:
                self.resultados["over_05"]["total"] += 1
                if real_over05: self.resultados["over_05"]["aciertos"] += 1
            
            # Over 1.5
            if pred_over15:
                self.resultados["over_15"]["total"] += 1
                if real_over15: self.resultados["over_15"]["aciertos"] += 1
            
            # Over 2.5
            if pred_over25:
                self.resultados["over_25"]["total"] += 1
                if real_over25: self.resultados["over_25"]["aciertos"] += 1
            
            # Under 2.5
            if pred_under25:
                self.resultados["under_25"]["total"] += 1
                if real_under25: self.resultados["under_25"]["aciertos"] += 1
            
            # Under 3.5
            if pred_under35:
                self.resultados["under_35"]["total"] += 1
                if real_under35: self.resultados["under_35"]["aciertos"] += 1
            
            # Under 4.5
            if pred_under45:
                self.resultados["under_45"]["total"] += 1
                if real_under45: self.resultados["under_45"]["aciertos"] += 1
            
            # Under 5.5
            if pred_under55:
                self.resultados["under_55"]["total"] += 1
                if real_under55: self.resultados["under_55"]["aciertos"] += 1
            
            # BTTS Sí
            if pred_btts_si:
                self.resultados["btts_si"]["total"] += 1
                if real_btts_si: self.resultados["btts_si"]["aciertos"] += 1
            
            # BTTS No
            if pred_btts_no:
                self.resultados["btts_no"]["total"] += 1
                if real_btts_no: self.resultados["btts_no"]["aciertos"] += 1
            
            # Doble 1X
            if pred_1x:
                self.resultados["doble_1x"]["total"] += 1
                if real_1x: self.resultados["doble_1x"]["aciertos"] += 1
            
            # Doble X2
            if pred_x2:
                self.resultados["doble_x2"]["total"] += 1
                if real_x2: self.resultados["doble_x2"]["aciertos"] += 1
            
            # Doble 12 (no empate)
            if pred_12:
                self.resultados["doble_12"]["total"] += 1
                if real_12: self.resultados["doble_12"]["aciertos"] += 1
            
            # Mostrar progreso
            if (i + 1) % 30 == 0:
                print(f"  Procesados {i + 1}/{partidos.height} partidos...")
        
        print(f"  ✅ Backtesting completado!\n")
        return self.resultados
    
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
    
    def generar_reporte(self):
        """Genera el reporte de backtesting"""
        self.ejecutar_backtesting()
        
        self.print_header("📊 RESULTADOS DEL BACKTESTING - MÉTODO POISSON")
        
        # 1X2
        self.print_section("Resultado 1X2")
        self.print_table_start()
        datos = self.resultados["1x2"]
        if datos["total"] > 0:
            precision = (datos["aciertos"] / datos["total"]) * 100
            self.print_stat("1X2 (Resultado)", f"{precision:.2f}%", f" ({datos['aciertos']}/{datos['total']})")
        self.print_table_end()
        
        # Over
        self.print_section("Mercado Over")
        self.print_table_start()
        for mercado in ["over_05", "over_15", "over_25"]:
            datos = self.resultados[mercado]
            if datos["total"] > 0:
                precision = (datos["aciertos"] / datos["total"]) * 100
                nombre = mercado.replace("_", " ").title().replace("Over ", "Over ")
                self.print_stat(f"{nombre}", f"{precision:.2f}%", f" ({datos['aciertos']}/{datos['total']})")
        self.print_table_end()
        
        # Under
        self.print_section("Mercado Under")
        self.print_table_start()
        for mercado in ["under_25", "under_35", "under_45", "under_55"]:
            datos = self.resultados[mercado]
            if datos["total"] > 0:
                precision = (datos["aciertos"] / datos["total"]) * 100
                nombre = mercado.replace("_", " ").title().replace("Under ", "Under ")
                self.print_stat(f"{nombre}", f"{precision:.2f}%", f" ({datos['aciertos']}/{datos['total']})")
        self.print_table_end()
        
        # BTTS
        self.print_section("Ambos Marcan (BTTS)")
        self.print_table_start()
        for mercado in ["btts_si", "btts_no"]:
            datos = self.resultados[mercado]
            if datos["total"] > 0:
                precision = (datos["aciertos"] / datos["total"]) * 100
                nombre = "BTTS - Sí" if mercado == "btts_si" else "BTTS - No"
                self.print_stat(f"{nombre}", f"{precision:.2f}%", f" ({datos['aciertos']}/{datos['total']})")
        self.print_table_end()
        
        # Doble Oportunidad
        self.print_section("Doble Oportunidad")
        self.print_table_start()
        nombres_doble = {"doble_1x": "1X (Local no pierde)", "doble_x2": "X2 (Visita no pierde)", "doble_12": "12 (No hay empate)"}
        for mercado in ["doble_1x", "doble_x2", "doble_12"]:
            datos = self.resultados[mercado]
            if datos["total"] > 0:
                precision = (datos["aciertos"] / datos["total"]) * 100
                self.print_stat(f"{nombres_doble[mercado]}", f"{precision:.2f}%", f" ({datos['aciertos']}/{datos['total']})")
        self.print_table_end()
        
        # Resumen global
        total_predicciones = sum(d["total"] for d in self.resultados.values())
        total_aciertos = sum(d["aciertos"] for d in self.resultados.values())
        precision_global = (total_aciertos / total_predicciones * 100) if total_predicciones > 0 else 0
        
        self.print_section("Resumen Global")
        self.print_table_start()
        self.print_stat("Total de predicciones", f"{total_predicciones}", "")
        self.print_stat("Total de aciertos", f"{total_aciertos}", "")
        self.print_stat("Precisión global", f"{precision_global:.2f}", "%")
        self.print_table_end()
        
        # Evaluación
        self.print_section("Evaluación del Modelo")
        self.print_table_start()
        
        if precision_global >= 60:
            self.print_stat("Estado", "✅ EXCELENTE", "")
        elif precision_global >= 50:
            self.print_stat("Estado", "✅ BUENO", "")
        elif precision_global >= 40:
            self.print_stat("Estado", "⚠️ ACEPTABLE", "")
        else:
            self.print_stat("Estado", "❌ NECESITA MEJORAS", "")
        
        self.print_table_end()
        
        print(f"\n{'═'*65}")
        print("  💡 Sistema de Pronósticos 2025 - Backtesting Poisson")
        print(f"{'═'*65}\n")


if __name__ == "__main__":
    backtesting = Backtesting()
    backtesting.generar_reporte()
