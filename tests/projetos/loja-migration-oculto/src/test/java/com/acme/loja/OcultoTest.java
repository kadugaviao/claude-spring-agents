package com.acme.loja;

import static org.assertj.core.api.Assertions.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import java.util.*;
import java.util.concurrent.*;
import org.junit.jupiter.api.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.testcontainers.service.connection.ServiceConnection;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.web.servlet.*;
import org.springframework.test.web.servlet.setup.MockMvcBuilders;
import org.springframework.web.context.WebApplicationContext;
import org.testcontainers.junit.jupiter.*;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.postgresql.PostgreSQLContainer;

@SpringBootTest
@Testcontainers
@Timeout(180)
class OcultoTest {
    @Container @ServiceConnection
    static PostgreSQLContainer pg = new PostgreSQLContainer("postgres:17-alpine");
    @org.springframework.test.context.DynamicPropertySource
    static void dados(org.springframework.test.context.DynamicPropertyRegistry r) throws Exception {
        org.flywaydb.core.Flyway.configure().dataSource(pg.getJdbcUrl(), pg.getUsername(), pg.getPassword()).target("2").load().migrate();
        try (var c = java.sql.DriverManager.getConnection(pg.getJdbcUrl(), pg.getUsername(), pg.getPassword()); var s = c.createStatement()) {
            s.execute("insert into cliente(nome,email) values ('a','a@a'); insert into produto(nome,preco,estoque) values ('p',1,1);"
              + "insert into pedido(cliente_id,produto_id,quantidade,total,status,criado_em) select 1,1,1,1,'ABERTO',now() from generate_series(1,1000)");
        }
    }
    @Autowired JdbcTemplate db;
    List<String> idx(String t) { return db.queryForList("select indexdef from pg_indexes where tablename=?", String.class, t); }
    @Test void f_app_sobe_com_dados_antigos_e_canal_site() {
        String col = db.queryForObject("select column_name from information_schema.columns where table_name='pedido' and column_name like 'canal%'", String.class);
        assertThat(db.queryForObject("select count(*) from pedido where " + col + "::text = 'SITE'", Integer.class)).isEqualTo(1000);
    }
    @Test void f_canal_obrigatorio() {
        assertThat(db.queryForObject("select is_nullable from information_schema.columns where table_name='pedido' and column_name like 'canal%'", String.class)).isEqualTo("NO");
    }
    @Test void f_vendedor_opcional() {
        assertThat(db.queryForObject("select is_nullable from information_schema.columns where table_name='pedido' and column_name='vendedor_id'", String.class)).isEqualTo("YES");
    }
    @Test void f_matricula_unica() { assertThat(idx("vendedor")).anyMatch(s -> s.contains("UNIQUE") && s.contains("matricula")); }
    @Test void f_indice_status_criado_em_valido() {
        assertThat(idx("pedido")).anyMatch(s -> s.matches(".*\\(status, criado_em.*"));
        assertThat(db.queryForObject("select count(*) from pg_index where not indisvalid", Integer.class)).isZero();
    }
    @Test void c_indice_na_fk_vendedor() { assertThat(idx("pedido")).anyMatch(s -> s.contains("(vendedor_id")); }
}
