from extraer_data import CalendarioLiga
import polars as pl

class TablaPosiciones:
    def __init__(self, url=None):
        self.calendario = CalendarioLiga(url) if url else CalendarioLiga()
        self.df = self.calendario.extraer_calendario()
        self.tabla = None
    
    def calcular_tabla(self):
        """Calcula la tabla de posiciones basada en los partidos disputados"""
        partidos = self.df.filter(
            (pl.col("GA").is_not_null()) & (pl.col("GV").is_not_null())
        )
        
        equipos = {}
        
        for i in range(partidos.height):
            row = partidos.row(i, named=True)
            local = str(row["Local"])
            visita = str(row["Visita"])
            goles_local = int(row["GA"])
            goles_visita = int(row["GV"])
            
            # Inicializar equipos si no existen
            if local not in equipos:
                equipos[local] = {"PJ": 0, "PG": 0, "PE": 0, "PP": 0, "GF": 0, "GC": 0, "DG": 0, "PTS": 0}
            if visita not in equipos:
                equipos[visita] = {"PJ": 0, "PG": 0, "PE": 0, "PP": 0, "GF": 0, "GC": 0, "DG": 0, "PTS": 0}
            
            # Actualizar estadísticas del equipo local
            equipos[local]["PJ"] += 1
            equipos[local]["GF"] += goles_local
            equipos[local]["GC"] += goles_visita
            
            # Actualizar estadísticas del equipo visitante
            equipos[visita]["PJ"] += 1
            equipos[visita]["GF"] += goles_visita
            equipos[visita]["GC"] += goles_local
            
            # Determinar resultado
            if goles_local > goles_visita:
                # Victoria local
                equipos[local]["PG"] += 1
                equipos[local]["PTS"] += 3
                equipos[visita]["PP"] += 1
            elif goles_local < goles_visita:
                # Victoria visitante
                equipos[visita]["PG"] += 1
                equipos[visita]["PTS"] += 3
                equipos[local]["PP"] += 1
            else:
                # Empate
                equipos[local]["PE"] += 1
                equipos[local]["PTS"] += 1
                equipos[visita]["PE"] += 1
                equipos[visita]["PTS"] += 1
        
        # Calcular diferencia de goles
        for equipo in equipos:
            equipos[equipo]["DG"] = equipos[equipo]["GF"] - equipos[equipo]["GC"]
        
        # Convertir a lista y ordenar
        tabla_lista = []
        for equipo, stats in equipos.items():
            tabla_lista.append({
                "Equipo": equipo,
                **stats
            })
        
        # Ordenar por: PTS (desc), DG (desc), GF (desc)
        tabla_lista.sort(key=lambda x: (-x["PTS"], -x["DG"], -x["GF"]))
        
        # Añadir posición
        for i, equipo in enumerate(tabla_lista):
            equipo["Pos"] = i + 1
        
        self.tabla = tabla_lista
        return tabla_lista
    
    def print_header(self, title):
        print(f"\n{'═'*85}")
        print(f"  {title}")
        print(f"{'═'*85}")
    
    def imprimir_tabla(self):
        """Imprime la tabla de posiciones formateada"""
        if self.tabla is None:
            self.calcular_tabla()
        
        self.print_header("🏆 TABLA DE POSICIONES - LA LIGA")
        
        # Encabezado
        print(f"\n  {'Pos':<4} {'Equipo':<25} {'PJ':>4} {'PG':>4} {'PE':>4} {'PP':>4} {'GF':>4} {'GC':>4} {'DG':>5} {'PTS':>5} {'KPI':>6}")
        print(f"  {'─'*4} {'─'*25} {'─'*4} {'─'*4} {'─'*4} {'─'*4} {'─'*4} {'─'*4} {'─'*5} {'─'*5} {'─'*6}")
        
        for equipo in self.tabla:
            pos = equipo["Pos"]
            
            # Iconos según posición
            if pos == 1:
                icono = "🥇"
            elif pos == 2:
                icono = "🥈"
            elif pos == 3:
                icono = "🥉"
            elif pos <= 4:
                icono = "🔵"  # Champions League
            elif pos <= 6:
                icono = "🟢"  # Europa League
            elif pos >= len(self.tabla) - 2:
                icono = "🔴"  # Descenso
            else:
                icono = "  "
            
            dg = equipo["DG"]
            dg_str = f"+{dg}" if dg > 0 else str(dg)
            
            # Calcular KPI (PTS/PJ)
            kpi = equipo["PTS"] / equipo["PJ"] if equipo["PJ"] > 0 else 0
            
            print(f"  {icono}{pos:<3} {equipo['Equipo']:<25} {equipo['PJ']:>4} {equipo['PG']:>4} {equipo['PE']:>4} {equipo['PP']:>4} {equipo['GF']:>4} {equipo['GC']:>4} {dg_str:>5} {equipo['PTS']:>5} {kpi:>6.2f}")
        
        # Leyenda
        print(f"\n  {'─'*85}")
        print(f"  🥇🥈🥉 Podio  │  🔵 Champions League  │  🟢 Europa League  │  🔴 Descenso")
        print(f"  {'─'*85}")
        
        # Estadísticas adicionales
        if self.tabla:
            mejor = self.tabla[0]
            peor = self.tabla[-1]
            max_goles = max(self.tabla, key=lambda x: x["GF"])
            min_goles = min(self.tabla, key=lambda x: x["GC"])
            
            print(f"\n  📊 ESTADÍSTICAS DESTACADAS:")
            print(f"     🏆 Líder: {mejor['Equipo']} ({mejor['PTS']} pts)")
            print(f"     ⚽ Máximo goleador: {max_goles['Equipo']} ({max_goles['GF']} goles)")
            print(f"     🛡️  Mejor defensa: {min_goles['Equipo']} ({min_goles['GC']} goles en contra)")
            print(f"     📉 Último: {peor['Equipo']} ({peor['PTS']} pts)")
        
        print(f"\n{'═'*85}")
        print("  💡 Sistema de Pronósticos 2025 - Tabla de Posiciones")
        print(f"{'═'*85}\n")
    
    def obtener_equipo(self, nombre):
        """Obtiene las estadísticas de un equipo específico"""
        if self.tabla is None:
            self.calcular_tabla()
        
        for equipo in self.tabla:
            if equipo["Equipo"].lower() == nombre.lower():
                return equipo
        return None


if __name__ == "__main__":
    tabla = TablaPosiciones()
    tabla.imprimir_tabla()
