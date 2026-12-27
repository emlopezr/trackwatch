import './Footer.css';

const Footer = () => {
  return (
    <footer className="footer">
      <p className="footer__text">
        Made with ♥ by <a className="footer__link" href="https://github.com/emlopezr">@emlopezr</a>
      </p>
      <div className="footer__legals">
        <p className="footer__links">
          <a className="footer__link" href="/eula" target="_blank" rel="noopener noreferrer">Terms of Use</a> · {" "}
          <a className="footer__link" href="/privacy" target="_blank" rel="noopener noreferrer">Data Handling</a> · {" "}
          <a className="footer__link" href="https://github.com/emlopezr/trackwatch" target="_blank" rel="noopener noreferrer">
            GitHub
          </a>
        </p>
        <p className="footer__disclaimer">
          TrackWatch is not affiliated with Spotify
        </p>
      </div>
    </footer>
  );
};

export default Footer;
