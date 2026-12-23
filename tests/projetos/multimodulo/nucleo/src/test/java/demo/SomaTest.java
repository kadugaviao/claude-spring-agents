package demo;

import static org.junit.jupiter.api.Assertions.*;

import org.junit.jupiter.api.Disabled;
import org.junit.jupiter.api.Test;

class SomaTest {

    @Test
    void positivos() {
        assertEquals(3, Soma.somar(1, 2));
    }

    @Test
    void negativos() {
        assertEquals(-3, Soma.somar(-1, -2));
    }
}
