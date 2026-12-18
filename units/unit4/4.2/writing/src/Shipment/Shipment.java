public class Shipment {
    public static final int MIN_WEIGHT = 1;
    public static final int MAX_WEIGHT = 20000;
    public static final int DEF_WEIGHT = 500;

    private int _weight;
    private boolean _express;

    public Shipment(int weight, boolean express) {
        if (validWeight(weight)) {
            _weight = weight;
        } else {
            _weight = DEF_WEIGHT;
        }
        _express = express;
    }

    public int getWeight() {
        return _weight;
    }

    public boolean isExpress() {
        return _express;
    }

    public void setWeight(int weight) {
        if (validWeight(weight)) {
            _weight = weight;
        }
    }

    public void setExpress(boolean express) {
        _express = express;
    }

    private boolean validWeight(int weight) {
        if (weight >= MIN_WEIGHT && weight <= MAX_WEIGHT) {
            return true;
        } else {
            return false;
        }
    }
}
