from unittest.mock import Mock, patch

from django.test import SimpleTestCase

from app.clients.spotify.spotify_follow_api_client import follow_artist, unfollow_artist


@patch("app.clients.spotify.spotify_api_client.requests.request")
class FollowArtistTests(SimpleTestCase):
  def assert_library_request(self, request, method):
    args, kwargs = request.call_args
    self.assertEqual(args, (method, "https://api.spotify.com/v1/me/library"))
    self.assertEqual(kwargs["params"], {"uris": "spotify:artist:artist-id"})

  def test_follow_and_unfollow_use_the_library_and_accept_an_empty_body(self, request):
    request.return_value = Mock(status_code=200, content=b"")
    request.return_value.json.side_effect = ValueError("empty body")

    follow_artist("access-token", "artist-id")
    self.assert_library_request(request, "PUT")

    unfollow_artist("access-token", "artist-id")
    self.assert_library_request(request, "DELETE")
