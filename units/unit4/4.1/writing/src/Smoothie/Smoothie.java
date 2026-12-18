public class Smoothie {
    private String _fruit;
    private int _volume;
    private double _price;

    public Smoothie(String fruit, int volume, double price) {
        _fruit = fruit;
        _volume = volume;
        _price = price;
    }

    public String toString() {
        return _fruit + " " + _volume + " ml - " + _price + " NIS";
    }
}
