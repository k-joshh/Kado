from django.urls import path
from . import views

urlpatterns = [
    path('', views.feed_view, name='feed'),
    path('upvote/<int:report_id>/', views.toggle_upvote_view, name='feed_toggle_upvote'),
    path('update-status/<int:report_id>/', views.update_status_view, name='feed_update_status'),
    path('add-update/<int:report_id>/', views.add_update_view, name='feed_add_update'),
]
