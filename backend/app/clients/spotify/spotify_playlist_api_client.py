from .spotify_api_client import spotify_api_request
from app.exceptions import InternalServerErrorException, ErrorCode, CustomException
import time

LIBRARY_CONTAINS_MAX_URIS = 40

def add_tracks_to_playlist(user, playlist_id, track_uris):
  body = {"uris": track_uris}
  try:
    response = spotify_api_request(
      method="POST",
      endpoint=f"/playlists/{playlist_id}/items",
      token=user.current_access_token,
      json_data=body
    )
    return response
  except CustomException:
    raise
  except Exception as e:
    raise InternalServerErrorException(ErrorCode.UNHANDLED_EXCEPTION, str(e))

def get_playlist_tracks(user, playlist_id):
  track_uris = []
  offset = 0
  limit = 100
  try:
    while True:
      response = spotify_api_request(
        method="GET",
        endpoint=f"/playlists/{playlist_id}/items",
        token=user.current_access_token,
        params={"limit": limit, "offset": offset}
      )
      uris = map_response_to_track_uris(response)
      track_uris.extend(uris)
      offset += limit
      total = response.get("total", 0)
      if offset >= total:
        break
    return track_uris
  except CustomException:
    raise
  except Exception as e:
    raise InternalServerErrorException(ErrorCode.UNHANDLED_EXCEPTION, str(e))

def filter_saved_tracks(user, uris):
  filtered_uris = []

  try:
    for i in range(0, len(uris), LIBRARY_CONTAINS_MAX_URIS):
      chunk = uris[i:i+LIBRARY_CONTAINS_MAX_URIS]
      uris_param = ",".join(chunk)

      response = spotify_api_request(
        method="GET",
        endpoint="/me/library/contains",
        token=user.current_access_token,
        params={"uris": uris_param}
      )
      saved_statuses = response

      for idx, uri in enumerate(chunk):
        if not saved_statuses[idx]:
          filtered_uris.append(uri)

    return filtered_uris
  except CustomException:
    raise
  except Exception as e:
    raise InternalServerErrorException(ErrorCode.UNHANDLED_EXCEPTION, str(e))

def create_playlist(user, name, description, is_public):
  body = {
    "name": name,
    "description": description,
    "public": is_public
  }
  try:
    response = spotify_api_request(
      method="POST",
      endpoint="/me/playlists",
      token=user.current_access_token,
      json_data=body
    )
    return response["id"]
  except CustomException:
    raise
  except Exception as e:
    raise InternalServerErrorException(ErrorCode.UNHANDLED_EXCEPTION, str(e))

def check_playlist_exists_with_retries(user, max_retries=5, delay_s=0.5):
  for _ in range(max_retries):
    if check_playlist_exists(user):
      return True
    time.sleep(delay_s)
  return False

def check_playlist_exists(user):
  user_playlist_id = user.playlist_id
  offset = 0
  limit = 50
  all_playlists = []
  try:
    while True:
      response = spotify_api_request(
        method="GET",
        endpoint="/me/playlists",
        token=user.current_access_token,
        params={"limit": limit, "offset": offset}
      )
      items = response.get("items", [])
      collect_playlist_items(items, all_playlists)
      playlist_ids = [pl["id"] for pl in items if isinstance(pl, dict)]
      if user_playlist_id in playlist_ids:
        return True
      offset += limit
      total = response.get("total", 0)
      if offset >= total:
        break
    return False
  except CustomException:
    raise
  except Exception as e:
    raise InternalServerErrorException(ErrorCode.UNHANDLED_EXCEPTION, str(e))

def update_playlist_cover(user, playlist_id, image_base64):
  try:
    spotify_api_request(
      method="PUT",
      endpoint=f"/playlists/{playlist_id}/images",
      token=user.current_access_token,
      data=image_base64,
      headers={"Content-Type": "image/jpeg"}
    )
  except CustomException:
    raise
  except Exception as e:
    print(f"Error updating playlist cover: {e}")
    # raise InternalServerErrorException(ErrorCode.UNHANDLED_EXCEPTION, str(e))

def collect_playlist_items(items, all_playlists):
  for playlist in items:
    if isinstance(playlist, dict):
      all_playlists.append({
        "id": playlist.get("id"),
        "name": playlist.get("name")
      })

def get_playlist_item_track(item):
  # Spotify renamed "track" to "item"; the old name is still sent to some apps.
  if not isinstance(item, dict):
    return None
  return item.get("item") or item.get("track")

def map_response_to_track_uris(response):
  items = response.get("items", [])
  uris = []
  for item in items:
    track = get_playlist_item_track(item)
    if track and track.get("uri"):
      uris.append(track["uri"])
  return uris


def get_user_playlists(token):
  playlists = []
  offset = 0
  limit = 50

  try:
    while True:
      response = spotify_api_request(
        method="GET",
        endpoint="/me/playlists",
        token=token,
        params={"limit": limit, "offset": offset}
      )
      items = response.get("items", [])
      for playlist in items:
        if isinstance(playlist, dict):
          playlists.append({
            "id": playlist.get("id"),
            "name": playlist.get("name"),
            "images": playlist.get("images", []),
            "tracks": playlist.get("items", {}),
            "owner": playlist.get("owner", {})
          })
      offset += limit
      total = response.get("total", 0)
      if offset >= total:
        break
    return playlists
  except CustomException:
    raise
  except Exception as e:
    raise InternalServerErrorException(ErrorCode.UNHANDLED_EXCEPTION, str(e))


def get_playlist_tracks_with_market(token, playlist_id, market):
  tracks = []
  offset = 0
  limit = 50

  try:
    while True:
      response = spotify_api_request(
        method="GET",
        endpoint=f"/playlists/{playlist_id}/items",
        token=token,
        params={"limit": limit, "offset": offset, "market": market}
      )
      items = response.get("items", [])
      tracks.extend(items)
      offset += limit
      total = response.get("total", 0)
      if offset >= total:
        break
    return tracks
  except CustomException:
    raise
  except Exception as e:
    raise InternalServerErrorException(ErrorCode.UNHANDLED_EXCEPTION, str(e))


def remove_tracks_from_playlist(token, playlist_id, track_uris):
  body = {
    "items": [{"uri": uri} for uri in track_uris]
  }

  try:
    response = spotify_api_request(
      method="DELETE",
      endpoint=f"/playlists/{playlist_id}/items",
      token=token,
      json_data=body
    )
    return response
  except CustomException:
    raise
  except Exception as e:
    raise InternalServerErrorException(ErrorCode.UNHANDLED_EXCEPTION, str(e))
