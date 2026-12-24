public class Firmware {
    private String _device;
    private Version _version;

    public Firmware(String device, int major, int minor, int patch) {
        _device = device;
        _version = new Version(major, minor, patch);
    }

    public String toString() {
        return _device + " " + _version;
    }

    public boolean equals(Firmware other) {
        return _device.equals(other._device) && _version.equals(other._version);
    }

    public boolean newerThan(Firmware other) {
        return _version.isNewerThan(other._version);
    }

    public boolean olderThan(Firmware other) {
        return other.newerThan(this);
    }
}
