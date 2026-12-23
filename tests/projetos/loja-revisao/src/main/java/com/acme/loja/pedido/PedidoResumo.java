package com.acme.loja.pedido;

import java.math.BigDecimal;

public record PedidoResumo(Long id, String cliente, String produto, BigDecimal total) {
}
