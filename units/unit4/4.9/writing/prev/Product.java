public class Product {
    public static final int MIN_STOCK = 0;
    public static final int MAX_STOCK = 500;
    public static final int DEF_STOCK = 10;

    private String _name;
    private Money _price;
    private int _stock;

    public Product(String name, int shekels, int agorot, int stock) {
        _name = name;
        _price = new Money(shekels, agorot);
        if (stock >= MIN_STOCK && stock <= MAX_STOCK) {
            _stock = stock;
        } else {
            _stock = DEF_STOCK;
        }
    }

    public String toString() {
        return _name + " " + _price + " (stock " + _stock + ")";
    }

    public String getName() {
        return _name;
    }

    public Money getPrice() {
        return new Money(_price);
    }

    public int getStock() {
        return _stock;
    }
}
