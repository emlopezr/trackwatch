import { apiFetch } from "../api";
import SpotifyArtistResponse from "../../types/spotify/SpotifyArtistResponse";
import TrackWatchArtist from "../../types/trackwatch/TrackWatchArtist";

const MAX_CONCURRENT_REQUESTS = 5;

const artistCache: { [artistId: string]: SpotifyArtistResponse } = {};

const fetchSingleArtist = async (
    artistId: string
): Promise<SpotifyArtistResponse | null> => {
    const response = await apiFetch(`/spotify/artists/${artistId}`);
    if (!response.ok) return null;
    return response.json();
};

const runWithConcurrency = async <T>(
    tasks: (() => Promise<T>)[],
    maxConcurrent: number
): Promise<T[]> => {
    const results: T[] = new Array(tasks.length);
    let index = 0;

    const worker = async () => {
        while (true) {
            const taskIndex = index++;
            if (taskIndex >= tasks.length) break;
            results[taskIndex] = await tasks[taskIndex]();
        }
    };

    await Promise.all(Array.from({ length: maxConcurrent }, () => worker()));
    return results;
};

export const batchGetArtists = async (
    artists: TrackWatchArtist[]
): Promise<SpotifyArtistResponse[]> => {
    try {
        const allArtistIds = artists.map((artist) => artist.id);
        const idsToFetch = allArtistIds.filter((id) => !artistCache[id]);

        const tasks = idsToFetch.map((id) => async () => {
            const artist = await fetchSingleArtist(id);
            if (artist) artistCache[artist.id] = artist;
            return artist;
        });

        await runWithConcurrency(tasks, MAX_CONCURRENT_REQUESTS);

        return allArtistIds.map((id) => artistCache[id]).filter(Boolean);
    } catch {
        console.error("Error fetching artists");
        return [];
    }
};
