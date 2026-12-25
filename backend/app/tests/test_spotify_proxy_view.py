from types import SimpleNamespace
from unittest.mock import Mock, patch

from django.test import RequestFactory, SimpleTestCase

from app.views.spotify_proxy_view import spotify_library


class SpotifyLibraryViewTests(SimpleTestCase):
  @patch("app.views.spotify_proxy_view.spotify_api_raw_request")
  @patch("app.views.spotify_proxy_view.get_session_user")
  def test_forwards_only_the_uris(self, get_session_user, spotify_request):
    get_session_user.return_value = SimpleNamespace(current_access_token="access-token")
    spotify_request.return_value = Mock(status_code=200, content=b"", headers={})
    request = RequestFactory().put("/spotify/me/library?uris=spotify:artist:1&other=2")

    response = spotify_library(request)

    self.assertEqual(response.status_code, 200)
    spotify_request.assert_called_once_with(
      method="PUT",
      endpoint="/me/library",
      token="access-token",
      params={"uris": "spotify:artist:1"},
    )
