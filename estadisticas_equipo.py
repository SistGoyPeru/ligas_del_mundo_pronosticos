from extraer_data import CalendarioLiga
import polars as pl

class EstadisticasEquipo:
    def __init__(self, nombre_equipo, url=None):
        self.nombre_equipo = nombre_equipo
        self.calendario = CalendarioLiga(url) if url else CalendarioLiga()
        self.df = self.calendario.extraer_calendario()

    def promedio_goles_favor_local(self):
        if self.df.is_empty():
            return 0.0
        partidos_local = self.df.filter(pl.col("Local") == self.nombre_equipo).drop_nulls(subset=["GA"])
        if partidos_local.is_empty():
            return 0.0
        return partidos_local["GA"].mean()
    
    def promedio_goles_encontra_local(self):
        if self.df.is_empty():
            return 0.0
        partidos_local = self.df.filter(pl.col("Local") == self.nombre_equipo).drop_nulls(subset=["GV"])
        if partidos_local.is_empty():
            return 0.0
        return partidos_local["GV"].mean()
    
    def promedio_goles_favor_visita(self):
        if self.df.is_empty():
            return 0.0
        partidos_visita = self.df.filter(pl.col("Visita") == self.nombre_equipo).drop_nulls(subset=["GV"])
        if partidos_visita.is_empty():
            return 0.0
        return partidos_visita["GV"].mean()

    def promedio_goles_encontra_visita(self):
        if self.df.is_empty():
            return 0.0
        partidos_visita = self.df.filter(pl.col("Visita") == self.nombre_equipo).drop_nulls(subset=["GA"])
        if partidos_visita.is_empty():
            return 0.0
        return partidos_visita["GA"].mean()
    
    def porcentaje_ganados_local(self):
        if self.df.is_empty():
            return 0.0
        partidos_local = self.df.filter(pl.col("Local") == self.nombre_equipo).drop_nulls(subset=["GA", "GV"])
        if partidos_local.is_empty():
            return 0.0
        ganados = (partidos_local["GA"] > partidos_local["GV"]).sum()
        total_partidos = len(partidos_local)
        return (ganados / total_partidos * 100) if total_partidos > 0 else 0.0
    
    def porcentaje_empatados_local(self):
        if self.df.is_empty():
            return 0.0
        partidos_local = self.df.filter(pl.col("Local") == self.nombre_equipo).drop_nulls(subset=["GA", "GV"])
        if partidos_local.is_empty():
            return 0.0
        empatados = (partidos_local["GA"] == partidos_local["GV"]).sum()
        total_partidos = len(partidos_local)
        return (empatados / total_partidos * 100) if total_partidos > 0 else 0.0
    
    def porcentaje_perdidos_local(self):
        if self.df.is_empty():
            return 0.0
        partidos_local = self.df.filter(pl.col("Local") == self.nombre_equipo).drop_nulls(subset=["GA", "GV"])
        if partidos_local.is_empty():
            return 0.0
        perdidos = (partidos_local["GA"] < partidos_local["GV"]).sum()
        total_partidos = len(partidos_local)
        return (perdidos / total_partidos * 100) if total_partidos > 0 else 0.0
    
    def porcentaje_ganados_visita(self):
        if self.df.is_empty():
            return 0.0
        partidos_visita = self.df.filter(pl.col("Visita") == self.nombre_equipo).drop_nulls(subset=["GA", "GV"])
        if partidos_visita.is_empty():
            return 0.0
        ganados = (partidos_visita["GV"] > partidos_visita["GA"]).sum()
        total_partidos = len(partidos_visita)
        return (ganados / total_partidos * 100) if total_partidos > 0 else 0.0
    
    def porcentaje_empatados_visita(self):
        if self.df.is_empty():
            return 0.0
        partidos_visita = self.df.filter(pl.col("Visita") == self.nombre_equipo).drop_nulls(subset=["GA", "GV"])
        if partidos_visita.is_empty():
            return 0.0
        empatados = (partidos_visita["GV"] == partidos_visita["GA"]).sum()
        total_partidos = len(partidos_visita)
        return (empatados / total_partidos * 100) if total_partidos > 0 else 0.0
    
    def porcentaje_perdidos_visita(self):
        if self.df.is_empty():
            return 0.0
        partidos_visita = self.df.filter(pl.col("Visita") == self.nombre_equipo).drop_nulls(subset=["GA", "GV"])
        if partidos_visita.is_empty():
            return 0.0
        perdidos = (partidos_visita["GV"] < partidos_visita["GA"]).sum()
        total_partidos = len(partidos_visita)
        return (perdidos / total_partidos * 100) if total_partidos > 0 else 0.0
    
    def ambos_marcan_local(self):
        if self.df.is_empty():
            return 0.0
        partidos_local = self.df.filter(pl.col("Local") == self.nombre_equipo).drop_nulls(subset=["GA", "GV"])
        if partidos_local.is_empty():
            return 0.0
        btts = ((partidos_local["GA"] > 0) & (partidos_local["GV"] > 0)).sum()
        total_partidos = len(partidos_local)
        return (btts / total_partidos * 100) if total_partidos > 0 else 0.0
    
    def ambos_marcan_visita(self):
        if self.df.is_empty():
            return 0.0
        partidos_visita = self.df.filter(pl.col("Visita") == self.nombre_equipo).drop_nulls(subset=["GA", "GV"])
        if partidos_visita.is_empty():
            return 0.0
        btts = ((partidos_visita["GA"] > 0) & (partidos_visita["GV"] > 0)).sum()
        total_partidos = len(partidos_visita)
        return (btts / total_partidos * 100) if total_partidos > 0 else 0.0
    
    def over_05_local(self):
        if self.df.is_empty():
            return 0.0
        partidos_local = self.df.filter(pl.col("Local") == self.nombre_equipo).drop_nulls(subset=["GA", "GV"])
        if partidos_local.is_empty():
            return 0.0
        total_goles = partidos_local["GA"] + partidos_local["GV"]
        over_05 = (total_goles > 0.5).sum()
        total_partidos = len(total_goles)
        return over_05 / total_partidos if total_partidos > 0 else 0.0
    
    def over_15_local(self):
        if self.df.is_empty():
            return 0.0
        partidos_local = self.df.filter(pl.col("Local") == self.nombre_equipo).drop_nulls(subset=["GA", "GV"])
        if partidos_local.is_empty():
            return 0.0
        total_goles = partidos_local["GA"] + partidos_local["GV"]
        over_15 = (total_goles > 1.5).sum()
        total_partidos = len(total_goles)
        return over_15 / total_partidos if total_partidos > 0 else 0.0
    
    def over_25_local(self):
        if self.df.is_empty():
            return 0.0
        partidos_local = self.df.filter(pl.col("Local") == self.nombre_equipo).drop_nulls(subset=["GA", "GV"])
        if partidos_local.is_empty():
            return 0.0
        total_goles = partidos_local["GA"] + partidos_local["GV"]
        over_25 = (total_goles > 2.5).sum()
        total_partidos = len(total_goles)
        return over_25 / total_partidos if total_partidos > 0 else 0.0
    
    def under_35_local(self):
        if self.df.is_empty():
            return 0.0
        partidos_local = self.df.filter(pl.col("Local") == self.nombre_equipo).drop_nulls(subset=["GA", "GV"])
        if partidos_local.is_empty():
            return 0.0
        total_goles = partidos_local["GA"] + partidos_local["GV"]
        under_35 = (total_goles < 3.5).sum()
        total_partidos = len(total_goles)
        return under_35 / total_partidos if total_partidos > 0 else 0.0
    
    def under_45_local(self):
        if self.df.is_empty():
            return 0.0
        partidos_local = self.df.filter(pl.col("Local") == self.nombre_equipo).drop_nulls(subset=["GA", "GV"])
        if partidos_local.is_empty():
            return 0.0
        total_goles = partidos_local["GA"] + partidos_local["GV"]
        under_45 = (total_goles < 4.5).sum()
        total_partidos = len(total_goles)
        return under_45 / total_partidos if total_partidos > 0 else 0.0
    
    def under_55_local(self):
        if self.df.is_empty():
            return 0.0
        partidos_local = self.df.filter(pl.col("Local") == self.nombre_equipo).drop_nulls(subset=["GA", "GV"])
        if partidos_local.is_empty():
            return 0.0
        total_goles = partidos_local["GA"] + partidos_local["GV"]
        under_55 = (total_goles < 5.5).sum()
        total_partidos = len(total_goles)
        return under_55 / total_partidos if total_partidos > 0 else 0.0
    
    def over_05_visita(self):
        if self.df.is_empty():
            return 0.0
        partidos_visita = self.df.filter(pl.col("Visita") == self.nombre_equipo).drop_nulls(subset=["GA", "GV"])
        if partidos_visita.is_empty():
            return 0.0
        total_goles = partidos_visita["GA"] + partidos_visita["GV"]
        over_05 = (total_goles > 0.5).sum()
        total_partidos = len(total_goles)
        return over_05 / total_partidos if total_partidos > 0 else 0.0
    
    def over_15_visita(self):
        if self.df.is_empty():
            return 0.0
        partidos_visita = self.df.filter(pl.col("Visita") == self.nombre_equipo).drop_nulls(subset=["GA", "GV"])
        if partidos_visita.is_empty():
            return 0.0
        total_goles = partidos_visita["GA"] + partidos_visita["GV"]
        over_15 = (total_goles > 1.5).sum()
        total_partidos = len(total_goles)
        return over_15 / total_partidos if total_partidos > 0 else 0.0
    
    def over_25_visita(self):
        if self.df.is_empty():
            return 0.0
        partidos_visita = self.df.filter(pl.col("Visita") == self.nombre_equipo).drop_nulls(subset=["GA", "GV"])
        if partidos_visita.is_empty():
            return 0.0
        total_goles = partidos_visita["GA"] + partidos_visita["GV"]
        over_25 = (total_goles > 2.5).sum()
        total_partidos = len(total_goles)
        return over_25 / total_partidos if total_partidos > 0 else 0.0
    
    def under_35_visita(self):
        if self.df.is_empty():
            return 0.0
        partidos_visita = self.df.filter(pl.col("Visita") == self.nombre_equipo).drop_nulls(subset=["GA", "GV"])
        if partidos_visita.is_empty():
            return 0.0
        total_goles = partidos_visita["GA"] + partidos_visita["GV"]
        under_35 = (total_goles < 3.5).sum()
        total_partidos = len(total_goles)
        return under_35 / total_partidos if total_partidos > 0 else 0.0
    
    def under_45_visita(self):
        if self.df.is_empty():
            return 0.0
        partidos_visita = self.df.filter(pl.col("Visita") == self.nombre_equipo).drop_nulls(subset=["GA", "GV"])
        if partidos_visita.is_empty():
            return 0.0
        total_goles = partidos_visita["GA"] + partidos_visita["GV"]
        under_45 = (total_goles < 4.5).sum()
        total_partidos = len(total_goles)
        return under_45 / total_partidos if total_partidos > 0 else 0.0
    
    def under_55_visita(self):
        if self.df.is_empty():
            return 0.0
        partidos_visita = self.df.filter(pl.col("Visita") == self.nombre_equipo).drop_nulls(subset=["GA", "GV"])
        if partidos_visita.is_empty():
            return 0.0
        total_goles = partidos_visita["GA"] + partidos_visita["GV"]
        under_55 = (total_goles < 5.5).sum()
        total_partidos = len(total_goles)
        return under_55 / total_partidos if total_partidos > 0 else 0.0
    
    # ==================== FUERZA DE ATAQUE Y DEFENSA ====================
    
    def _promedio_goles_liga_local(self):
        """Promedio de goles del local en toda la liga"""
        goles = self.df.select(["GA"]).drop_nulls()
        if goles.is_empty():
            return 1.0
        return goles["GA"].mean()
    
    def _promedio_goles_liga_visita(self):
        """Promedio de goles del visitante en toda la liga"""
        goles = self.df.select(["GV"]).drop_nulls()
        if goles.is_empty():
            return 1.0
        return goles["GV"].mean()
    
    def fuerza_ataque_local(self):
        """Fuerza de ataque del equipo jugando como local (vs promedio de la liga)"""
        promedio_equipo = self.promedio_goles_favor_local()
        promedio_liga = self._promedio_goles_liga_local()
        if promedio_liga == 0:
            return 0.0
        return promedio_equipo / promedio_liga
    
    def fuerza_defensa_local(self):
        """Fuerza de defensa del equipo jugando como local (vs promedio de la liga)
        Menor es mejor - menos goles recibe comparado con la media"""
        promedio_equipo = self.promedio_goles_encontra_local()
        promedio_liga = self._promedio_goles_liga_visita()
        if promedio_liga == 0:
            return 0.0
        return promedio_equipo / promedio_liga
    
    def fuerza_ataque_visita(self):
        """Fuerza de ataque del equipo jugando como visitante (vs promedio de la liga)"""
        promedio_equipo = self.promedio_goles_favor_visita()
        promedio_liga = self._promedio_goles_liga_visita()
        if promedio_liga == 0:
            return 0.0
        return promedio_equipo / promedio_liga
    
    def fuerza_defensa_visita(self):
        """Fuerza de defensa del equipo jugando como visitante (vs promedio de la liga)
        Menor es mejor - menos goles recibe comparado con la media"""
        promedio_equipo = self.promedio_goles_encontra_visita()
        promedio_liga = self._promedio_goles_liga_local()
        if promedio_liga == 0:
            return 0.0
        return promedio_equipo / promedio_liga
    
    def goles_esperados_local(self, fuerza_defensa_rival_visita):
        """Calcula goles esperados del equipo jugando como local contra un rival"""
        promedio_liga_local = self._promedio_goles_liga_local()
        return self.fuerza_ataque_local() * fuerza_defensa_rival_visita * promedio_liga_local
    
    def goles_esperados_visita(self, fuerza_defensa_rival_local):
        """Calcula goles esperados del equipo jugando como visitante contra un rival"""
        promedio_liga_visita = self._promedio_goles_liga_visita()
        return self.fuerza_ataque_visita() * fuerza_defensa_rival_local * promedio_liga_visita