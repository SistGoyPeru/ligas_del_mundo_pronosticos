import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'betting_system.settings')
django.setup()

from django.contrib.auth.models import User
from leagues.models import League

# Crear superusuario
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print("✅ Superusuario creado: admin / admin123")
else:
    print("⚠️ Superusuario ya existe")

# Crear ligas de ejemplo
ligas = [
    {"name": "La Liga", "country": "España", "url": "https://www.livefutbol.com/competition/co97/espana-primera-division/all-matches/"},
    {"name": "Premier League", "country": "Inglaterra", "url": "https://www.livefutbol.com/competition/co3/england-premier-league/all-matches/"},
    {"name": "Serie A", "country": "Italia", "url": "https://www.livefutbol.com/competition/co5/italy-serie-a/all-matches/"},
    {"name": "Bundesliga", "country": "Alemania", "url": "https://www.livefutbol.com/competition/co4/germany-bundesliga/all-matches/"},
    {"name": "Ligue 1", "country": "Francia", "url": "https://www.livefutbol.com/competition/co7/france-ligue-1/all-matches/"},
]

for liga in ligas:
    obj, created = League.objects.get_or_create(
        name=liga["name"],
        country=liga["country"],
        defaults={"url": liga["url"]}
    )
    if created:
        print(f"✅ Liga creada: {liga['name']}")
    else:
        print(f"⚠️ Liga ya existe: {liga['name']}")

print("\n🎉 Setup completado!")
