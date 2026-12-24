/**
 * Automated tests for the class Voucher, according to the test table of the exercise.
 * Every test prints one line: msg : exp=..., act=... - pass (or - Error).
 */
public class VoucherTester {
    public static void main(String [] args) {
        // constructor
        Voucher v1 = new Voucher("Books4U", new Money(150, 0), new CalDate(30, 12, 2027));
        assertEquals("test #1 toString", "Books4U: 150.00 until 30/12/2027", v1.toString());
        Voucher v2 = new Voucher("Toys", new Money(10, 0), new CalDate(5, 3, 2027));
        assertEquals("test #2 amount MIN_SHEKELS", "10.00", v2.getAmount().toString());
        Voucher v3 = new Voucher("Toys", new Money(9, 99), new CalDate(5, 3, 2027));
        assertEquals("test #3 amount below MIN_SHEKELS", "100.00", v3.getAmount().toString());

        // aliasing in the constructor, each attribute on its own
        Money m = new Money(80, 50);
        CalDate d = new CalDate(15, 6, 2027);
        Voucher v4 = new Voucher("Cafe", m, d);
        m.setShekels(5);
        assertEquals("test #4 constructor aliasing amount", "80.50", v4.getAmount().toString());
        d.setDay(20);
        assertEquals("test #5 constructor aliasing expiry", "15/06/2027", v4.getExpiry().toString());

        // aliasing in the getters
        Money a = v4.getAmount();
        a.setShekels(1);
        assertEquals("test #6 getAmount aliasing", 80, v4.getAmount().getShekels());
        CalDate e = v4.getExpiry();
        e.setMonth(9);
        assertEquals("test #7 getExpiry aliasing", 6, v4.getExpiry().getMonth());

        // setExpiry
        CalDate nd = new CalDate(1, 8, 2027);
        v4.setExpiry(nd);
        assertEquals("test #8 setExpiry", "01/08/2027", v4.getExpiry().toString());
        nd.setDay(25);
        assertEquals("test #9 setExpiry aliasing", 1, v4.getExpiry().getDay());

        // isValidOn
        assertEquals("test #10 isValidOn day before", true, v1.isValidOn(new CalDate(29, 12, 2027)));
        assertEquals("test #11 isValidOn expiry day", true, v1.isValidOn(new CalDate(30, 12, 2027)));
        assertEquals("test #12 isValidOn day after", false, v1.isValidOn(new CalDate(1, 1, 2028)));

        // use
        Voucher v5 = new Voucher("Shoes", new Money(50, 0), new CalDate(1, 1, 2028));
        assertEquals("test #13 use less", true, v5.use(new Money(20, 30)));
        assertEquals("test #14 amount after use", "29.70", v5.getAmount().toString());
        assertEquals("test #15 use more", false, v5.use(new Money(30, 0)));
        assertEquals("test #16 amount unchanged", "29.70", v5.getAmount().toString());
        assertEquals("test #17 use all", true, v5.use(new Money(29, 70)));
        assertEquals("test #18 amount zero", "0.00", v5.getAmount().toString());

        // the first voucher did not change
        assertEquals("test #19 v1 again", "Books4U: 150.00 until 30/12/2027", v1.toString());
    }

    public static void assertEquals(String msg, int exp, int act) {
        System.out.print(msg + " : exp=" + exp + ", act=" + act);
        System.out.println(exp == act ? " - pass" : " - Error");
    }

    public static void assertEquals(String msg, boolean exp, boolean act) {
        System.out.print(msg + " : exp=" + exp + ", act=" + act);
        System.out.println(exp == act ? " - pass" : " - Error");
    }

    public static void assertEquals(String msg, String exp, String act) {
        System.out.print(msg + " : exp=" + exp + ", act=" + act);
        System.out.println(exp.equals(act) ? " - pass" : " - Error");
    }
}
