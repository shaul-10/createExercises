public class Planet {
    private String _name;
    private double _distance;
    private int _moons;

    public Planet(String name, double distance, int moons) {
        _name = name;
        _distance = distance;
        _moons = moons;
    }

    public String toString() {
        return _name + ": " + _distance + " million km, " + _moons + " moons";
    }
}
