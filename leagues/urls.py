from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('league/<int:league_id>/', views.league_detail, name='league_detail'),
    path('match/<int:match_id>/', views.match_detail, name='match_detail'),
    path('predictions/', views.predictions_list, name='predictions'),
    path('league/<int:league_id>/update/', views.update_league, name='update_league'),
    
    # API endpoints
    path('api/leagues/', views.api_leagues, name='api_leagues'),
    path('api/predictions/', views.api_predictions, name='api_predictions'),
    path('api/predictions/<int:league_id>/', views.api_predictions, name='api_predictions_league'),
]
