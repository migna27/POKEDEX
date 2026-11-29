from django.contrib import admin
from django.urls import path

from . import views

# ---------------------------------------------------------------------------
# 1. administracion de django
# ---------------------------------------------------------------------------
admin_urlpatterns = [
    path('admin/', admin.site.urls),
]

# ---------------------------------------------------------------------------
# 2. rutas de vistas web (html)
# ---------------------------------------------------------------------------
web_urlpatterns = [
    path('', views.index, name='index'),
    path('guardar/', views.guardar, name='guardar'),
    path('eliminar/', views.eliminar, name='eliminar'),
    path('pokemon/<int:id>/', views.pokemon_detalle, name='pokemon_detalle'),
]

# ---------------------------------------------------------------------------
# 3. rutas de api (json para cliente de escritorio en java)
# ---------------------------------------------------------------------------
api_urlpatterns = [
    path('api/pokemon/', views.api_pokemon_listar, name='api_pokemon_listar'),
    path('api/pokemon/<int:id>/', views.api_pokemon_detalle, name='api_pokemon_detalle'),
    path('api/pokemon/crear/', views.api_pokemon_crear, name='api_pokemon_crear'),
    path('api/pokemon/modificar/<int:id>/', views.api_pokemon_modificar, name='api_pokemon_modificar'),
    path('api/pokemon/eliminar/<int:id>/', views.api_pokemon_eliminar, name='api_pokemon_eliminar'),
    path('api/catalogos/', views.api_catalogos, name='api_catalogos'),
]

urlpatterns = admin_urlpatterns + web_urlpatterns + api_urlpatterns
