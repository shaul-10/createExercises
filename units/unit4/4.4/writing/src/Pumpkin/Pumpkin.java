public class Pumpkin {
    private int _weight;

    public Pumpkin(int weight) {
        _weight = weight;
    }

    public boolean heavier(Pumpkin other) {
        return _weight > other._weight;
    }

    public boolean atLeastAsHeavy(Pumpkin other) {
        return !other.heavier(this);
    }
}
