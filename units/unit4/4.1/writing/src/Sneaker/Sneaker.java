public class Sneaker {
    private String _brand;
    private int _size;

    public Sneaker(String brand, int size) {
        _brand = brand;
        _size = size;
    }

    public String toString() {
        return _brand + " (size " + _size + ")";
    }
}
