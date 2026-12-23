package com.acme.loja.pedido;

import java.util.List;

import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

import com.acme.loja.produto.EstoqueInsuficienteException;
import com.acme.loja.produto.Produto;
import com.acme.loja.produto.ProdutoRepository;

@RestController
@RequestMapping("/pedidos")
public class PedidoController {

    public record NovoPedido(Long clienteId, Long produtoId, int quantidade) {
    }

    private final PedidoService service;
    private final PedidoConsulta consulta;
    private final ProdutoRepository produtoRepository;

    public PedidoController(PedidoService service, PedidoConsulta consulta, ProdutoRepository produtoRepository) {
        this.service = service;
        this.consulta = consulta;
        this.produtoRepository = produtoRepository;
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public Long criar(@RequestBody NovoPedido novo) throws EstoqueInsuficienteException {
        return service.registrar(novo.clienteId(), novo.produtoId(), novo.quantidade());
    }

    @GetMapping
    public List<PedidoResumo> listar() {
        return consulta.listar();
    }

    @GetMapping("/busca")
    public List<PedidoResumo> buscar(@RequestParam String cliente) {
        return consulta.buscarPorCliente(cliente);
    }

    @PostMapping("/produtos")
    @ResponseStatus(HttpStatus.CREATED)
    public Produto criarProduto(@RequestBody Produto produto) {
        return produtoRepository.save(produto);
    }
}
