from django.urls import path

from generics.views import (
    list_view,
    create_view,
    update_view,
    delete_view,
    detail_view,
)

urlpatterns = [
    path('<slug:app>/<slug:model>/', list_view, name = 'list_view'),
    path('<slug:app>/<slug:model>/create/', create_view, name = 'create_view'),
    path('<slug:app>/<slug:model>/<int:pk>/update/', update_view, name = 'update_view'),
    path('<slug:app>/<slug:model>/<int:pk>/delete/', delete_view, name = 'delete_view'),
    path('<slug:app>/<slug:model>/<int:pk>/', detail_view, name = 'detail_view'),
]
