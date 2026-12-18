public class PriceTag {
    public static final double MIN_PRICE = 1.0;
    public static final double MAX_PRICE = 1000.0;
    public static final double DEF_PRICE = 10.0;

    private double _price;
    private double _salePrice;

    public PriceTag(double price, double salePrice) {
        if (validPrice(price)) {
            _price = price;
        } else {
            _price = DEF_PRICE;
        }
        if (validSalePrice(salePrice)) {
            _salePrice = salePrice;
        } else {
            _salePrice = _price;
        }
    }

    public double getPrice() {
        return _price;
    }

    public double getSalePrice() {
        return _salePrice;
    }

    public void setPrice(double price) {
        if (validPrice(price) && price >= _salePrice) {
            _price = price;
        }
    }

    public void setSalePrice(double salePrice) {
        if (validSalePrice(salePrice)) {
            _salePrice = salePrice;
        }
    }

    public String toString() {
        return _price + " -> " + _salePrice;
    }

    private boolean validPrice(double price) {
        if (price >= MIN_PRICE && price <= MAX_PRICE) {
            return true;
        } else {
            return false;
        }
    }

    private boolean validSalePrice(double salePrice) {
        if (salePrice >= MIN_PRICE && salePrice <= _price) {
            return true;
        } else {
            return false;
        }
    }
}
