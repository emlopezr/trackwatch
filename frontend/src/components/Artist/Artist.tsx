import SpotifyArtistResponse from "../../types/spotify/SpotifyArtistResponse";
import unlike from '../../assets/svg/delete.svg';
import like from '../../assets/svg/follow.svg';
import blank from '../../assets/png/blank.png';
import Tag from "../Tag/Tag";
import './Artist.css';
import { useState } from "react";
import Spinner from "../Spinner/Spinner";

interface ArtistProps {
  data: SpotifyArtistResponse;
  isFollowed: boolean;
  onFollow: () => void;
  onUnfollow: () => void;
}

const Artist = ({ data, isFollowed, onFollow, onUnfollow }: ArtistProps) => {

  const [isLoading, setIsLoading] = useState<boolean>(false);

  const handleClick = async () => {
    setIsLoading(true);
    try {
      await (isFollowed ? onUnfollow() : onFollow());
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="artist">
      <div className="artist__content">
        <a href={data.external_urls.spotify} target="_blank" rel="noreferrer">
          <img
            src={data.images[0]?.url || blank}
            alt={data.name}
            className="artist__image"
          />
        </a>
        <div className="artist__info">
          <a href={data.external_urls.spotify} target="_blank" rel="noreferrer">
            <h3 className="artist__name">{data.name}</h3>
          </a>
          <div className="artist__tags">
            {data.genres.slice(0, 3).map((genre, index) => (
              <Tag key={index} text={genre} />
            ))}
          </div>
        </div>
      </div>

      <button
        onClick={handleClick}
        className={`artist__button artist__button--${isFollowed ? 'unfollow' : 'follow'}`}
        disabled={isLoading}
      >
        {isLoading ? (
          <div className="artist__button-spinner">
            <Spinner />
          </div>
        ) : (
          <img
            src={isFollowed ? unlike : like}
            alt={isFollowed ? 'Unfollow' : 'Follow'}
            className="artist__icon icon-white"
          />
        )}
      </button>
    </div>
  );
};

export default Artist;
