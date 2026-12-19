public class SeriesEpisode {
    public static final int MIN_NUMBER = 1;
    public static final int MAX_SEASON = 20;
    public static final int MAX_EPISODE = 30;
    public static final int DEF_NUMBER = 1;

    private int _season;
    private int _episode;

    public SeriesEpisode(int season, int episode) {
        if (season >= MIN_NUMBER && season <= MAX_SEASON) {
            _season = season;
        } else {
            _season = DEF_NUMBER;
        }
        if (episode >= MIN_NUMBER && episode <= MAX_EPISODE) {
            _episode = episode;
        } else {
            _episode = DEF_NUMBER;
        }
    }

    public int getSeason() {
        return _season;
    }

    public int getEpisode() {
        return _episode;
    }

    public boolean airsBefore(SeriesEpisode other) {
        return _season < other._season || (_season == other._season && _episode < other._episode);
    }

    public boolean airsAfter(SeriesEpisode other) {
        return other.airsBefore(this);
    }

    public boolean sameSeason(SeriesEpisode other) {
        return _season == other._season;
    }
}
