public class Garage {
    public static final int MIN_CAPACITY = 1;
    public static final int DEF_CAPACITY = 50;
    public static final int MIN_CARS = 0;
    public static final int DEF_CARS = 0;

    private int _capacity;
    private int _cars;

    public Garage(int capacity, int cars) {
        if (capacity >= MIN_CAPACITY) {
            _capacity = capacity;
        } else {
            _capacity = DEF_CAPACITY;
        }
        if (cars >= MIN_CARS && cars <= _capacity) {
            _cars = cars;
        } else {
            _cars = DEF_CARS;
        }
    }

    public int getCars() {
        return _cars;
    }

    public int freeSpots() {
        return _capacity - _cars;
    }

    public boolean isFull() {
        return freeSpots() == 0;
    }

    public void enter() {
        enter(1);
    }

    public void enter(int cars) {
        if (cars > 0) {
            if (cars <= freeSpots()) {
                _cars = _cars + cars;
            } else {
                _cars = _capacity;
            }
        }
    }

    public void leave(int cars) {
        if (cars > 0) {
            if (cars <= _cars) {
                _cars = _cars - cars;
            } else {
                _cars = MIN_CARS;
            }
        }
    }

    public String toString() {
        return _cars + "/" + _capacity + " cars";
    }
}
