public class RaceResult {
    private String _runner;
    private int _minutes;
    private int _seconds;

    public RaceResult(String runner, int minutes, int seconds) {
        _runner = runner;
        _minutes = minutes;
        _seconds = seconds;
    }

    public String toString() {
        return _runner + " " + _minutes + ":" + (_seconds < 10 ? "0" : "") + _seconds;
    }
}
