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
        if (validStock(stock)) {
            _stock = stock;
        } else {
            _stock = DEF_STOCK;
        }
    }

    public Product(String name, Money price, int stock) {
        this(name, price.getShekels(), price.getAgorot(), stock);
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

    public void setName(String name) {
        _name = name;
    }

    public void setPrice(Money price) {
        _price = new Money(price);
    }

    public void setStock(int stock) {
        if (validStock(stock)) {
            _stock = stock;
        }
    }

    private boolean validStock(int stock) {
        return stock >= MIN_STOCK && stock <= MAX_STOCK;
    }

    public boolean equals(Product other) {
        return _name.equals(other._name) && _price.equals(other._price) && _stock == other._stock;
    }

    public boolean cheaper(Product other) {
        return _price.cheaper(other._price);
    }

    public boolean moreExpensive(Product other) {
        return other.cheaper(this);
    }

    public Money totalValue() {
        return _price.times(_stock);
    }

    public Product discount(int percent) {
        int total = _price.getShekels() * Money.AGOROT_PER_SHEKEL + _price.getAgorot();
        int newTotal = total * (100 - percent) / 100;
        return new Product(_name, newTotal / Money.AGOROT_PER_SHEKEL, newTotal % Money.AGOROT_PER_SHEKEL, _stock);
    }
}
