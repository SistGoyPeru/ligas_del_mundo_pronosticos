from extraer_data import CalendarioLiga

class EstadisticasLiga:
    def __init__(self, url=None):
        self.calendario = CalendarioLiga(url) if url else CalendarioLiga()
        self.df = self.calendario.extraer_calendario()

    def promedio_goles(self):
        if self.df.is_empty():
            return 0.0
        # Filtrar partidos con goles válidos
        goles = self.df.select(["GA", "GV"]).drop_nulls()
        if goles.is_empty():
            return 0.0
        total_goles = (goles["GA"] + goles["GV"]).sum()
        partidos = goles.height
        return total_goles / partidos if partidos > 0 else 0.0

    def promedio_goles_local(self):
        if self.df.is_empty():
            return 0.0, 0.0
        # Filtrar partidos con goles válidos
        goles = self.df.select(["GA", "GV"]).drop_nulls()
        if goles.is_empty():
            return 0.0, 0.0
        # Promedio de goles a favor de local (GA)
        promedio_favor = goles["GA"].mean()
        # Promedio de goles en contra de local (GV)
        promedio_contra = goles["GV"].mean()
        return promedio_favor, promedio_contra

    def promedio_goles_visita(self):
        if self.df.is_empty():
            return 0.0, 0.0
        goles = self.df.select(["GA", "GV"]).drop_nulls()
        if goles.is_empty():
            return 0.0, 0.0
        # Promedio de goles a favor de visita (GV)
        promedio_favor = goles["GV"].mean()
        # Promedio de goles en contra de visita (GA)
        promedio_contra = goles["GA"].mean()
        return promedio_favor, promedio_contra

    def calcular_overs(self, limites=[0.5, 1.5, 2.5, 3.5, 4.5, 5.5]):
        if self.df.is_empty():
            return {limite: 0.0 for limite in limites}
        goles = self.df.select(["GA", "GV"]).drop_nulls()
        if goles.is_empty():
            return {limite: 0.0 for limite in limites}
        total_goles = goles["GA"] + goles["GV"]
        resultados = {}
        partidos = len(total_goles)
        for limite in limites:
            overs = (total_goles > limite).sum()
            resultados[limite] = overs / partidos if partidos > 0 else 0.0
        return resultados

    def calcular_unders(self, limites=[0.5, 1.5, 2.5, 3.5, 4.5, 5.5]):
        if self.df.is_empty():
            return {limite: 0.0 for limite in limites}
        goles = self.df.select(["GA", "GV"]).drop_nulls()
        if goles.is_empty():
            return {limite: 0.0 for limite in limites}
        total_goles = goles["GA"] + goles["GV"]
        resultados = {}
        partidos = len(total_goles)
        for limite in limites:
            unders = (total_goles <= limite).sum()
            resultados[limite] = unders / partidos if partidos > 0 else 0.0
        return resultados

    def ambos_marcan(self):
        if self.df.is_empty():
            return 0.0
        goles = self.df.select(["GA", "GV"]).drop_nulls()
        if goles.is_empty():
            return 0.0
        ambos = ((goles["GA"] > 0) & (goles["GV"] > 0)).sum()
        partidos = len(goles)
        return ambos / partidos if partidos > 0 else 0.0

    def porcentaje_resultados(self):
        if self.df.is_empty():
            return {"victoria": 0.0, "empate": 0.0, "derrota": 0.0}
        goles = self.df.select(["GA", "GV"]).drop_nulls()
        if goles.is_empty():
            return {"victoria": 0.0, "empate": 0.0, "derrota": 0.0}
        victorias = (goles["GA"] > goles["GV"]).sum()
        empates = (goles["GA"] == goles["GV"]).sum()
        derrotas = (goles["GA"] < goles["GV"]).sum()
        partidos = len(goles)
        return {
            "victoria": victorias / partidos if partidos > 0 else 0.0,
            "empate": empates / partidos if partidos > 0 else 0.0,
            "derrota": derrotas / partidos if partidos > 0 else 0.0
        }

    def porcentaje_marcadores_cero(self):
        if self.df.is_empty():
            return 0.0
        goles = self.df.select(["GA", "GV"]).drop_nulls()
        if goles.is_empty():
            return 0.0
        marcadores_cero = ((goles["GA"] == 0) | (goles["GV"] == 0)).sum()
        partidos = len(goles)
        return marcadores_cero / partidos if partidos > 0 else 0.0

    def porcentaje_empate_cero(self):
        if self.df.is_empty():
            return 0.0
        goles = self.df.select(["GA", "GV"]).drop_nulls()
        if goles.is_empty():
            return 0.0
        empates_cero = ((goles["GA"] == 0) & (goles["GV"] == 0)).sum()
        partidos = len(goles)
        return empates_cero / partidos if partidos > 0 else 0.0

    def porcentaje_partidos_con_goles(self):
        if self.df.is_empty():
            return 0.0
        goles = self.df.select(["GA", "GV"]).drop_nulls()
        if goles.is_empty():
            return 0.0
        partidos_con_goles = ((goles["GA"] > 0) | (goles["GV"] > 0)).sum()
        partidos = len(goles)
        return partidos_con_goles / partidos if partidos > 0 else 0.0

    def total_partidos_liga(self):
        return self.df.height

    def partidos_disputados_acabados(self):
        # Considerar partidos donde ambos equipos están presentes y ambos goles no son None
        partidos = self.df.select(["Local", "Visita", "GA", "GV"]).drop_nulls()
        # Filtrar partidos donde los goles no son None
        partidos_acabados = partidos.filter((partidos["GA"].is_not_null()) & (partidos["GV"].is_not_null()))
        return partidos_acabados.height

    def porcentaje_partidos_disputados_acabados(self):
        total = self.total_partidos_liga()
        disputados_acabados = self.partidos_disputados_acabados()
        return disputados_acabados / total if total > 0 else 0.0, disputados_acabados, total

    def partidos_por_jugar(self):
        total = self.total_partidos_liga()
        disputados_acabados = self.partidos_disputados_acabados()
        return total - disputados_acabados

