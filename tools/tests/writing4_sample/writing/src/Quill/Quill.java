public class Quill {
    private String _ink;
    private char _nib;

    public Quill(String ink, char nib) {
        _ink = ink;
        _nib = nib;
    }

    public String toString() {
        return "Quill [" + _nib + "] \"" + _ink + "\"";
    }
}
