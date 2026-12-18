public class RadioStation {
    public static final double MIN_FREQUENCY = 87.5;
    public static final double MAX_FREQUENCY = 108.0;
    public static final double DEF_FREQUENCY = 88.0;

    private String _name;
    private double _frequency;

    public RadioStation(String name, double frequency) {
        _name = name;
        if (validFrequency(frequency)) {
            _frequency = frequency;
        } else {
            _frequency = DEF_FREQUENCY;
        }
    }

    public String getName() {
        return _name;
    }

    public double getFrequency() {
        return _frequency;
    }

    public void setName(String name) {
        _name = name;
    }

    public void setFrequency(double frequency) {
        if (validFrequency(frequency)) {
            _frequency = frequency;
        }
    }

    private boolean validFrequency(double frequency) {
        if (frequency >= MIN_FREQUENCY && frequency <= MAX_FREQUENCY) {
            return true;
        } else {
            return false;
        }
    }
}
