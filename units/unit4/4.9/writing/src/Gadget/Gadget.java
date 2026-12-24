public class Gadget {
    private String _name;
    private Version _version;

    public Gadget(String name, Version version) {
        _name = name;
        _version = new Version(version.getMajor(), version.getMinor(), version.getPatch());
    }

    public String toString() {
        return _name + " v" + _version;
    }

    public String getName() {
        return _name;
    }

    public Version getVersion() {
        return new Version(_version.getMajor(), _version.getMinor(), _version.getPatch());
    }

    public void setVersion(Version version) {
        _version = new Version(version.getMajor(), version.getMinor(), version.getPatch());
    }
}
