from flask import Flask, jsonify, Response
import requests
import random
from datetime import datetime
import yaml
from pathlib import Path

app = Flask(__name__)
BASE_DIR = Path('.')
config = {}
with open(BASE_DIR / "config.local.yaml", "r") as f:
    config.update(yaml.safe_load(f) or {})
immmich_cfg = config.get("immmich", {})
api_key = immmich_cfg.get("api_key")

@app.route('/immich/thumb/<uuid:asset_id>')
def immich_thumb(asset_id):
    r = requests.get(
        f'http://192.168.1.99:2283/api/assets/{asset_id}/thumbnail',
        params={"size": "preview"},
        headers={"x-api-key": api_key},
        timeout=10,
    )
    return Response(r.content, status=r.status_code,
                    content_type=r.headers.get("Content-Type"))

@app.route('/immich/random')
def immich_random():
    album_ids = ["e8fdcfb1-a176-488d-8e49-780bf86f94b8", "29411dfa-9479-4a04-b2c6-e6161a8beb58"]
    all_assets = []

    headers = {"x-api-key": api_key}

    r = requests.post(
        'http://192.168.1.99:2283/api/search/random',
        json={"type": "IMAGE", "count": 10, "albumIds": [album_ids[0]]},
        headers=headers
    )

    print("REQUEST 1 STATUS:", r.status_code)
    print("REQUEST 1 RESPONSE:", r.text[:3000])

    r.raise_for_status()
    data = r.json()

    print("REQUEST 1 ASSETS:", len(data) if isinstance(data, list) else type(data))

    if data:
        all_assets.extend(data)

    r = requests.post(
        'http://192.168.1.99:2283/api/search/random',
        json={"type": "IMAGE", "count": 1, "albumIds": [album_ids[1]]},
        headers=headers
    )

    print("REQUEST 2 STATUS:", r.status_code)
    print("REQUEST 2 RESPONSE:", r.text[:3000])

    r.raise_for_status()
    data = r.json()

    print("REQUEST 2 ASSETS:", len(data) if isinstance(data, list) else type(data))

    if data:
        all_assets.extend(data)

    if not all_assets:
        return jsonify({"error": "No assets found in the specified albums"}), 404

    selected_asset = random.choice(all_assets)
    date = selected_asset.get("fileCreatedAt", "")[:10]

    return jsonify({"id": selected_asset["id"], "date": date})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8085, debug=False)