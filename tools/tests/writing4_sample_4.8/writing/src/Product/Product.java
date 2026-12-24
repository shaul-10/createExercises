public class Product {
    private String _name;
    private Money _price;

    public Product(String name, int shekels, int agorot) {
        _name = name;
        _price = new Money(shekels, agorot);
    }

    public String toString() {
        return _name + ": " + _price;
    }

    public Money getPrice() {
        return new Money(_price);
    }
}
