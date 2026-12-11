from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register('subscribers', views.SubscriberViewSet, basename='subscriber')
router.register('readings', views.MeterReadingViewSet, basename='meter-reading')

urlpatterns = [
    path('', include(router.urls)),
    path('sse/', views.SSEView.as_view(), name="sse"),
]
