package demo;

import static org.junit.jupiter.api.Assertions.*;

import org.junit.jupiter.api.Disabled;
import org.junit.jupiter.api.Test;

class MediaTest {

    @Test
    void iguais() {
        assertEquals(4, Media.media(4, 4));
    }

    @Test
    void zeros() {
        assertEquals(0, Media.media(0, 0));
    }

    @Disabled("futuro")
    @Test
    void arredonda() {
        fail();
    }
}
