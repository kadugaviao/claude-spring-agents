package demo;

public class Desconto {

    public static int aplicar(int preco, int pct) {
        return preco - preco * pct / 100;
    }
}
