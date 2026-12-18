public class Puppy {
    private String _name;
    private int _months;

    public Puppy(String name, int months) {
        _name = name;
        _months = months;
    }

    public boolean older(Puppy other) {
        return _months > other._months;
    }

    public boolean younger(Puppy other) {
        return other.older(this);
    }

    public boolean sameAge(Puppy other) {
        return !older(other) && !younger(other);
    }
}
