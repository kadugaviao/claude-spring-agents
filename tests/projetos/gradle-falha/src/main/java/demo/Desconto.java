package demo;

public class Desconto {

    public static int aplicar(int preco, int pct) {
        return preco - pct / 100 * preco;
    }

    public static int parcela(int preco, int vezes) {
        return preco / vezes;
    }
}
