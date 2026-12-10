import java.io.*;
import java.nio.file.*;
import java.util.*;

/** Runs a solution class with input lines. The stream returns one line per read, like a
 *  user typing, so a new Scanner in every method call works (like check in the slides).
 *  Default mode echoes each line to stdout when it is read, so the transcript looks like
 *  the console (prompt and typed value on the same line). Mode "noecho" does not echo.
 *  Usage: java Run ClassName input.txt [noecho] */
public class Run {
    static class LineIn extends InputStream {
        private final Deque<byte[]> lines = new ArrayDeque<>();
        private final boolean echo;
        private byte[] cur = null;
        private int pos = 0;
        LineIn(List<String> input, boolean echo) {
            this.echo = echo;
            for (String s : input) {
                lines.add((s + "\n").getBytes());
            }
        }
        private boolean ensure() {
            if (cur != null && pos < cur.length) {
                return true;
            }
            if (lines.isEmpty()) {
                return false;
            }
            cur = lines.poll();
            pos = 0;
            if (echo) {
                System.out.print(new String(cur));
                System.out.flush();
            }
            return true;
        }
        @Override public int read() {
            if (!ensure()) {
                return -1;
            }
            return cur[pos++] & 0xff;
        }
        @Override public int read(byte[] b, int off, int len) {
            if (!ensure()) {
                return -1;
            }
            int n = Math.min(len, cur.length - pos);
            System.arraycopy(cur, pos, b, off, n);
            pos += n;
            return n;
        }
        @Override public int available() {
            return (cur != null) ? cur.length - pos : 0;
        }
    }

    public static void main(String [] args) throws Exception {
        List<String> input = Files.readAllLines(Paths.get(args[1]));
        boolean echo = !(args.length > 2 && args[2].equals("noecho"));
        System.setIn(new LineIn(input, echo));
        Class.forName(args[0]).getMethod("main", String[].class).invoke(null, (Object) new String[0]);
    }
}
