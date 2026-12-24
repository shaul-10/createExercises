public class Gadget {
    private String _name;
    private Version _version;

    public Gadget(String name, Version version) {
        _name = name;
        _version = version;
    }

    public String toString() {
        return _name + " v" + _version;
    }

    public String getName() {
        return _name;
    }
}
