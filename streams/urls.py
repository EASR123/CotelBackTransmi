from django.urls import path,include
from .views import StreamListView, proxy_stream, parse_m3u,streams_by_category,sync_streams_view


urlpatterns = [
    path("", StreamListView.as_view(), name="stream-list"),
    path("proxy/", proxy_stream, name="proxy-stream"),
    path("parse/", parse_m3u, name="parse-m3u"),
    path("by-category/", streams_by_category, name="streams-by-category"),
    path("sync/", sync_streams_view, name="sync-streams"),
]
