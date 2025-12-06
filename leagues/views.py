from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib import messages
from django.utils import timezone
from django.db.models import Sum, Avg
from datetime import datetime, timedelta
from .models import League, Team, Match, Prediction, BacktestResult
from .services import DataService


def home(request):
    """Página principal - Dashboard"""
    leagues = League.objects.filter(is_active=True)
    
    # Estadísticas generales
    total_leagues = leagues.count()
    total_matches = Match.objects.count()
    total_predictions = Prediction.objects.count()
    
    # Partidos de hoy
    today = timezone.now().date()
    today_matches = Match.objects.filter(date=today, status='scheduled').select_related('home_team', 'away_team', 'league', 'prediction')[:10]
    
    # Próximos partidos
    upcoming_matches = Match.objects.filter(status='scheduled', date__gte=today).select_related('home_team', 'away_team', 'league', 'prediction').order_by('date')[:15]
    
    # Resultados recientes
    recent_results = Match.objects.filter(status='finished').select_related('home_team', 'away_team', 'league').order_by('-date')[:10]
    
    context = {
        'leagues': leagues,
        'total_leagues': total_leagues,
        'total_matches': total_matches,
        'total_predictions': total_predictions,
        'today_matches': today_matches,
        'upcoming_matches': upcoming_matches,
        'recent_results': recent_results,
    }
    return render(request, 'leagues/home.html', context)


def league_detail(request, league_id):
    """Detalle de una liga - Usa TablaPosiciones existente"""
    league = get_object_or_404(League, id=league_id)
    
    # Tabla de posiciones desde BD
    standings = Team.objects.filter(league=league).order_by('-points', '-goals_for')
    
    # Partidos
    matches = Match.objects.filter(league=league).select_related('home_team', 'away_team', 'prediction').order_by('-date', '-matchday')
    
    # Próximos partidos
    upcoming = matches.filter(status='scheduled')[:10]
    
    # Resultados
    results = matches.filter(status='finished')[:10]
    
    # Backtesting
    try:
        backtest = league.backtest
    except:
        backtest = None
    
    context = {
        'league': league,
        'standings': standings,
        'upcoming': upcoming,
        'results': results,
        'backtest': backtest,
    }
    return render(request, 'leagues/league_detail.html', context)


def match_detail(request, match_id):
    """Detalle de un partido con predicción - Usa Pronostico existente"""
    match = get_object_or_404(Match.objects.select_related('home_team', 'away_team', 'league', 'prediction'), id=match_id)
    
    context = {
        'match': match,
    }
    return render(request, 'leagues/match_detail.html', context)


def predictions_list(request):
    """Lista de predicciones"""
    today = timezone.now().date()
    
    # Filtros
    league_id = request.GET.get('league')
    date_filter = request.GET.get('date', 'upcoming')
    
    matches = Match.objects.filter(status='scheduled').select_related('home_team', 'away_team', 'league', 'prediction')
    
    if league_id:
        matches = matches.filter(league_id=league_id)
    
    if date_filter == 'today':
        matches = matches.filter(date=today)
    elif date_filter == 'tomorrow':
        matches = matches.filter(date=today + timedelta(days=1))
    elif date_filter == 'week':
        matches = matches.filter(date__range=[today, today + timedelta(days=7)])
    
    matches = matches.order_by('date', 'time')
    
    leagues = League.objects.filter(is_active=True)
    
    context = {
        'matches': matches,
        'leagues': leagues,
        'selected_league': league_id,
        'date_filter': date_filter,
    }
    return render(request, 'leagues/predictions.html', context)


def update_league(request, league_id):
    """
    Actualiza los datos de una liga usando CalendarioLiga existente
    También ejecuta Backtesting con el módulo existente
    """
    league = get_object_or_404(League, id=league_id)
    
    try:
        # Usar CalendarioLiga existente para extraer datos
        matches_data = DataService.extract_matches(league.url)
        
        if not matches_data:
            messages.error(request, f"No se pudieron extraer datos de {league.name}")
            return redirect('league_detail', league_id=league_id)
        
        # Procesar equipos únicos
        teams_set = set()
        for m in matches_data:
            if m['home_team']:
                teams_set.add(m['home_team'])
            if m['away_team']:
                teams_set.add(m['away_team'])
        
        # Crear/actualizar equipos
        for team_name in teams_set:
            Team.objects.get_or_create(name=team_name, league=league)
        
        # Crear/actualizar partidos
        for m in matches_data:
            if not m['home_team'] or not m['away_team']:
                continue
            
            home_team = Team.objects.get(name=m['home_team'], league=league)
            away_team = Team.objects.get(name=m['away_team'], league=league)
            
            # Parsear fecha
            match_date = m['date'] if m['date'] else None
            
            # Buscar o crear partido
            match, created = Match.objects.update_or_create(
                league=league,
                home_team=home_team,
                away_team=away_team,
                matchday=m['matchday'],
                defaults={
                    'date': match_date,
                    'time': m['time'],
                    'home_goals': m['home_goals'],
                    'away_goals': m['away_goals'],
                    'status': 'finished' if m['home_goals'] is not None else 'scheduled',
                }
            )
        
        # Actualizar estadísticas de equipos usando módulos existentes
        update_team_stats_with_existing_modules(league)
        
        # Generar predicciones usando Pronostico existente
        generate_predictions_with_existing_modules(league)
        
        # Ejecutar backtesting usando Backtesting existente
        run_backtesting_with_existing_module(league)
        
        # Actualizar fecha
        league.last_updated = timezone.now()
        league.save()
        
        messages.success(request, f"✅ Liga {league.name} actualizada correctamente. {len(matches_data)} partidos procesados.")
        
    except Exception as e:
        messages.error(request, f"Error al actualizar: {str(e)}")
    
    return redirect('league_detail', league_id=league_id)


def update_team_stats_with_existing_modules(league):
    """Actualiza estadísticas de equipos usando EstadisticasEquipo existente"""
    teams = Team.objects.filter(league=league)
    
    # Obtener estadísticas de la liga
    try:
        stats_liga = DataService.get_estadisticas_liga(league.url)
        avg_home_goals = stats_liga['promedio_goles_local'][0] if stats_liga['promedio_goles_local'] else 1
        avg_away_goals = stats_liga['promedio_goles_visita'][0] if stats_liga['promedio_goles_visita'] else 1
    except:
        avg_home_goals = 1
        avg_away_goals = 1
    
    finished_matches = Match.objects.filter(league=league, status='finished')
    if not finished_matches.exists():
        return
    
    for team in teams:
        # Resetear estadísticas
        team.matches_played = 0
        team.wins = 0
        team.draws = 0
        team.losses = 0
        team.goals_for = 0
        team.goals_against = 0
        team.points = 0
        
        home_goals_for = 0
        home_goals_against = 0
        away_goals_for = 0
        away_goals_against = 0
        
        # Partidos como local
        home_matches = Match.objects.filter(league=league, home_team=team, status='finished')
        for m in home_matches:
            team.matches_played += 1
            team.goals_for += m.home_goals or 0
            team.goals_against += m.away_goals or 0
            home_goals_for += m.home_goals or 0
            home_goals_against += m.away_goals or 0
            
            if m.home_goals > m.away_goals:
                team.wins += 1
                team.points += 3
            elif m.home_goals == m.away_goals:
                team.draws += 1
                team.points += 1
            else:
                team.losses += 1
        
        # Partidos como visitante
        away_matches = Match.objects.filter(league=league, away_team=team, status='finished')
        for m in away_matches:
            team.matches_played += 1
            team.goals_for += m.away_goals or 0
            team.goals_against += m.home_goals or 0
            away_goals_for += m.away_goals or 0
            away_goals_against += m.home_goals or 0
            
            if m.away_goals > m.home_goals:
                team.wins += 1
                team.points += 3
            elif m.away_goals == m.home_goals:
                team.draws += 1
                team.points += 1
            else:
                team.losses += 1
        
        # Calcular fuerzas Poisson usando EstadisticasEquipo si está disponible
        try:
            stats_equipo = DataService.get_estadisticas_equipo(team.name, league.url)
            if stats_equipo:
                team.attack_strength_home = stats_equipo['fuerza_ataque_local']
                team.defense_strength_home = stats_equipo['fuerza_defensa_local']
                team.attack_strength_away = stats_equipo['fuerza_ataque_visita']
                team.defense_strength_away = stats_equipo['fuerza_defensa_visita']
        except:
            # Cálculo alternativo
            num_home = home_matches.count()
            num_away = away_matches.count()
            
            if num_home > 0:
                team.attack_strength_home = (home_goals_for / num_home) / avg_home_goals if avg_home_goals > 0 else 1
                team.defense_strength_home = (home_goals_against / num_home) / avg_away_goals if avg_away_goals > 0 else 1
            
            if num_away > 0:
                team.attack_strength_away = (away_goals_for / num_away) / avg_away_goals if avg_away_goals > 0 else 1
                team.defense_strength_away = (away_goals_against / num_away) / avg_home_goals if avg_home_goals > 0 else 1
        
        team.save()


def generate_predictions_with_existing_modules(league):
    """Genera predicciones usando la clase Pronostico existente"""
    # Obtener estadísticas de la liga
    try:
        stats_liga = DataService.get_estadisticas_liga(league.url)
        avg_home_goals = stats_liga['promedio_goles_local'][0] if stats_liga['promedio_goles_local'] else 1
        avg_away_goals = stats_liga['promedio_goles_visita'][0] if stats_liga['promedio_goles_visita'] else 1
    except:
        avg_home_goals = 1
        avg_away_goals = 1
    
    upcoming = Match.objects.filter(league=league, status='scheduled').select_related('home_team', 'away_team')
    
    for match in upcoming:
        home_team = match.home_team
        away_team = match.away_team
        
        # Intentar usar Pronostico existente
        try:
            pronostico_data = DataService.get_pronostico(home_team.name, away_team.name, league.url)
            if pronostico_data:
                preds = {
                    'expected_home_goals': pronostico_data['lambda_local'],
                    'expected_away_goals': pronostico_data['lambda_visita'],
                    'prob_home': pronostico_data['prob_1'],
                    'prob_draw': pronostico_data['prob_x'],
                    'prob_away': pronostico_data['prob_2'],
                    'prob_over_05': pronostico_data['prob_over_05'],
                    'prob_over_15': pronostico_data['prob_over_15'],
                    'prob_over_25': pronostico_data['prob_over_25'],
                    'prob_over_35': pronostico_data['prob_over_35'],
                    'prob_btts_yes': pronostico_data['prob_btts_yes'],
                    'prob_btts_no': pronostico_data['prob_btts_no'],
                    'prob_1x': pronostico_data['prob_1x'],
                    'prob_x2': pronostico_data['prob_x2'],
                    'prob_12': pronostico_data['prob_12'],
                }
                
                # Resultado más probable - formato: ((goles_local, goles_visita), prob)
                if pronostico_data['resultados_exactos']:
                    mejor = pronostico_data['resultados_exactos'][0]
                    goles_tuple, prob = mejor
                    preds['most_likely_score'] = f"{goles_tuple[0]}-{goles_tuple[1]}"
                    preds['most_likely_score_prob'] = prob
                
                preds['recommended_bet'] = DataService.get_recommended_bet(preds)
        except:
            # Calcular usando datos de la BD
            home_lambda = home_team.attack_strength_home * away_team.defense_strength_away * avg_home_goals
            away_lambda = away_team.attack_strength_away * home_team.defense_strength_home * avg_away_goals
            
            preds = DataService.calculate_predictions(home_lambda, away_lambda)
            preds['expected_home_goals'] = home_lambda
            preds['expected_away_goals'] = away_lambda
            preds['recommended_bet'] = DataService.get_recommended_bet(preds)
        
        # Guardar predicción
        Prediction.objects.update_or_create(
            match=match,
            defaults=preds
        )


def run_backtesting_with_existing_module(league):
    """Ejecuta backtesting usando el módulo Backtesting existente"""
    try:
        bt_results = DataService.run_backtesting(league.url)
        if bt_results:
            BacktestResult.objects.update_or_create(
                league=league,
                defaults=bt_results
            )
    except Exception as e:
        print(f"Error en backtesting: {e}")


def api_leagues(request):
    """API endpoint para ligas"""
    leagues = League.objects.filter(is_active=True).values('id', 'name', 'country', 'last_updated')
    return JsonResponse(list(leagues), safe=False)


def api_predictions(request, league_id=None):
    """API endpoint para predicciones"""
    predictions = Prediction.objects.select_related('match', 'match__home_team', 'match__away_team', 'match__league')
    
    if league_id:
        predictions = predictions.filter(match__league_id=league_id)
    
    predictions = predictions.filter(match__status='scheduled').order_by('match__date')[:50]
    
    data = []
    for p in predictions:
        data.append({
            'match': str(p.match),
            'date': str(p.match.date),
            'league': p.match.league.name,
            'home_odds': p.odds_home,
            'draw_odds': p.odds_draw,
            'away_odds': p.odds_away,
            'recommended': p.recommended_bet,
        })
    
    return JsonResponse(data, safe=False)
