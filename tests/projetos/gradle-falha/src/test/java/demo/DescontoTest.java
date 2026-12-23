package demo;

import static org.junit.jupiter.api.Assertions.*;

import org.junit.jupiter.api.Disabled;
import org.junit.jupiter.api.Test;

class DescontoTest {

    @Test
    void dezPorCento() {
        assertEquals(90, Desconto.aplicar(100, 10));
    }

    @Test
    void semDesconto() {
        assertEquals(100, Desconto.aplicar(100, 0));
    }

    @Test
    void parcelaZeroDevolveOPreco() {
        assertEquals(100, Desconto.parcela(100, 0));
    }

    @Disabled("futuro")
    @Test
    void cupom() {
        fail();
    }
}
