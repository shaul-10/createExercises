import java.util.ArrayList;
import java.util.List;

/** Stand-in for java.util.Random used only for verification. Every nextInt(n) call returns
 *  a chosen value; advance() moves to the next combination (odometer), so running the code
 *  until advance() returns false goes over every possible sequence of values. */
public class Random {
    private static final List<Integer> choice = new ArrayList<>();
    private static final List<Integer> bound = new ArrayList<>();
    private static int pos = 0;

    public Random() {
    }

    public int nextInt(int n) {
        if (n <= 0) {
            throw new IllegalArgumentException("bound must be positive");
        }
        if (pos < choice.size()) {
            bound.set(pos, n);
            return choice.get(pos++);
        }
        choice.add(0);
        bound.add(n);
        pos++;
        return 0;
    }

    public int nextInt() {
        throw new RuntimeException("nextInt() without a bound is not enumerable");
    }

    public static void reset() {
        pos = 0;
    }

    public static String trace() {
        return choice.subList(0, pos).toString();
    }

    public static boolean advance() {
        while (choice.size() > pos) {
            choice.remove(choice.size() - 1);
            bound.remove(bound.size() - 1);
        }
        for (int i = choice.size() - 1; i >= 0; i--) {
            if (choice.get(i) + 1 < bound.get(i)) {
                choice.set(i, choice.get(i) + 1);
                while (choice.size() > i + 1) {
                    choice.remove(choice.size() - 1);
                    bound.remove(bound.size() - 1);
                }
                return true;
            }
        }
        return false;
    }

    /** Force a fixed sequence (used to produce a chosen sample run). */
    public static void force(int[] values) {
        choice.clear();
        bound.clear();
        for (int v : values) {
            choice.add(v);
            bound.add(Integer.MAX_VALUE);
        }
        pos = 0;
    }
}
