from django.contrib import admin
from .models import League, Team, Match, Prediction, BacktestResult

@admin.register(League)
class LeagueAdmin(admin.ModelAdmin):
    list_display = ['name', 'country', 'is_active', 'last_updated']
    list_filter = ['country', 'is_active']
    search_fields = ['name', 'country']
    list_editable = ['is_active']

@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ['name', 'league', 'matches_played', 'wins', 'draws', 'losses', 'goals_for', 'goals_against', 'points', 'kpi']
    list_filter = ['league']
    search_fields = ['name']
    ordering = ['-points']

@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'league', 'matchday', 'date', 'status']
    list_filter = ['league', 'status', 'date']
    search_fields = ['home_team__name', 'away_team__name']
    ordering = ['-date']

@admin.register(Prediction)
class PredictionAdmin(admin.ModelAdmin):
    list_display = ['match', 'expected_home_goals', 'expected_away_goals', 'prob_home', 'prob_draw', 'prob_away', 'recommended_bet']
    list_filter = ['match__league']
    search_fields = ['match__home_team__name', 'match__away_team__name']

@admin.register(BacktestResult)
class BacktestResultAdmin(admin.ModelAdmin):
    list_display = ['league', 'global_accuracy', 'accuracy_1x2', 'accuracy_over_25', 'total_predictions', 'last_updated']
    list_filter = ['league']
