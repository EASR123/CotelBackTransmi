from django.http import JsonResponse, StreamingHttpResponse
from django.views import View
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from .models import Stream
import requests
from .xtream import list_streams,list_streams_by_category
import re
import requests
from django.http import JsonResponse
from .sync import sync_streams_from_remote

@method_decorator(csrf_exempt, name="dispatch")
class StreamListView(View):
    def get(self, request):
        try:
            limit = int(request.GET.get("limit", 500))
            data = list_streams(limit=limit)
            return JsonResponse(data, safe=False)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

def proxy_stream(request):
    url = request.GET.get("url")
    if not url:
        return JsonResponse({"error": "Missing url"}, status=400)
    try:
        r = requests.get(url, stream=True, timeout=10)
        content_type = r.headers.get("Content-Type", "application/vnd.apple.mpegurl")
        return StreamingHttpResponse(r.iter_content(chunk_size=8192), content_type=content_type)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
    

def parse_m3u(request):
    import re, requests
    from django.http import JsonResponse
    url = request.GET.get("url")
    if not url:
        return JsonResponse({"error": "Missing url"}, status=400)
    try:
        r = requests.get(url, timeout=10)
        text = r.text
        channels = []
        entries = re.split(r'#EXTINF.*?,', text)
        for entry in entries[1:]:
            lines = entry.strip().splitlines()
            if len(lines) >= 1:
                name = lines[0].strip()
                next_line = lines[1] if len(lines) > 1 else None
                if next_line and next_line.startswith("http"):
                    channels.append({"name": name, "url": next_line.strip()})
        if not channels:
            return JsonResponse({"info": "No se detectaron subcanales."})
        return JsonResponse({"channels": channels}, safe=False)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

def streams_by_category(request):
    categories = {}
    for s in Stream.objects.filter(disponible=True):
        cat = s.category_name or "Sin categoría"
        if cat not in categories:
            categories[cat] = []
        categories[cat].append({
            "id": s.id_stream,
            "stream_display_name": s.stream_display_name,
            "stream_source": s.stream_source,
            "stream_icon": s.stream_icon,
            "category_name": s.category_name,
        })
    data = [{"category_name": k, "streams": v} for k, v in categories.items()]
    return JsonResponse(data, safe=False)

def sync_streams_view(request):
    try:
        limit = int(request.GET.get("limit", 300))
        count = sync_streams_from_remote(limit=limit)
        return JsonResponse({"ok": True, "total": count})
    except Exception as e:
        return JsonResponse({"ok": False, "error": str(e)}, status=500)