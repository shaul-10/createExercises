public class Upgrade {
    private String _app;
    private Version _from;
    private Version _to;

    public Upgrade(String app, int fromMajor, int fromMinor, int fromPatch, int toMajor, int toMinor, int toPatch) {
        _app = app;
        _from = new Version(fromMajor, fromMinor, fromPatch);
        _to = new Version(toMajor, toMinor, toPatch);
    }

    public String toString() {
        return _app + ": " + _from + " -> " + _to;
    }

    public String getApp() {
        return _app;
    }

    public Version getFrom() {
        return new Version(_from.getMajor(), _from.getMinor(), _from.getPatch());
    }

    public Version getTo() {
        return new Version(_to.getMajor(), _to.getMinor(), _to.getPatch());
    }
}
