from unittest.mock import patch

from django.test import SimpleTestCase

from app.services.ghost_tracks_service import scan_playlist_for_ghost_tracks


class GhostTracksServiceSecurityTests(SimpleTestCase):
  @patch("app.services.ghost_tracks_service.get_playlist_tracks_with_market")
  def test_scan_error_does_not_expose_upstream_details(self, get_tracks):
    get_tracks.side_effect = RuntimeError("secret upstream response")

    result = scan_playlist_for_ghost_tracks("token", "A" * 22, "Playlist", "CO")

    self.assertEqual(result["error"], "Unable to scan playlist")
    self.assertNotIn("secret", result["error"])

  @patch("app.services.ghost_tracks_service.get_playlist_tracks_with_market")
  def test_scan_finds_ghost_tracks_in_the_item_field(self, get_tracks):
    get_tracks.return_value = [
      {"item": {"id": "1", "uri": "spotify:track:1", "name": "Gone", "is_playable": False}},
      {"item": {"id": "2", "uri": "spotify:track:2", "name": "Here", "is_playable": True}},
      {"item": {"id": "3", "uri": "spotify:episode:3", "name": "Talk", "is_playable": False}},
    ]

    result = scan_playlist_for_ghost_tracks("token", "A" * 22, "Playlist", "CO")

    self.assertIn("spotify:track:1", str(result))
    self.assertNotIn("spotify:track:2", str(result))
    self.assertNotIn("spotify:episode:3", str(result))
