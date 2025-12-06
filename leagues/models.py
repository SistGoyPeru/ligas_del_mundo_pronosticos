from django.db import models
from django.utils import timezone

class League(models.Model):
    """Modelo para las ligas"""
    name = models.CharField(max_length=100, verbose_name="Nombre de la Liga")
    country = models.CharField(max_length=100, verbose_name="País")
    url = models.URLField(max_length=500, verbose_name="URL de datos")
    logo = models.URLField(max_length=500, blank=True, null=True, verbose_name="URL del logo")
    is_active = models.BooleanField(default=True, verbose_name="Activa")
    last_updated = models.DateTimeField(null=True, blank=True, verbose_name="Última actualización")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Liga"
        verbose_name_plural = "Ligas"
        ordering = ['country', 'name']
    
    def __str__(self):
        return f"{self.country} - {self.name}"


class Team(models.Model):
    """Modelo para los equipos"""
    name = models.CharField(max_length=100, verbose_name="Nombre del Equipo")
    league = models.ForeignKey(League, on_delete=models.CASCADE, related_name='teams', verbose_name="Liga")
    logo = models.URLField(max_length=500, blank=True, null=True, verbose_name="URL del logo")
    
    # Estadísticas calculadas
    matches_played = models.IntegerField(default=0, verbose_name="PJ")
    wins = models.IntegerField(default=0, verbose_name="PG")
    draws = models.IntegerField(default=0, verbose_name="PE")
    losses = models.IntegerField(default=0, verbose_name="PP")
    goals_for = models.IntegerField(default=0, verbose_name="GF")
    goals_against = models.IntegerField(default=0, verbose_name="GC")
    points = models.IntegerField(default=0, verbose_name="PTS")
    
    # Fuerzas Poisson
    attack_strength_home = models.FloatField(default=1.0, verbose_name="Fuerza Ataque Local")
    defense_strength_home = models.FloatField(default=1.0, verbose_name="Fuerza Defensa Local")
    attack_strength_away = models.FloatField(default=1.0, verbose_name="Fuerza Ataque Visita")
    defense_strength_away = models.FloatField(default=1.0, verbose_name="Fuerza Defensa Visita")
    
    class Meta:
        verbose_name = "Equipo"
        verbose_name_plural = "Equipos"
        ordering = ['-points', '-goals_for']
        unique_together = ['name', 'league']
    
    def __str__(self):
        return self.name
    
    @property
    def goal_difference(self):
        return self.goals_for - self.goals_against
    
    @property
    def kpi(self):
        if self.matches_played > 0:
            return round(self.points / self.matches_played, 2)
        return 0.0


class Match(models.Model):
    """Modelo para los partidos"""
    STATUS_CHOICES = [
        ('scheduled', 'Programado'),
        ('live', 'En vivo'),
        ('finished', 'Finalizado'),
        ('postponed', 'Pospuesto'),
    ]
    
    league = models.ForeignKey(League, on_delete=models.CASCADE, related_name='matches', verbose_name="Liga")
    matchday = models.IntegerField(null=True, blank=True, verbose_name="Jornada")
    date = models.DateField(null=True, blank=True, verbose_name="Fecha")
    time = models.CharField(max_length=10, blank=True, verbose_name="Hora")
    
    home_team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='home_matches', verbose_name="Local")
    away_team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='away_matches', verbose_name="Visitante")
    
    home_goals = models.IntegerField(null=True, blank=True, verbose_name="Goles Local")
    away_goals = models.IntegerField(null=True, blank=True, verbose_name="Goles Visitante")
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled', verbose_name="Estado")
    
    class Meta:
        verbose_name = "Partido"
        verbose_name_plural = "Partidos"
        ordering = ['-date', '-matchday']
    
    def __str__(self):
        if self.home_goals is not None and self.away_goals is not None:
            return f"{self.home_team} {self.home_goals}-{self.away_goals} {self.away_team}"
        return f"{self.home_team} vs {self.away_team}"
    
    @property
    def total_goals(self):
        if self.home_goals is not None and self.away_goals is not None:
            return self.home_goals + self.away_goals
        return None
    
    @property
    def result(self):
        if self.home_goals is not None and self.away_goals is not None:
            if self.home_goals > self.away_goals:
                return '1'
            elif self.home_goals < self.away_goals:
                return '2'
            return 'X'
        return None


class Prediction(models.Model):
    """Modelo para las predicciones"""
    match = models.OneToOneField(Match, on_delete=models.CASCADE, related_name='prediction', verbose_name="Partido")
    
    # Goles esperados (lambda Poisson)
    expected_home_goals = models.FloatField(default=0, verbose_name="Goles Esperados Local")
    expected_away_goals = models.FloatField(default=0, verbose_name="Goles Esperados Visitante")
    
    # Probabilidades 1X2
    prob_home = models.FloatField(default=0, verbose_name="Prob. Victoria Local")
    prob_draw = models.FloatField(default=0, verbose_name="Prob. Empate")
    prob_away = models.FloatField(default=0, verbose_name="Prob. Victoria Visitante")
    
    # Over/Under
    prob_over_05 = models.FloatField(default=0, verbose_name="Prob. Over 0.5")
    prob_over_15 = models.FloatField(default=0, verbose_name="Prob. Over 1.5")
    prob_over_25 = models.FloatField(default=0, verbose_name="Prob. Over 2.5")
    prob_over_35 = models.FloatField(default=0, verbose_name="Prob. Over 3.5")
    
    # BTTS
    prob_btts_yes = models.FloatField(default=0, verbose_name="Prob. BTTS Sí")
    prob_btts_no = models.FloatField(default=0, verbose_name="Prob. BTTS No")
    
    # Doble oportunidad
    prob_1x = models.FloatField(default=0, verbose_name="Prob. 1X")
    prob_x2 = models.FloatField(default=0, verbose_name="Prob. X2")
    prob_12 = models.FloatField(default=0, verbose_name="Prob. 12")
    
    # Resultado más probable
    most_likely_score = models.CharField(max_length=10, blank=True, verbose_name="Resultado más probable")
    most_likely_score_prob = models.FloatField(default=0, verbose_name="Prob. del resultado")
    
    # Recomendación
    recommended_bet = models.CharField(max_length=100, blank=True, verbose_name="Apuesta recomendada")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Predicción"
        verbose_name_plural = "Predicciones"
    
    def __str__(self):
        return f"Predicción: {self.match}"
    
    @property
    def odds_home(self):
        if self.prob_home > 0:
            return round(1 / self.prob_home, 2)
        return 0
    
    @property
    def odds_draw(self):
        if self.prob_draw > 0:
            return round(1 / self.prob_draw, 2)
        return 0
    
    @property
    def odds_away(self):
        if self.prob_away > 0:
            return round(1 / self.prob_away, 2)
        return 0


class BacktestResult(models.Model):
    """Resultados del backtesting por liga"""
    league = models.OneToOneField(League, on_delete=models.CASCADE, related_name='backtest', verbose_name="Liga")
    
    # Precisión por mercado
    accuracy_1x2 = models.FloatField(default=0, verbose_name="Precisión 1X2")
    accuracy_over_05 = models.FloatField(default=0, verbose_name="Precisión Over 0.5")
    accuracy_over_15 = models.FloatField(default=0, verbose_name="Precisión Over 1.5")
    accuracy_over_25 = models.FloatField(default=0, verbose_name="Precisión Over 2.5")
    accuracy_under_25 = models.FloatField(default=0, verbose_name="Precisión Under 2.5")
    accuracy_under_35 = models.FloatField(default=0, verbose_name="Precisión Under 3.5")
    accuracy_btts_yes = models.FloatField(default=0, verbose_name="Precisión BTTS Sí")
    accuracy_btts_no = models.FloatField(default=0, verbose_name="Precisión BTTS No")
    accuracy_1x = models.FloatField(default=0, verbose_name="Precisión 1X")
    accuracy_x2 = models.FloatField(default=0, verbose_name="Precisión X2")
    accuracy_12 = models.FloatField(default=0, verbose_name="Precisión 12")
    
    total_predictions = models.IntegerField(default=0, verbose_name="Total predicciones")
    total_correct = models.IntegerField(default=0, verbose_name="Total aciertos")
    global_accuracy = models.FloatField(default=0, verbose_name="Precisión global")
    
    last_updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Resultado Backtesting"
        verbose_name_plural = "Resultados Backtesting"
    
    def __str__(self):
        return f"Backtest: {self.league.name} - {self.global_accuracy:.1f}%"
