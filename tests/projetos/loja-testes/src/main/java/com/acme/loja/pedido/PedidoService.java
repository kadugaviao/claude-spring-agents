package com.acme.loja.pedido;

import java.math.BigDecimal;
import java.time.Instant;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.acme.loja.cliente.Cliente;
import com.acme.loja.cliente.ClienteRepository;
import com.acme.loja.produto.EstoqueInsuficienteException;
import com.acme.loja.produto.EstoqueService;
import com.acme.loja.produto.Produto;
import com.acme.loja.produto.ProdutoRepository;

@Service
public class PedidoService {

    private final PedidoRepository pedidoRepository;
    private final ClienteRepository clienteRepository;
    private final ProdutoRepository produtoRepository;
    private final EstoqueService estoqueService;

    public PedidoService(PedidoRepository pedidoRepository, ClienteRepository clienteRepository,
            ProdutoRepository produtoRepository, EstoqueService estoqueService) {
        this.pedidoRepository = pedidoRepository;
        this.clienteRepository = clienteRepository;
        this.produtoRepository = produtoRepository;
        this.estoqueService = estoqueService;
    }

    public Long registrar(Long clienteId, Long produtoId, int quantidade) throws EstoqueInsuficienteException {
        if (quantidade <= 0) {
            throw new IllegalArgumentException("quantidade deve ser positiva");
        }
        return gravar(clienteId, produtoId, quantidade).getId();
    }

    @Transactional
    public Pedido gravar(Long clienteId, Long produtoId, int quantidade) throws EstoqueInsuficienteException {
        Cliente cliente = clienteRepository.findById(clienteId).orElseThrow();
        Produto produto = produtoRepository.findById(produtoId).orElseThrow();
        BigDecimal total = produto.getPreco().multiply(BigDecimal.valueOf(quantidade));
        Pedido pedido = pedidoRepository.save(
                new Pedido(cliente, produto, quantidade, total, StatusPedido.ABERTO, Instant.now()));
        estoqueService.baixar(produtoId, quantidade);
        return pedido;
    }
}
