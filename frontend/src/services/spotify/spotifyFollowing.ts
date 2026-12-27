import { apiFetch } from "../api";

const updateFollowedArtist = async (
    method: "PUT" | "DELETE",
    artistId: string
): Promise<void> => {
    const params = new URLSearchParams({ uris: `spotify:artist:${artistId}` });

    const response = await apiFetch(`/spotify/me/library?${params.toString()}`, { method });

    if (!response.ok) {
        throw new Error(`Failed to update followed artist: ${response.status}`);
    }
};

export const followArtistOnSpotify = (artistId: string): Promise<void> =>
    updateFollowedArtist("PUT", artistId);

export const unfollowArtistOnSpotify = (artistId: string): Promise<void> =>
    updateFollowedArtist("DELETE", artistId);
