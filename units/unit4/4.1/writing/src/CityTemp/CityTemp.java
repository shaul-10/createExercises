public class CityTemp {
    private String _city;
    private int _celsius;

    public CityTemp(String city, int celsius) {
        _city = city;
        _celsius = celsius;
    }

    public String toString() {
        return _city + ": " + _celsius + "C / " + (_celsius * 9 / 5 + 32) + "F";
    }
}
