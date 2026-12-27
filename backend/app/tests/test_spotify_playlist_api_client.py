from types import SimpleNamespace
from unittest.mock import call, patch

from django.test import SimpleTestCase

from app.clients.spotify.spotify_playlist_api_client import (
  create_playlist,
  filter_saved_tracks,
  map_response_to_track_uris,
  remove_tracks_from_playlist,
)


class FilterSavedTracksTests(SimpleTestCase):
  def test_filter_saved_tracks_chunks_library_contains_requests_at_40_uris(self):
    user = SimpleNamespace(current_access_token="access-token")
    uris = [f"spotify:track:{index}" for index in range(41)]

    with patch(
      "app.clients.spotify.spotify_playlist_api_client.spotify_api_request",
      side_effect=[[False] * 40, [False]],
    ) as spotify_api_request:
      filtered_uris = filter_saved_tracks(user, uris)

    self.assertEqual(filtered_uris, uris)
    self.assertEqual(spotify_api_request.call_count, 2)
    spotify_api_request.assert_has_calls([
      call(
        method="GET",
        endpoint="/me/library/contains",
        token="access-token",
        params={"uris": ",".join(uris[:40])},
      ),
      call(
        method="GET",
        endpoint="/me/library/contains",
        token="access-token",
        params={"uris": uris[40]},
      ),
    ])

  def test_filter_saved_tracks_removes_uris_already_saved_by_user(self):
    user = SimpleNamespace(current_access_token="access-token")
    uris = ["spotify:track:1", "spotify:track:2", "spotify:track:3"]

    with patch(
      "app.clients.spotify.spotify_playlist_api_client.spotify_api_request",
      return_value=[False, True, False],
    ):
      filtered_uris = filter_saved_tracks(user, uris)

    self.assertEqual(filtered_uris, ["spotify:track:1", "spotify:track:3"])


@patch("app.clients.spotify.spotify_playlist_api_client.spotify_api_request")
class PlaylistRequestTests(SimpleTestCase):
  def test_create_playlist_uses_the_current_user_endpoint(self, spotify_api_request):
    spotify_api_request.return_value = {"id": "playlist-id"}
    user = SimpleNamespace(id="user-id", current_access_token="access-token")

    self.assertEqual(create_playlist(user, "Name", "Description", True), "playlist-id")

    spotify_api_request.assert_called_once_with(
      method="POST",
      endpoint="/me/playlists",
      token="access-token",
      json_data={"name": "Name", "description": "Description", "public": True},
    )

  def test_remove_tracks_sends_the_items_field(self, spotify_api_request):
    remove_tracks_from_playlist("access-token", "playlist-id", ["spotify:track:1"])

    spotify_api_request.assert_called_once_with(
      method="DELETE",
      endpoint="/playlists/playlist-id/items",
      token="access-token",
      json_data={"items": [{"uri": "spotify:track:1"}]},
    )


class PlaylistItemMappingTests(SimpleTestCase):
  def test_reads_the_item_field_and_the_older_track_field(self):
    response = {"items": [
      {"item": {"uri": "spotify:track:1"}},
      {"track": {"uri": "spotify:track:2"}},
      {"item": None},
      None,
    ]}

    self.assertEqual(
      map_response_to_track_uris(response),
      ["spotify:track:1", "spotify:track:2"],
    )
