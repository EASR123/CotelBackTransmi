# stream/sync.py
from .models import Stream
from .xtream import list_streams_by_category

def sync_streams_from_remote(limit=300):
    print("🔄 Sincronizando streams desde Xtream Codes...")
    remote_streams = list_streams_by_category(limit=limit)
    if not remote_streams:
        print("⚠️ No se recibieron datos del servidor Xtream.")
        return 0

    count = 0
    for cat in remote_streams:
        cat_id = cat["category_id"]
        cat_name = cat["category_name"]
        for s in cat["streams"]:
            obj, created = Stream.objects.update_or_create(
                id_stream=int(s["id"]),
                defaults={
                    "stream_display_name": s["stream_display_name"],
                    "stream_source": s["stream_source"],
                    "stream_icon": s.get("stream_icon"),
                    "category_id": cat_id,
                    "category_name": cat_name,
                    "type": "live",
                    "sincronizado": True,
                },
            )
            count += 1
    print(f"[SYNC] ✅ Streams sincronizados: {count}")
    return count
